"""Preserve initial 012f figures before correcting English spacing only."""
from pathlib import Path
import hashlib,json,shutil
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-012';dest=P/'figure-revisions-012f/english-spacing';dest.mkdir()
p=R/'scripts/render-multimodal-examples.py';before=p.read_text();after=before
for a,b in [('step size0.','step size 0.'),('similarities1,0.8,0','similarities 1,0.8,0'),('predict0.8','predict 0.8'),('give1.056','give 1.056'),('The0.75','The 0.75'),('original4x4','original 4x4'),('means1','means 1'),('means0','means 0'),('probability0.25','probability 0.25'),('is1-2','is 1-2'),('mean0.5','mean 0.5'),('variance0.25','variance 0.25'),('guide1.5','guide 1.5'),('variance1:','variance 1:'),('variances0,','variances 0,'),('adds0.3','adds 0.3')]:
 assert a in after,a
 after=after.replace(a,b)
shutil.copy2(p,dest/(p.name+'.txt'))
settings=json.loads((P/'settings-012f.json').read_text());files={}
for t in settings:
 folder=R/'public/examples/generative'/t;shutil.copytree(folder,dest/t)
 for f in folder.iterdir():files[str(f.relative_to(R))]=hashlib.sha256(f.read_bytes()).hexdigest();f.unlink()
(dest/'manifest.json').write_text(json.dumps(dict(reason='English label spacing only; original numeric outputs and figure evidence preserved.',files=files),indent=2)+'\n')
p.write_text(after)
