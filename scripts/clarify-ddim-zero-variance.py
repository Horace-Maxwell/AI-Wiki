"""One-shot paired clarification of DDIM Theorem 1's positive-variance condition."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-012';archive=P/'draft-revisions-012d/ddim-zero-variance'
assert not archive.exists();archive.mkdir()
add={
'en':('At η=0 the new-noise term vanishes.','Theorem 1 assumes strictly positive transition variances. The paper treats the zero-variance case as a limiting construction; the theorem does not directly cover η=0. [Theorem 1 and the Section 4.1 footnote][paper] make this distinction.\n\nAt η=0 the new-noise term vanishes.'),
'zh':('η=0时新增噪声消失。','定理1要求过渡方差严格为正。论文将零方差情形作为极限构造，定理本身不直接覆盖η=0；[定理1与第4.1节脚注][paper]明确区分了这两点。\n\nη=0时新增噪声消失。')}
rows=[]
for lang,(old,new) in add.items():
 for ext in ['body','mdx']:
  p=P/f'drafts-012d/ddim/{lang}.{ext}';before=p.read_text();assert before.count(old)==1
  (archive/p.name).write_text(before);after=before.replace(old,new);p.write_text(after)
  rows.append(dict(path=str(p.relative_to(R)),before=hashlib.sha256(before.encode()).hexdigest(),after=hashlib.sha256(after.encode()).hexdigest()))
(archive/'manifest.json').write_text(json.dumps(dict(date='2026-09-20',reason='Source condition clarified in both languages; equations and complete program unchanged.',evidence='Cached ddim-v4.txt Theorem 1 line 254 and footnote line 337, already read in research.',files=rows),indent=2)+'\n')
