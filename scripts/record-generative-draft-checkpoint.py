"""Bind current 011o written drafts to actual check evidence; no publication."""
from pathlib import Path
import argparse,hashlib,json,re,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-011';D=P/'drafts-011o'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args();assert not args.output.exists()
    files={Path(__file__),P/'source-evidence-011o-drafts.md',P/'source-evidence-011o.md',P/'checkpoint-011o-prototypes.json',R/'docs/coverage.json',P/'page-downloads-011o-taxonomy.json',P/'research-inputs-011o/taxonomy.json'};reports=[];equations=0;sources={}
    for topic in ['generative-models','autoregressive-models']:
        folder=D/topic;report=folder/'validation-reviewed.json';r=json.loads(report.read_text());assert r['status']=='passed' and r['tests']==22 and not r['skipped']
        for name,digest in r['files'].items():assert sha(R/name)==digest,('Stale input',name);files.add(R/name)
        files.add(report);reports.append(dict(topic=topic,tests=22,path=str(report.relative_to(R))));equations+=r['pairedEquations']
        for source in json.loads((folder/'metadata.json').read_text())[topic]['sources']:
            if source['id'] in sources:assert sources[source['id']]==source
            sources[source['id']]=source
        for lang in ['en','zh']:assert not (R/f'src/content/articles/{lang}/{topic}.mdx').exists()
        assert not (P/topic).exists();files.update(folder.glob('*'))
    assert equations==19 and len(sources)==10,(equations,len(sources))
    for name in ['schema-011o-reviewed.json','prose-011o-reviewed.json']:
        path=P/name;r=json.loads(path.read_text());assert r['status']=='passed' and len(r['results'])==4;files.add(path)
        for row in r['results']:
            assert sha(R/row.get('file',row.get('path')))==row['sha256'];assert row.get('passed',True) and not row.get('findings',[])
    for name,marker,count in [('mdx-011o-reviewed.txt','MDX and KaTeX compiled:',4),('literal-011o-reviewed.txt','Literal-prose MDX: 4 files; no implicit executable expressions.',1),('aliases-011o-reviewed.txt','Alias metadata: 2 files passed.',1)]:
        path=P/name;assert path.read_text().count(marker)==count;files.add(path)
    for name in ['check-draft-schema.mjs','check-draft-mdx.mjs','check-literal-mdx.mjs','check-draft-prose.mjs','check-draft-aliases.mjs','lint-prose.mjs','compose-generative-drafts.py','edit-generative-drafts.py']:files.add(R/'scripts'/name)
    revisions=P/'draft-revisions-011o';files.update(f for f in revisions.rglob('*') if f.is_file())
    for oldpath in (revisions/'definitions-precision').glob('*.mdx'):
        topic,lang,_=oldpath.name.split('.')
        old=oldpath.read_text();new=(D/topic/(lang+'.mdx')).read_text()
        for pattern in [r'```python\n(.*?)\n```',r'^\$\$\n(.*?)\n\$\$$']:
            assert re.findall(pattern,old,re.S|re.M)==re.findall(pattern,new,re.S|re.M)
    current=json.loads((R/'docs/coverage.json').read_text())['actual'];assert current['bilingualTopics']==548 and current['articles']==1096 and current['paperGuides']==0
    baseline=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()
    proto=json.loads((P/'checkpoint-011o-prototypes.json').read_text())
    for name,digest in proto['files'].items():assert sha(R/name)==digest,('Changed prototype checkpoint input',name)
    changed=subprocess.check_output(['git','diff','--name-only','HEAD'],cwd=R,text=True).splitlines();assert set(changed)<={'docs/PROGRESS.md','editorial/pending-011/NEXT.md'},changed
    result=dict(status='passed',scope='Four complete written bilingual drafts and actual code/formula/schema checks; no figures, candidate, freezing or page acceptance',reviewer='Single AI author; not independent human review',baseline=baseline,topics=2,articles=4,pairedEquations=19,explainedExercisePairs=8,uniqueNewSources=10,tests=44,reports=reports,productionCounts=current,files={str(f.relative_to(R)):sha(f) for f in sorted(files)})
    with args.output.open('x') as out:json.dump(result,out,ensure_ascii=False,indent=2);out.write('\n')
    print(json.dumps({k:result[k] for k in ['status','topics','articles','pairedEquations','tests']}))
if __name__=='__main__':main()
