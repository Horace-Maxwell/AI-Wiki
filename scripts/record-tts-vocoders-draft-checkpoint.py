"""Bind current 011l written drafts to actual check evidence; no publication."""
from pathlib import Path
import argparse,hashlib,json,re,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-011';D=P/'drafts-011l'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args();assert not args.output.exists()
    files={Path(__file__),P/'source-evidence-011l-drafts.md',P/'source-evidence-011l.md',P/'checkpoint-011l-prototypes.json',R/'docs/coverage.json'};reports=[];equations=0;sources={}
    for topic in ['text-to-speech','vocoder','wavenet','tacotron']:
        folder=D/topic;report=folder/'validation-reviewed.json';r=json.loads(report.read_text());assert r['status']=='passed' and r['tests']==22 and not r['skipped']
        for name,digest in r['files'].items():assert sha(R/name)==digest,('Stale input',name);files.add(R/name)
        files.add(report);reports.append(dict(topic=topic,tests=22,path=str(report.relative_to(R))));equations+=r['pairedEquations']
        for source in json.loads((folder/'metadata.json').read_text())[topic]['sources']:
            if source['id'] in sources:assert sources[source['id']]==source
            sources[source['id']]=source
        for lang in ['en','zh']:assert not (R/f'src/content/articles/{lang}/{topic}.mdx').exists()
        assert not (P/topic).exists();files.update(folder.glob('*'))
    assert equations==28 and len(sources)==12,(equations,len(sources))
    for name in ['schema-011l-reviewed.json','prose-011l-reviewed.json']:
        path=P/name;r=json.loads(path.read_text());assert r['status']=='passed' and len(r['results'])==8;files.add(path)
        for row in r['results']:
            assert sha(R/row.get('file',row.get('path')))==row['sha256'];assert row.get('passed',True) and not row.get('findings',[])
    for name,marker,count in [('mdx-011l-reviewed.txt','MDX and KaTeX compiled:',8),('literal-011l-reviewed.txt','Literal-prose MDX: 8 files; no implicit executable expressions.',1),('aliases-011l-final.txt','Alias metadata: 4 files passed.',1)]:
        path=P/name;assert path.read_text().count(marker)==count;files.add(path)
    for name in ['check-draft-schema.mjs','check-draft-mdx.mjs','check-literal-mdx.mjs','check-draft-prose.mjs','check-draft-aliases.mjs','lint-prose.mjs','compose-tts-vocoders-drafts.py','edit-tts-vocoders-english-spacing.py']:files.add(R/'scripts'/name)
    revisions=P/'draft-revisions-011l';files.update(f for f in revisions.rglob('*') if f.is_file())
    for topic in ['text-to-speech','wavenet']:
        for lang in ['en','zh']:
            old=(revisions/'quantized-input'/f'{topic}.{lang}.mdx').read_text();new=(D/topic/f'{lang}.mdx').read_text()
            assert re.findall(r'```python\n(.*?)\n```',old,re.S)==re.findall(r'```python\n(.*?)\n```',new,re.S)
    current=json.loads((R/'docs/coverage.json').read_text())['actual'];assert current['bilingualTopics']==540 and current['articles']==1080 and current['paperGuides']==0
    baseline=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()
    proto=json.loads((P/'checkpoint-011l-prototypes.json').read_text())
    for name,digest in proto['files'].items():assert sha(R/name)==digest,('Changed prototype checkpoint input',name)
    changed=subprocess.check_output(['git','diff','--name-only','HEAD'],cwd=R,text=True).splitlines();assert set(changed)<={'docs/PROGRESS.md','editorial/pending-011/NEXT.md'},changed
    result=dict(status='passed',scope='Eight complete written bilingual drafts and actual code/formula/schema checks; no figures, candidate, freezing or page acceptance',reviewer='Single AI author; not independent human review',baseline=baseline,topics=4,articles=8,pairedEquations=28,explainedExercisePairs=16,uniqueNewSources=12,tests=88,reports=reports,productionCounts=current,files={str(f.relative_to(R)):sha(f) for f in sorted(files)})
    with args.output.open('x') as out:json.dump(result,out,ensure_ascii=False,indent=2);out.write('\n')
    print(json.dumps({k:result[k] for k in ['status','topics','articles','pairedEquations','tests']}))
if __name__=='__main__':main()
