"""Preserve and narrowly repair an English prose-spacing edit that touched h2 tags."""
from pathlib import Path
import hashlib,json,shutil
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015';archive=P/'manuscript-revisions-015i/html-spacing'
def main():
 assert not archive.exists();archive.mkdir(parents=True);records=[]
 for relative in ('manuscript-inputs-015i/safe-rl.en.md','drafts-015i/safe-rl/en.mdx'):
  p=P/relative;old=p.read_text();assert old.count('<h 2 id=')==6 and old.count('</h 2>')==6
  target=archive/relative;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
  new=old.replace('<h 2 id=','<h2 id=').replace('</h 2>','</h2>')
  assert new.replace('<h2 id=','<h 2 id=').replace('</h2>','</h 2>')==old
  p.write_text(new);records.append(dict(file=str(p.relative_to(R)),before=hashlib.sha256(old.encode()).hexdigest(),after=hashlib.sha256(new.encode()).hexdigest(),backup=str(target.relative_to(R))))
 with (archive/'repair.json').open('x') as f:json.dump(dict(reason='Broad letter-digit prose spacing accidentally changed HTML h2 tokens; restore only twelve tags. No math, program, numerical result or body wording changed.',files=records),f,indent=2);f.write('\n')
 print('Twelve malformed tags restored per file; originals retained.')
if __name__=='__main__':main()
