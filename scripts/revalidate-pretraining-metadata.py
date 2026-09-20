"""Verify the objective-only revision and reuse identical figure/browser inputs."""
from pathlib import Path
import hashlib,json,shutil,subprocess,sys
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-012';A=P/'draft-revisions-012i/learning-objectives'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
correction=json.loads((A/'correction.json').read_text())
for name,record in correction['files'].items():
 current=R/name;old=R/record['original'];assert sha(old)==record['before'] and sha(current)==record['after']
 before=json.loads(old.read_text());after=json.loads(current.read_text());assert before.keys()==after.keys()
 for topic,row in before.items():
  new=after[topic];assert new.keys()==row.keys();assert len(new['objectives'])==3 and new['objectives'][:1]==row['objectives']
  assert all(new[k]==v for k,v in row.items() if k!='objectives')
  assert all(o['en'] and o['zh'] for o in new['objectives'])
checkpoint=P/'checkpoint-012i-figures.json';old=json.loads(checkpoint.read_text());changed=[]
for name,digest in old['files'].items():
 if sha(R/name)!=digest:changed.append(name)
assert changed==['editorial/pending-012/settings-012i.json'],changed
# The browser harness reads topic keys only; the renderer reads MDX, never settings.
before=json.loads((A/'settings-original.json').read_text());after=json.loads((P/'settings-012i.json').read_text());assert list(before)==list(after)
log=P/'figure-tests-012i-metadata-reviewed.txt';assert not log.exists()
run=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-p','test_pretraining_figures.py'],cwd=R,capture_output=True,text=True);log.write_text(run.stdout+run.stderr);assert run.returncode==0 and 'Ran 15 tests' in log.read_text()
shutil.move(checkpoint,A/checkpoint.name)
old.update(scope='15 numeric/geometry tests freshly rerun after objective-only metadata correction.42 browser cases and14 actual visual reviews reused only after exact identity of every figure/renderer/test/screenshot input; identical ordered topic keys are the browser harness only settings input. No full-page acceptance claim.',evidenceReuse={'priorCheckpoint':str((A/checkpoint.name).relative_to(R)),'onlyChangedPriorInput':changed,'correction':str((A/'correction.json').relative_to(R)),'newNumericLog':str(log.relative_to(R))})
paths=[R/name for name in old['files']]+[Path(__file__),A/checkpoint.name,A/'correction.json',log]
old['files']={str(f.relative_to(R)):sha(f) for f in paths}
with checkpoint.open('x') as out:json.dump(old,out,ensure_ascii=False,indent=2);out.write('\n')
(A/'checkpoint-recovery.md').write_text('After objective correction the integrated checkpoint correctly rejected the old figure checkpoint because it bound the prior full settings. Publication did not run. Revalidation verifies exact append-only objectives and unchanged figure inputs, reruns15 numerical/geometry checks, and explicitly reuses42 browser cases/14 actual views because ordered topic keys and every asset are identical. The original checkpoint is preserved.\n')
print('Objective-only change verified;15 fresh figure tests;42 identical-input browser cases explicitly reused.')
