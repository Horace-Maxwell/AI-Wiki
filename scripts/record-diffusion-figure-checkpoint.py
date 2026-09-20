"""Bind actual 012d standalone figure calculations and viewed screenshot evidence."""
from pathlib import Path
import argparse,hashlib,json,shutil,subprocess,sys
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-012'
TOPICS=('ddpm','ddim','score-matching','score-sde')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args();assert not args.output.exists()
    draft=P/'checkpoint-012d-drafts.json';r=json.loads(draft.read_text());assert r['status']=='passed' and r['tests']==68
    for path,digest in r['files'].items():assert sha(R/path)==digest,('Changed draft input',path)
    source=Path('/private/tmp/aiwiki-012d-figure-review-final');report=json.loads((source/'report.json').read_text())
    assert report['status']=='passed' and len(report['results'])==24 and not report['errors']
    assert {(x['topic'],x['locale'],x['width']) for x in report['results']}=={(t,l,w) for t in TOPICS for l in ('en','zh') for w in (390,768,1536)}
    assert all(x['status']==200 and not x['clipped'] and x['textCount'] for x in report['results'])
    viewed=[f'{t}-{l}-{w}.png' for t in TOPICS for l,w in [('zh',390),('en',1536)]]
    assert all((source/name).exists() for name in viewed)
    dest=P/'figure-evidence-012d'
    if dest.exists():
        for item in source.iterdir():assert (dest/item.name).read_bytes()==item.read_bytes()
    else:shutil.copytree(source,dest)
    log=dest/'numerical-checks-reviewed.txt'
    run=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-p','test_diffusion_figures.py','-v'],cwd=R,text=True,capture_output=True)
    with log.open('x') as f:f.write(run.stdout+run.stderr)
    assert run.returncode==0 and 'Ran 15 tests' in log.read_text() and log.read_text().rstrip().endswith('OK')
    files={Path(__file__),draft,P/'source-evidence-012d-figures.md',R/'docs/coverage.json',R/'tests/test_diffusion_figures.py'}
    for name in ['render-diffusion-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-diffusion-figures.mjs']:files.add(R/'scripts'/name)
    for directory in [dest,P/'figure-revisions-012d']:files.update(f for f in directory.rglob('*') if f.is_file())
    for t in TOPICS:
        files.update((R/'public/examples/generative'/t).iterdir());files.update(P/'drafts-012d'/t/name for name in ['en.mdx','zh.mdx','metadata.json'])
        assert not (P/t).exists() and not (R/f'src/content/articles/en/{t}.mdx').exists()
    actual=json.loads((R/'docs/coverage.json').read_text())['actual'];assert actual['bilingualTopics']==561 and actual['articles']==1122
    data=dict(status='passed',scope='Standalone figures, not full article-page acceptance, freezing or publication',reviewer='Single AI author; numeric checks and actual representative screenshot inspection',baseline=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),topics=4,svgFiles=16,numericalTests=15,browserCases=24,viewedScreenshots=viewed,observations='Eight final representative screenshots inspected: Chinese390 and English1536 for each topic. All eight final representative screenshots actually reinspected; screenshot byte equivalence was not assumed. Axis endpoints and shifted-objective labels clarified; original evidence retained. Eight other screenshots not claimed viewed',productionCounts=actual,files={str(f.relative_to(R)):sha(f) for f in sorted(files)})
    with args.output.open('x') as f:json.dump(data,f,ensure_ascii=False,indent=2);f.write('\n')
    print(json.dumps({k:data[k] for k in ['status','svgFiles','numericalTests','browserCases']}))
if __name__=='__main__':main()
