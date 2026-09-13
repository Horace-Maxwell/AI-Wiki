"""Reproduce the three 011j prototypes and bind scoped research; no publication."""
from pathlib import Path
import argparse,hashlib,json,platform,subprocess,sys
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-011';A=P/'preflight-011j'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args();assert not args.output.exists()
 log=A/'tests-checkpoint.txt';assert not log.exists()
 cmd=[sys.executable,'-m','unittest','discover','-s',str(A),'-p','test_*.py','-v'];run=subprocess.run(cmd,cwd=R,capture_output=True,text=True)
 with log.open('x') as out:out.write(run.stdout+run.stderr)
 assert run.returncode==0 and 'Ran 48 tests' in log.read_text() and log.read_text().rstrip().endswith('OK')
 outputs=[]
 for name in ['speaker','diarization','vad']:
  run=subprocess.run([sys.executable,str(A/(name+'.py'))],capture_output=True,text=True,cwd=R);assert run.returncode==0,run.stderr
  assert json.loads(run.stdout)==json.loads((A/(name+'.stdout.json')).read_text()),name
  outputs.append(name)
 current=json.loads((R/'docs/coverage.json').read_text())['actual'];assert current['bilingualTopics']==535 and current['articles']==1070
 for t in ['speaker-recognition','speaker-diarization','voice-activity-detection']:
  assert not (P/t).exists()
  for l in ['en','zh']:assert not (R/f'src/content/articles/{l}/{t}.mdx').exists()
 changed=subprocess.check_output(['git','diff','--name-only','HEAD'],cwd=R,text=True).splitlines();assert set(changed)<={'docs/PROGRESS.md','editorial/pending-011/NEXT.md'},changed
 names=['source-evidence-011j.md','source-downloads-011j.json','source-downloads-011j-xvectors.json','github-sources-011j.json','github-sources-011j-webrtc.json','github-files-011j.json','research-inputs/pdf-011j.json','research-inputs/pdf-011j-xvectors.json','research-inputs/github-011j.json','research-inputs/github-011j-webrtc.json','research-inputs/github-files-011j.json']
 files=[P/n for n in names]+[f for f in A.rglob('*') if f.is_file() and '__pycache__' not in str(f)]+[Path(__file__),R/'docs/coverage.json']
 report=dict(status='passed',scope='Three original finite prototypes and scoped research only; no drafts, figures, frozen or published topics',reviewer='Single AI author; not human peer review',baseline=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),python=platform.python_version(),tests=48,reproducedOutputs=outputs,productionCounts=current,trackedChanges=changed,files={str(f.relative_to(R)):sha(f) for f in sorted(files)})
 with args.output.open('x') as out:json.dump(report,out,indent=2);out.write('\n')
 print(json.dumps(dict(status='passed',tests=48,reproducedOutputs=outputs,productionTopics=535)))
if __name__=='__main__':main()
