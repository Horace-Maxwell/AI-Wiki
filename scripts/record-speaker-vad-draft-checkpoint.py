"""Bind checked 011j bilingual drafts without promoting or publishing them."""
from pathlib import Path
import argparse,hashlib,json,platform,re,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-011'
TOPICS=['speaker-recognition','speaker-diarization','voice-activity-detection']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def git(*args):return subprocess.check_output(['git',*args],cwd=R,text=True).strip()
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    assert not args.output.exists(),'Preserve older evidence'
    paths={Path(__file__),P/'source-evidence-011j-drafts.md',P/'source-evidence-011j.md',P/'preflight-011j/DERIVATIONS.md',
        P/'checkpoint-011j-prototypes.json',R/'docs/coverage.json',R/'src/data/sources.ts',R/'src/data/topic-guides.json',
        R/'src/data/aliases.json',R/'src/content.config.ts'}
    for name in ['source-downloads-011j.json','source-downloads-011j-xvectors.json','github-sources-011j.json',
        'github-sources-011j-webrtc.json','github-files-011j.json']:
        paths.add(P/name)
    reports=[];sources={};equations=0
    for topic in TOPICS:
        folder=P/'drafts-011j'/topic;report=folder/'validation-final.json';r=json.loads(report.read_text())
        assert r['status']=='passed' and r['tests']==22 and not r['skipped']
        for name,digest in r['files'].items():
            f=R/name;assert sha(f)==digest,('Stale check',name);paths.add(f)
        paths.add(report);equations+=r['pairedEquations'];reports.append(dict(topic=topic,tests=r['tests'],report=str(report.relative_to(R))))
        for source in json.loads((folder/'metadata.json').read_text())[topic]['sources']:
            if source['id'] in sources:assert sources[source['id']]==source
            sources[source['id']]=source
        for lang in ['en','zh']:assert not (R/f'src/content/articles/{lang}/{topic}.mdx').exists()
        assert not (P/topic).exists(),'No frozen topic expected at draft phase'
        paths.update(folder.glob('checks*.txt'));paths.update(folder.glob('*.body'));paths.add(folder/'validation.json')
    assert equations==22 and len(sources)==11
    assert all(id not in (R/'src/data/sources.ts').read_text() for id in sources)
    for name in ['schema-011j-final.json','prose-011j-final.json']:
        f=P/name;r=json.loads(f.read_text());assert r['status']=='passed' and len(r['results'])==6;paths.add(f)
        for row in r['results']:
            file=row.get('file',row.get('path'));assert sha(R/file)==row['sha256']
            assert row.get('passed',True) and not row.get('findings',[])
    for name,phrase,count in [('mdx-011j-final.txt','MDX and KaTeX compiled:',6),
        ('literal-011j-final.txt','Literal-prose MDX: 6 files; no implicit executable expressions.',1),
        ('aliases-011j-final.txt','Alias metadata: 3 files passed.',1)]:
        f=P/name;assert f.read_text().count(phrase)==count;paths.add(f)
    for name in ['check-draft-schema.mjs','check-draft-mdx.mjs','check-literal-mdx.mjs','check-draft-prose.mjs',
        'check-draft-aliases.mjs','lint-prose.mjs']:
        paths.add(R/'scripts'/name)
    rev=P/'draft-revisions-011j/prerequisite-links'
    for topic in TOPICS:
        before=rev/topic;old=json.loads((before/'validation.json').read_text());meta=P/'drafts-011j'/topic/'metadata.json'
        assert sha(before/'metadata.json')==old['files'][str(meta.relative_to(R))]
        if topic=='speaker-recognition':
            for lang in ['en','zh']:
                original=before/(lang+'.mdx');current=P/'drafts-011j'/topic/(lang+'.mdx')
                assert sha(original)==old['files'][str(current.relative_to(R))]
                for pattern in [r'```python\n(.*?)\n```',r'^\$\$\n(.*?)\n\$\$$']:
                    assert re.findall(pattern,original.read_text(),re.S|re.M)==re.findall(pattern,current.read_text(),re.S|re.M)
    paths.update(f for f in rev.rglob('*') if f.is_file())
    actual=json.loads((R/'docs/coverage.json').read_text())['actual'];assert actual['bilingualTopics']==535 and actual['articles']==1070
    changed=git('diff','--name-only','HEAD').splitlines();assert set(changed)<={'docs/PROGRESS.md','editorial/pending-011/NEXT.md'},changed
    tracked=[name for name in git('ls-files','-z').split('\0') if name];assert all((R/name).is_file() for name in tracked)
    result=dict(status='passed',scope='Complete written drafts only; no figures, candidate, freezing or publication',
        reviewer='Single AI author, not independent human peer review',baseline=git('rev-parse','HEAD'),python=platform.python_version(),
        topics=3,articles=6,pairedEquations=22,explainedExercisePairs=12,uniqueNewSources=11,tests=66,reports=reports,
        productionCounts=actual,preservation=dict(trackedFilesPresent=len(tracked),trackedChanges=changed,productionAndFrozenFilesUnchanged=True),
        files={str(f.relative_to(R)):sha(f) for f in sorted(paths)})
    with args.output.open('x') as out:json.dump(result,out,indent=2,ensure_ascii=False);out.write('\n')
    print(json.dumps(dict(status='passed',topics=3,articles=6,tests=66,report=str(args.output))))
if __name__=='__main__':main()
