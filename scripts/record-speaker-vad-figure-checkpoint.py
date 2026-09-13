"""Record actual standalone 011j figure observations and immutable evidence."""
from pathlib import Path
import argparse,hashlib,json,shutil,subprocess
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'editorial/pending-011'
TOPICS=('speaker-recognition','speaker-diarization','voice-activity-detection')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    assert not args.output.exists(),'Preserve old evidence'
    draft=P/'checkpoint-011j-drafts.json';r=json.loads(draft.read_text());assert r['status']=='passed' and r['tests']==66
    for name,digest in r['files'].items():assert sha(ROOT/name)==digest,('Draft evidence changed',name)
    source=Path('/private/tmp/aiwiki-011j-figure-review-final');report=json.loads((source/'report.json').read_text())
    assert report['status']=='passed' and len(report['results'])==18 and not report['errors']
    assert {(x['topic'],x['locale'],x['width']) for x in report['results']}=={(t,l,w) for t in TOPICS for l in ('en','zh') for w in (390,768,1536)}
    assert all(not x['clipped'] and x['textCount']>0 and x['status']==200 for x in report['results'])
    viewed=[f'{t}-{l}-{w}.png' for t in TOPICS for l,w in [('zh',390),('en',1536)]]
    assert all((source/name).exists() for name in viewed)
    dest=P/'figure-evidence-011j';assert not dest.exists();shutil.copytree(source,dest)
    log=dest/'numerical-checks.txt'
    with log.open('x') as out:result=subprocess.run(['.venv/bin/python','-m','unittest','discover','-s','tests','-p','test_speaker_vad_figures.py','-v'],cwd=ROOT,stdout=out,stderr=subprocess.STDOUT)
    assert result.returncode==0 and 'Ran 10 tests' in log.read_text() and log.read_text().rstrip().endswith('OK')
    changed=subprocess.check_output(['git','diff','--name-only','HEAD'],cwd=ROOT,text=True).splitlines()
    assert set(changed)<={'docs/PROGRESS.md','editorial/pending-011/NEXT.md'},changed
    paths={Path(__file__),draft,P/'source-evidence-011j-figures.md',ROOT/'scripts/render-speaker-vad-examples.py',ROOT/'scripts/render-audio-foundations-examples.py',ROOT/'scripts/render-language-task-examples.py',ROOT/'scripts/render-structured-nlp-examples.py',ROOT/'scripts/check-speaker-vad-figures.mjs',ROOT/'tests/test_speaker_vad_figures.py',ROOT/'docs/coverage.json'}
    paths.update(f for f in dest.rglob('*') if f.is_file())
    paths.update(f for f in (P/'figure-revisions-011j').rglob('*') if f.is_file())
    for topic in TOPICS:
        paths.update((ROOT/'public/examples/audio'/topic).iterdir())
        paths.update(P/'drafts-011j'/topic/name for name in ['en.mdx','zh.mdx','metadata.json'])
        assert not (P/topic).exists() and not (ROOT/f'src/content/articles/en/{topic}.mdx').exists()
        assert sha(ROOT/f'public/examples/audio/{topic}/data.json')==sha(P/f'figure-revisions-011j/energy-tick/{topic}/data.json')
    actual=json.loads((ROOT/'docs/coverage.json').read_text())['actual'];assert actual['bilingualTopics']==535 and actual['articles']==1070
    result=dict(status='passed',scope='Standalone figures; no insertion, freezing, publication or article-page acceptance',reviewer='Single AI author: calculations and actual screenshots, not human peer review',
        baseline=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),topics=3,svgFiles=12,numericalTests=10,browserCases=18,viewedScreenshots=viewed,
        observations='Actually inspected six representative final screenshots: each topic in Chinese at390 and English at1536. Rendered integer energy ticks as -120 after scientific notation clipped in the four-font check. Numerical JSON unchanged; the other six screenshot files are retained but not claimed as visually inspected.',
        productionCounts=actual,files={str(f.relative_to(ROOT)):sha(f) for f in sorted(paths)})
    with args.output.open('x') as out:json.dump(result,out,indent=2,ensure_ascii=False);out.write('\n')
    print(json.dumps({k:result[k] for k in ['status','topics','svgFiles','numericalTests','browserCases']}))
if __name__=='__main__':main()
