"""Preserve initial013d figures; repair English spacing and clarify1/(2N)."""
from pathlib import Path
import json,shutil,subprocess,sys
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013';dest=P/'figure-revisions-013d/label-spacing';assert not dest.exists();dest.mkdir(parents=True)
renderer=R/'scripts/render-finetuning-examples.py';shutil.copyfile(renderer,dest/renderer.name)
topics=json.loads((P/'settings-013d.json').read_text())
for topic in topics:shutil.copytree(R/f'public/examples/generative/{topic}',dest/topic)
shutil.copytree('/private/tmp/aiwiki-013d-figures-initial',dest/'browser')
s=renderer.read_text();changes=[('contain2 and4','contain 2 and 4'),('probabilities are0.5 and0.6','probabilities are 0.5 and 0.6'),('frozen4x4','frozen 4x4'),('singular values2,1,0.5,0','singular values 2, 1, 0.5, 0'),('dense matrix has16','dense matrix has 16'),('rank3 loss','rank 3 loss'),('/ rank1','/ rank 1'),('/ rank2','/ rank 2'),('use18 code bytes plus5','use 18 code bytes plus 5'),('b64 and g256','b=64 and g=256'),('uses64/256','uses 64/256'),('uses8-weight','uses 8-weight'),('additional49-point','additional 49-point'),('normalization1 over2N','normalization 1/(2N)'),('归一化1除以2N','归一化1/(2N)'),('d768 m64','d=768 m=64'),('The7-parameter','The 7-parameter'),('Two3D','Two 3D'),('latter33','latter 33'),('class0 probability','class 0 probability'),('Final rank2','Final rank 2'),('Rank2 SVD','Rank 2 SVD')]
for a,b in changes:assert a in s,a;s=s.replace(a,b)
renderer.write_text(s)
for topic in topics:
 for p in (R/f'public/examples/generative/{topic}').iterdir():
  assert p.read_bytes()==(dest/topic/p.name).read_bytes();p.unlink()
subprocess.run([sys.executable,str(renderer)],check=True,cwd=R)
def numeric(value):
 if isinstance(value,dict):return {k:numeric(v) for k,v in value.items()}
 if isinstance(value,list):return [numeric(v) for v in value]
 return None if isinstance(value,str) else value
for topic in topics:
 old=json.loads((dest/topic/'data.json').read_text());new=json.loads((R/f'public/examples/generative/{topic}/data.json').read_text())
 assert old['result']==new['result'] and old['programSHA256']==new['programSHA256'] and numeric(old)==numeric(new)
(dest/'reason.md').write_text('# 图标签修订\n\n实际查看初稿12张截图后发现英文数字前缺空格，另把归一化写明1/(2N)。数值和程序未改，数据JSON中的文字标签同步修改，原渲染器、全部30资产与浏览器证据保留；需要重新进行11图检查与36浏览器组合。正文未动。\n')
print('Original evidence preserved; numerical values unchanged, JSON text labels updated.')
