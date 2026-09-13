"""Bind actual 012a standalone figure calculations and viewed screenshot evidence."""
from pathlib import Path
import argparse,hashlib,json,shutil,subprocess,sys
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-012'
TOPICS=('pixelcnn','variational-autoencoders','elbo','reparameterization')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args();assert not args.output.exists()
    draft=P/'checkpoint-012a-drafts.json';r=json.loads(draft.read_text());assert r['status']=='passed' and r['tests']==88
    for path,digest in r['files'].items():assert sha(R/path)==digest,('Changed draft input',path)
    source=Path('/private/tmp/aiwiki-012a-figure-final');report=json.loads((source/'report.json').read_text())
    assert report['status']=='passed' and len(report['results'])==24 and not report['errors']
    assert {(x['topic'],x['locale'],x['width']) for x in report['results']}=={(t,l,w) for t in TOPICS for l in ('en','zh') for w in (390,768,1536)}
    assert all(x['status']==200 and not x['clipped'] and x['textCount'] for x in report['results'])
    viewed=[f'{t}-{l}-{w}.png' for t in TOPICS for l,w in [('zh',390),('en',1536)]]
    assert all((source/name).exists() for name in viewed)
    for t in TOPICS:
        if t!='variational-autoencoders':
            for l,w in [('zh',390),('en',1536)]:
                name=f'{t}-{l}-{w}.png';assert (source/name).read_bytes()==(P/'figure-revisions-012a/estimate-label/browser-initial'/name).read_bytes()
    dest=P/'figure-evidence-012a';assert not dest.exists();shutil.copytree(source,dest)
    log=dest/'numerical-checks.txt'
    run=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-p','test_variational_figures.py','-v'],cwd=R,text=True,capture_output=True)
    with log.open('x') as f:f.write(run.stdout+run.stderr)
    assert run.returncode==0 and 'Ran 15 tests' in log.read_text() and log.read_text().rstrip().endswith('OK')
    files={Path(__file__),draft,P/'source-evidence-012a-figures.md',R/'docs/coverage.json',R/'tests/test_variational_figures.py'}
    for name in ['render-variational-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-variational-figures.mjs']:files.add(R/'scripts'/name)
    for directory in [dest,P/'figure-revisions-012a']:files.update(f for f in directory.rglob('*') if f.is_file())
    for t in TOPICS:
        files.update((R/'public/examples/generative'/t).iterdir());files.update(P/'drafts-012a'/t/name for name in ['en.mdx','zh.mdx','metadata.json'])
        assert not (P/t).exists() and not (R/f'src/content/articles/en/{t}.mdx').exists()
    actual=json.loads((R/'docs/coverage.json').read_text())['actual'];assert actual['bilingualTopics']==550 and actual['articles']==1100
    data=dict(status='passed',scope='Standalone figures, not full article-page acceptance, freezing or publication',reviewer='Single AI author; numeric checks and actual representative screenshot inspection',baseline=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),topics=4,svgFiles=16,numericalTests=15,browserCases=24,viewedScreenshots=viewed,observations='Viewed each Chinese390/English1536 figure. Revised VAE English heading from draw to estimate without numeric changes; re-viewed both VAE screenshots, and six other final screenshots match the viewed originals byte for byte. Remaining eight generated screenshots not claimed viewed.',productionCounts=actual,files={str(f.relative_to(R)):sha(f) for f in sorted(files)})
    with args.output.open('x') as f:json.dump(data,f,ensure_ascii=False,indent=2);f.write('\n')
    print(json.dumps({k:data[k] for k in ['status','svgFiles','numericalTests','browserCases']}))
if __name__=='__main__':main()
