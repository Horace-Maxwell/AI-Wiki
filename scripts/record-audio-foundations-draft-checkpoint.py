"""Bind completed 011g draft checks without promoting or publishing articles.

Run once with a fresh --output. Reads current reports and refuses stale hashes.
It records author review evidence, not independent human or browser acceptance.
"""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import subprocess

ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'editorial/pending-011'
REPORTS={topic:'validation-final.json' for topic in ('audio-signals','sampling-aliasing','stft','mel-spectrograms','mfcc')}

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT,text=True).strip()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    if args.output.exists():raise SystemExit('Preserve previous evidence; select a fresh output')
    paths={Path(__file__),P/'source-evidence-011g-drafts.md',P/'source-evidence-011g.md',
           P/'source-downloads-011g.json',P/'page-downloads-011g.json',P/'page-downloads-011g-implementation.json',P/'github-sources-011g.json',P/'version-evidence-011g.json',
           P/'preflight-011g/DERIVATIONS.md',ROOT/'docs/coverage.json',
           ROOT/'src/data/sources.ts',ROOT/'src/data/topic-guides.json',ROOT/'src/data/aliases.json'}
    current=[];sources={};equations=0
    for topic,filename in REPORTS.items():
        folder=P/'drafts-011g'/topic;report=folder/filename
        r=json.loads(report.read_text());assert r['status']=='passed' and not r['skipped']
        for name,digest in r['files'].items():
            f=ROOT/name;assert sha(f)==digest,('Stale check',name);paths.add(f)
        paths.add(report);equations+=r['pairedEquations']
        current.append(dict(topic=topic,tests=r['tests'],report=str(report.relative_to(ROOT))))
        meta=json.loads((folder/'metadata.json').read_text())[topic]
        for source in meta['sources']:
            if source['id'] in sources:assert sources[source['id']]==source
            sources[source['id']]=source
        for lang in ['en','zh']:
            assert not (ROOT/f'src/content/articles/{lang}/{topic}.mdx').exists()
        assert not (P/topic).exists(),'Do not reuse this checkpoint after freezing'
    assert sum(r['tests'] for r in current)==90 and equations==30 and len(sources)==12
    production_sources=(ROOT/'src/data/sources.ts').read_text()
    assert all(source_id not in production_sources for source_id in sources),'Source ID already published'
    for name in ['schema-011g-final.json','prose-011g-final.json']:
        f=P/name;r=json.loads(f.read_text());paths.add(f)
        assert r['status']=='passed' and len(r['results'])==10
        for row in r['results']:
            file=row.get('file',row.get('path'))
            assert file and sha(ROOT/file)==row['sha256'],('Stale syntax input',file)
            if 'passed' in row:assert row['passed']
            if 'findings' in row:assert not row['findings']
    for name,phrase,count in [('mdx-011g-final.txt','MDX and KaTeX compiled:',10),
                            ('literal-011g-final.txt','',0),('aliases-011g.txt','Alias metadata: 5 files passed.',1)]:
        f=P/name;s=f.read_text();paths.add(f)
        if phrase:assert s.count(phrase)==count,(name,s)
        else:assert s.strip()=='Literal-prose MDX: 10 files; no implicit executable expressions.',(name,s)
    for name in ['check-draft-schema.mjs','check-draft-mdx.mjs','check-literal-mdx.mjs',
                 'check-draft-prose.mjs','check-draft-aliases.mjs','lint-prose.mjs']:
        paths.add(ROOT/'scripts'/name)
    paths.add(ROOT/'src/content.config.ts')
    actual=json.loads((ROOT/'docs/coverage.json').read_text())['actual']
    assert actual['bilingualTopics']==523 and actual['articles']==1046
    changed=git('diff','--name-only','HEAD').splitlines()
    assert set(changed)<={'docs/PROGRESS.md','editorial/pending-011/NEXT.md'},changed
    revision=P/'draft-revisions-011g/english-spacing'
    paths.update(p for p in revision.iterdir() if p.is_file())
    import re
    for topic in REPORTS:
        before=(revision/(topic+'.en.mdx')).read_text();after=(P/f'drafts-011g/{topic}/en.mdx').read_text()
        for pattern in (r'```python\n(.*?)\n```',r'^\$\$\n(.*?)\n\$\$$'):
            assert re.findall(pattern,before,re.S|re.M)==re.findall(pattern,after,re.S|re.M)
        old=json.loads((P/f'drafts-011g/{topic}/validation.json').read_text())
        old_digest=old['files'][f'editorial/pending-011/drafts-011g/{topic}/en.mdx']
        assert sha(revision/(topic+'.en.mdx'))==old_digest,'Old checked draft not preserved'
    tracked=git('ls-files','-z').split('\0')
    tracked=[name for name in tracked if name]
    assert all((ROOT/name).exists() for name in tracked),'A tracked baseline file is missing'
    report=dict(status='passed',scope='Complete written drafts only; no figures, formal candidates, freezing or publication',
                reviewer='Single AI author, not independent human peer review',baseline=git('rev-parse','HEAD'),
                python=platform.python_version(),topics=5,articles=10,pairedEquations=equations,
                explainedExercisePairs=20,uniqueNewSources=len(sources),tests=90,reports=current,
                productionCounts=actual,preservation=dict(trackedFilesPresent=len(tracked),
                existingTrackedChanges=changed,productionAndFrozenFilesUnchanged=True),
                files={str(f.relative_to(ROOT)):sha(f) for f in sorted(paths)})
    with args.output.open('x') as out:json.dump(report,out,indent=2,ensure_ascii=False);out.write('\n')
    print(json.dumps(dict(status='passed',topics=5,articles=10,tests=90,report=str(args.output))))

if __name__=='__main__':main()
