"""Preserve and fix three explicit English quiz spacing errors; no broad regex."""
from pathlib import Path
import hashlib,json,shutil
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015'
def main():
 out=P/'manuscript-revisions-015i/quiz-spacing';assert not out.exists();out.mkdir();rows=[]
 edits=[('at most0.5','at most 0.5'),('expected cost0.5','expected cost 0.5'),('but a5%','but a 5%')]
 for p in [R/'scripts/configure-rl-scope-drafts.py',P/'settings-015i.json',P/'drafts-015i/safe-rl/metadata.json']:
  before=p.read_text();after=before
  for old,new in edits:assert after.count(old)==1,(p,old);after=after.replace(old,new)
  backup=out/p.relative_to(R);backup.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,backup);p.write_text(after)
  rows.append(dict(file=str(p.relative_to(R)),before=hashlib.sha256(before.encode()).hexdigest(),after=hashlib.sha256(after.encode()).hexdigest(),backup=str(backup.relative_to(R))))
 with (out/'repair.json').open('x') as f:json.dump(dict(reason='Three explicit English word-number spaces in safe-RL quiz; options, answer, numbers and meaning unchanged. Original configuration and metadata retained.',files=rows),f,indent=2);f.write('\n')
if __name__=='__main__':main()
