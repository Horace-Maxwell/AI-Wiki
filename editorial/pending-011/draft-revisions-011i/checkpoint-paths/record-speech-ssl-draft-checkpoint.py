"""Bind 011i bilingual draft evidence, refusing stale inputs or prior outputs."""
from pathlib import Path
import argparse, hashlib, json, platform, re, subprocess

ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'editorial/pending-011'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT,text=True).strip()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    assert not args.output.exists(),'Preserve old evidence'
    paths={Path(__file__),P/'source-evidence-011i-drafts.md',P/'source-evidence-011i.md',
           P/'preflight-011i/DERIVATIONS.md',P/'checkpoint-011i-prototypes.json',
           ROOT/'docs/coverage.json',ROOT/'src/data/sources.ts',ROOT/'src/data/topic-guides.json',
           ROOT/'src/data/aliases.json',ROOT/'src/content.config.ts'}
    for name in ['research-inputs/source-downloads-011i.json','github-inputs/github-sources-011i.json',
                 'github-file-inputs/github-files-011i.json','page-inputs/page-downloads-011i.json']:
        paths.add(P/name)
    reports=[];sources={};equations=0
    for topic,filename in [('wav2vec','validation-final.json'),('hubert','validation.json')]:
        folder=P/'drafts-011i'/topic;report=folder/filename;r=json.loads(report.read_text())
        assert r['status']=='passed' and r['tests']==22 and not r['skipped']
        for file,digest in r['files'].items():
            f=ROOT/file;assert sha(f)==digest,('Stale draft check',file);paths.add(f)
        paths.add(report);equations+=r['pairedEquations']
        reports.append(dict(topic=topic,tests=r['tests'],report=str(report.relative_to(ROOT))))
        for s in json.loads((folder/'metadata.json').read_text())[topic]['sources']:
            if s['id'] in sources:assert sources[s['id']]==s
            sources[s['id']]=s
        for lang in ['en','zh']:
            assert not (ROOT/f'src/content/articles/{lang}/{topic}.mdx').exists()
        assert not (P/topic).exists(),'This is not a post-freeze checkpoint'
        paths.update(folder.glob('checks*.txt'))
        paths.update(folder.glob('*.body'))
    assert equations==16 and len(sources)==9
    assert all(id not in (ROOT/'src/data/sources.ts').read_text() for id in sources)
    for name in ['schema-011i-final.json','prose-011i-final.json']:
        f=P/name;r=json.loads(f.read_text());assert r['status']=='passed' and len(r['results'])==4;paths.add(f)
        for row in r['results']:
            file=row.get('file',row.get('path'));assert sha(ROOT/file)==row['sha256']
            assert row.get('passed',True) and not row.get('findings',[])
    for name,phrase,count in [('mdx-011i-final.txt','MDX and KaTeX compiled:',4),
                             ('literal-011i-final.txt','Literal-prose MDX: 4 files; no implicit executable expressions.',1),
                             ('aliases-011i.txt','Alias metadata: 2 files passed.',1)]:
        f=P/name;assert f.read_text().count(phrase)==count;paths.add(f)
    for name in ['check-draft-schema.mjs','check-draft-mdx.mjs','check-literal-mdx.mjs',
                 'check-draft-prose.mjs','check-draft-aliases.mjs','lint-prose.mjs']:
        paths.add(ROOT/'scripts'/name)
    rev=P/'draft-revisions-011i/notation';old=json.loads((rev/'validation.json').read_text())
    for lang in ['en','zh']:
        before=rev/(lang+'.mdx');after=P/'drafts-011i/wav2vec'/(lang+'.mdx')
        assert sha(before)==old['files'][str(after.relative_to(ROOT))]
        for pattern in [r'```python\n(.*?)\n```',r'^\$\$\n(.*?)\n\$\$$']:
            assert re.findall(pattern,before.read_text(),re.S|re.M)==re.findall(pattern,after.read_text(),re.S|re.M)
    paths.update(f for f in rev.rglob('*') if f.is_file())
    paths.add(P/'drafts-011i/wav2vec/validation.json')
    actual=json.loads((ROOT/'docs/coverage.json').read_text())['actual']
    assert actual['bilingualTopics']==533 and actual['articles']==1066
    changed=git('diff','--name-only','HEAD').splitlines()
    assert set(changed)<={'docs/PROGRESS.md','editorial/pending-011/NEXT.md'},changed
    tracked=[name for name in git('ls-files','-z').split('\0') if name]
    assert all((ROOT/name).is_file() for name in tracked)
    report=dict(status='passed',scope='Complete drafts only; no figures, candidate, freeze or publication',
                reviewer='Single AI author; not independent human peer review',baseline=git('rev-parse','HEAD'),
                python=platform.python_version(),topics=2,articles=4,pairedEquations=16,
                explainedExercisePairs=8,uniqueNewSources=9,tests=44,reports=reports,
                productionCounts=actual,preservation=dict(trackedFilesPresent=len(tracked),
                trackedChanges=changed,productionAndFrozenFilesUnchanged=True),
                files={str(f.relative_to(ROOT)):sha(f) for f in sorted(paths)})
    with args.output.open('x') as out:json.dump(report,out,indent=2,ensure_ascii=False);out.write('\n')
    print(json.dumps(dict(status='passed',topics=2,articles=4,tests=44,report=str(args.output))))

if __name__=='__main__':main()
