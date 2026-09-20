"""Bind eight actual manuscripts and current limited validation; no publication."""
from pathlib import Path
import argparse,hashlib,json,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-012';D=P/'drafts-012d'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args();assert not args.output.exists()
    files={Path(__file__),P/'source-evidence-012d-drafts.md',P/'source-evidence-012d.md',P/'prototype-validation-012d.json',R/'docs/coverage.json'}
    reports=[];equations=0;sources={}
    for topic in ['ddpm','ddim','score-matching','score-sde']:
        folder=D/topic;report=folder/('validation-reviewed.json' if topic=='ddim' else 'validation-initial.json');data=json.loads(report.read_text())
        assert data['status']=='passed' and data['tests']=={'ddpm':18,'ddim':17,'score-matching':16,'score-sde':17}[topic] and data['skipped']==0
        for path,digest in data['files'].items():assert sha(R/path)==digest,('Stale input',path);files.add(R/path)
        files.update(folder.glob('*'));reports.append(dict(topic=topic,tests=data['tests'],path=str(report.relative_to(R))));equations+=data['pairedEquations']
        for source in json.loads((folder/'metadata.json').read_text())[topic]['sources']:
            if source['id'] in sources:assert sources[source['id']]==source
            sources[source['id']]=source
        for lang in ['en','zh']:assert not (R/f'src/content/articles/{lang}/{topic}.mdx').exists()
        assert not (P/topic).exists()
    assert equations==39 and len(sources)==10
    for name in ['schema-012d-reviewed.json','prose-012d-reviewed.json']:
        path=P/name;data=json.loads(path.read_text());assert data['status']=='passed' and len(data['results'])==8;files.add(path)
        for row in data['results']:
            assert sha(R/row.get('file',row.get('path')))==row['sha256'];assert row.get('passed',True) and not row.get('findings',[])
    for name,marker,count in [('mdx-012d-reviewed.txt','MDX and KaTeX compiled:',8),('literal-012d-reviewed.txt','Literal-prose MDX: 8 files; no implicit executable expressions.',1),('aliases-012d-initial.txt','Alias metadata: 4 files passed.',1)]:
        path=P/name;assert path.read_text().count(marker)==count;files.add(path)
    for name in ['check-draft-schema.mjs','check-draft-mdx.mjs','check-literal-mdx.mjs','check-draft-prose.mjs','check-draft-aliases.mjs','lint-prose.mjs','clarify-ddim-zero-variance.py','compose-diffusion-drafts.py','check-diffusion-drafts.py']:files.add(R/'scripts'/name)
    files.update(f for f in (P/'draft-revisions-012d').rglob('*') if f.is_file())
    proto=json.loads((P/'prototype-validation-012d.json').read_text())
    for path,digest in proto['files'].items():assert sha(R/path)==digest,('Prototype checkpoint input changed',path)
    current=json.loads((R/'docs/coverage.json').read_text())['actual'];assert current['bilingualTopics']==561 and current['articles']==1122 and current['paperGuides']==0
    changed=subprocess.check_output(['git','diff','--name-only','HEAD'],cwd=R,text=True).splitlines();assert set(changed)<={'docs/PROGRESS.md','editorial/pending-012/NEXT.md'},changed
    result=dict(status='passed',scope='Eight complete bilingual manuscripts with actual MDX calculations and schema/format checks; no figures, formal candidate, freezing or publication',reviewer='Single AI author, not independent human review',baseline=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),topics=4,articles=8,pairedEquations=39,explainedExercisePairs=16,uniqueNewSources=10,tests=68,reports=reports,productionCounts=current,files={str(f.relative_to(R)):sha(f) for f in sorted(files)})
    with args.output.open('x') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
    print(json.dumps({k:result[k] for k in ['status','topics','articles','pairedEquations','tests']}))
if __name__=='__main__':main()
