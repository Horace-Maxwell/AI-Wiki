"""Preserve and repair two prose comparisons accidentally interpreted as JSX."""
from pathlib import Path
import hashlib,json,shutil
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015'
def main():
 out=P/'manuscript-revisions-015i/comparison-text';assert not out.exists();out.mkdir();rows=[]
 for relative in ('manuscript-inputs-015i/rl-evaluation.zh.md','drafts-015i/rl-evaluation/zh.mdx'):
  p=P/relative;s=p.read_text();assert s.count('>A的1')==1 and s.count('<A的1')==1
  backup=out/relative;backup.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,backup)
  after=s.replace('>A的1','，高于A的1').replace('<A的1','，低于A的1');p.write_text(after)
  rows.append(dict(file=str(p.relative_to(R)),before=hashlib.sha256(s.encode()).hexdigest(),after=hashlib.sha256(after.encode()).hexdigest(),backup=str(backup.relative_to(R))))
 with (out/'repair.json').open('x') as f:json.dump(dict(reason='Chinese exercise comparison <A was parsed as an MDX tag. Express the same two comparisons as ordinary Chinese; numbers, equations and programs unchanged.',files=rows),f,indent=2);f.write('\n')
 print('Two comparison tokens per file expressed as prose; originals retained.')
if __name__=='__main__':main()
