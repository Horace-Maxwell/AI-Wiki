"""Bind current standalone 011h figures, numerical tests, and observed screenshots.

Run with a fresh --output. This does not insert, freeze, or publish articles.
The ten viewed paths are author observations, not automatic visual certification.
"""
from pathlib import Path
import argparse,hashlib,json,shutil,subprocess
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'editorial/pending-011'
TOPICS=('speech-recognition','hmm-speech','ctc','rnnt','whisper')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
 assert not args.output.exists(),'Preserve previous evidence'
 draft=P/'checkpoint-011h-drafts-complete.json';r=json.loads(draft.read_text())
 assert r['status']=='passed' and r['tests']==90
 for name,digest in r['files'].items():assert sha(ROOT/name)==digest,('Draft evidence changed',name)
 source=Path('/private/tmp/aiwiki-011h-figure-review-final');initial=Path('/private/tmp/aiwiki-011h-figure-review')
 report=json.loads((source/'report.json').read_text());assert report['status']=='passed' and len(report['results'])==30 and not report['errors']
 expected={(t,l,w) for t in TOPICS for l in ('en','zh') for w in (390,768,1536)}
 assert {(x['topic'],x['locale'],x['width']) for x in report['results']}==expected
 assert all(not x['clipped'] and x['textCount']>0 and x['status']==200 for x in report['results'])
 viewed=[]
 for topic in TOPICS:
  for lang,width in [('zh',390),('en',1536)]:
   name=f'{topic}-{lang}-{width}.png'
   assert (source/name).exists()
   if topic!='whisper':assert sha(source/name)==sha(initial/name),'Unchanged screenshot differs; inspect it again'
   viewed.append(name)
 dest=P/'figure-evidence-011h';assert not dest.exists();shutil.copytree(source,dest)
 (dest/'initial').mkdir();shutil.copy2(initial/'report.json',dest/'initial/report.json')
 for lang,width in [('zh',390),('en',1536)]:shutil.copy2(initial/f'whisper-{lang}-{width}.png',dest/'initial'/f'whisper-{lang}-{width}.png')
 log=dest/'numerical-checks.txt'
 with log.open('x') as out:result=subprocess.run(['.venv/bin/python','-m','unittest','discover','-s','tests','-p','test_speech_recognition_figures.py','-v'],cwd=ROOT,stdout=out,stderr=subprocess.STDOUT)
 assert result.returncode==0 and 'Ran 11 tests' in log.read_text() and log.read_text().rstrip().endswith('OK')
 changed=subprocess.check_output(['git','diff','--name-only','HEAD'],cwd=ROOT,text=True).splitlines()
 assert set(changed)<={'docs/PROGRESS.md','editorial/pending-011/NEXT.md'},changed
 paths={Path(__file__),draft,P/'source-evidence-011h-figures.md',ROOT/'scripts/render-speech-recognition-examples.py',ROOT/'scripts/render-audio-foundations-examples.py',ROOT/'scripts/render-language-task-examples.py',ROOT/'scripts/render-structured-nlp-examples.py',ROOT/'scripts/check-speech-recognition-figures.mjs',ROOT/'tests/test_speech_recognition_figures.py',ROOT/'docs/coverage.json'}
 paths.update(f for f in dest.rglob('*') if f.is_file());paths.update(f for f in (P/'figure-revisions-011h').rglob('*') if f.is_file())
 for t in TOPICS:
  paths.update((ROOT/'public/examples/audio'/t).iterdir())
  paths.update((P/'drafts-011h'/t/name) for name in ('en.mdx','zh.mdx','metadata.json'))
  assert not (P/t).exists(),'Frozen topic exists; wrong checkpoint phase'
  assert not (ROOT/f'src/content/articles/en/{t}.mdx').exists()
 actual=json.loads((ROOT/'docs/coverage.json').read_text())['actual'];assert actual['bilingualTopics']==528 and actual['articles']==1056
 result=dict(status='passed',scope='Standalone figures only; not inserted, frozen or published; no full article or final-build validation',reviewer='Single AI author; numerical checks plus actual screenshot inspection, not human peer review',baseline=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),topics=5,svgFiles=20,numericalTests=11,browserCases=30,viewedScreenshots=viewed,observations='Five Chinese mobile and five English desktop images inspected; Whisper reinspected after conditional-reset clarification. Other eight final images byte-identical to inspected initial images.',productionCounts=actual,files={str(f.relative_to(ROOT)):sha(f) for f in sorted(paths)})
 with args.output.open('x') as out:json.dump(result,out,ensure_ascii=False,indent=2);out.write('\n')
 print(json.dumps({k:result[k] for k in ('status','topics','svgFiles','numericalTests','browserCases')}))
if __name__=='__main__':main()
