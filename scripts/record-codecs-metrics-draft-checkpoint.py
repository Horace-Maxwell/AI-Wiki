"""Bind current 011m written drafts to actual check evidence; no publication."""
from pathlib import Path
import argparse,hashlib,json,re,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-011';D=P/'drafts-011m'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args();assert not args.output.exists()
    files={Path(__file__),P/'source-evidence-011m-drafts.md',P/'source-evidence-011m.md',P/'checkpoint-011m-prototypes.json',R/'docs/coverage.json'};reports=[];equations=0;sources={}
    for topic in ['neural-audio-codecs','speech-metrics']:
        folder=D/topic;report=folder/'validation-reviewed.json';r=json.loads(report.read_text());assert r['status']=='passed' and r['tests']==22 and not r['skipped']
        for name,digest in r['files'].items():assert sha(R/name)==digest,('Stale input',name);files.add(R/name)
        files.add(report);reports.append(dict(topic=topic,tests=22,path=str(report.relative_to(R))));equations+=r['pairedEquations']
        for source in json.loads((folder/'metadata.json').read_text())[topic]['sources']:
            if source['id'] in sources:assert sources[source['id']]==source
            sources[source['id']]=source
        for lang in ['en','zh']:assert not (R/f'src/content/articles/{lang}/{topic}.mdx').exists()
        assert not (P/topic).exists();files.update(folder.glob('*'))
    assert equations==15 and len(sources)==10,(equations,len(sources))
    for name in ['schema-011m-reviewed.json','prose-011m-reviewed.json']:
        path=P/name;r=json.loads(path.read_text());assert r['status']=='passed' and len(r['results'])==4;files.add(path)
        for row in r['results']:
            assert sha(R/row.get('file',row.get('path')))==row['sha256'];assert row.get('passed',True) and not row.get('findings',[])
    for name,marker,count in [('mdx-011m-reviewed.txt','MDX and KaTeX compiled:',4),('literal-011m-reviewed.txt','Literal-prose MDX: 4 files; no implicit executable expressions.',1),('aliases-011m-reviewed.txt','Alias metadata: 2 files passed.',1)]:
        path=P/name;assert path.read_text().count(marker)==count;files.add(path)
    for name in ['check-draft-schema.mjs','check-draft-mdx.mjs','check-literal-mdx.mjs','check-draft-prose.mjs','check-draft-aliases.mjs','lint-prose.mjs','compose-codecs-metrics-drafts.py','edit-codecs-metrics-drafts.py']:files.add(R/'scripts'/name)
    revisions=P/'draft-revisions-011m';files.update(f for f in revisions.rglob('*') if f.is_file())
    for oldpath in (revisions/'prose-definitions').glob('*.mdx'):
        topic,lang,_=oldpath.name.split('.')
        old=oldpath.read_text();new=(D/topic/(lang+'.mdx')).read_text()
        for pattern in [r'```python\n(.*?)\n```',r'^\$\$\n(.*?)\n\$\$$']:
            assert re.findall(pattern,old,re.S|re.M)==re.findall(pattern,new,re.S|re.M)
    current=json.loads((R/'docs/coverage.json').read_text())['actual'];assert current['bilingualTopics']==544 and current['articles']==1088 and current['paperGuides']==0
    baseline=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()
    proto=json.loads((P/'checkpoint-011m-prototypes.json').read_text())
    for name,digest in proto['files'].items():assert sha(R/name)==digest,('Changed prototype checkpoint input',name)
    changed=subprocess.check_output(['git','diff','--name-only','HEAD'],cwd=R,text=True).splitlines();assert set(changed)<={'docs/PROGRESS.md','editorial/pending-011/NEXT.md'},changed
    result=dict(status='passed',scope='Four complete written bilingual drafts and actual code/formula/schema checks; no figures, candidate, freezing or page acceptance',reviewer='Single AI author; not independent human review',baseline=baseline,topics=2,articles=4,pairedEquations=15,explainedExercisePairs=8,uniqueNewSources=10,tests=44,reports=reports,productionCounts=current,files={str(f.relative_to(R)):sha(f) for f in sorted(files)})
    with args.output.open('x') as out:json.dump(result,out,ensure_ascii=False,indent=2);out.write('\n')
    print(json.dumps({k:result[k] for k in ['status','topics','articles','pairedEquations','tests']}))
if __name__=='__main__':main()
