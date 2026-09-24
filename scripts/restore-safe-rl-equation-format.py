"""Restore equation bytes from the retained pre-spacing manuscript, narrowly."""
from pathlib import Path
import hashlib,json,re,shutil
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015'
def main():
 archive=P/'manuscript-revisions-015i/equation-spacing';assert not archive.exists();archive.mkdir()
 original=P/'manuscript-revisions-015i/english-spacing/safe-rl.en.md'
 equations=re.findall(r'\$\$\n(.*?)\n\$\$',original.read_text(),re.S);assert len(equations)==7
 chinese=re.findall(r'\$\$\n(.*?)\n\$\$',(P/'drafts-015i/safe-rl/zh.mdx').read_text(),re.S);assert equations==chinese
 records=[]
 for relative in ('manuscript-inputs-015i/safe-rl.en.md','drafts-015i/safe-rl/en.mdx'):
  path=P/relative;before=path.read_text();found=re.findall(r'\$\$\n(.*?)\n\$\$',before,re.S)
  assert [re.sub(r'\s','',x) for x in found]==[re.sub(r'\s','',x) for x in equations]
  iterator=iter(equations);after=re.sub(r'\$\$\n(.*?)\n\$\$',lambda m:'$$\n'+next(iterator)+'\n$$',before,flags=re.S)
  backup=archive/relative;backup.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,backup);path.write_text(after)
  records.append(dict(file=str(path.relative_to(R)),before=hashlib.sha256(before.encode()).hexdigest(),after=hashlib.sha256(after.encode()).hexdigest(),backup=str(backup.relative_to(R))))
 with (archive/'repair.json').open('x') as f:json.dump(dict(reason='Earlier global prose spacing also inserted whitespace after LaTeX commands. Restore all seven equation byte strings from retained original; whitespace-stripped formulas already matched, but exact bilingual identity did not. No program or numerical changes.',files=records),f,indent=2);f.write('\n')
 print('Original seven equations restored exactly; failed-format version retained.')
if __name__=='__main__':main()
