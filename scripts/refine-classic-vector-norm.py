"""Repair verified finite-norm overflow/underflow before manuscript assembly."""
from pathlib import Path
import shutil,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013';D=P/'preflight-revisions-013i/vector-norm';D.mkdir(parents=True,exist_ok=False)
old='    norm=float(np.linalg.norm(v));return v/norm if norm else np.zeros_like(v)'
new='    # Rescale before squaring so finite extreme inputs retain their direction.\n    scale=float(np.max(np.abs(v))) if v.size else 0.\n    if scale==0:return np.zeros_like(v)\n    w=v/scale;return w/np.linalg.norm(w)'
for p in [P/'preflight-013i/vector.py',R/'scripts/write-classic-retrieval-prototypes.py']:
 shutil.copy2(p,D/p.name);s=p.read_text();assert s.count(old)==1;p.write_text(s.replace(old,new))
t=P/'preflight-013i/test_classic_retrieval.py';shutil.copy2(t,D/t.name);s=t.read_text().replace('(1+math.log(4/3)+1-1)','(math.log(4/3)+1)');t.write_text(s)
p=P/'preflight-013i/vector.stdout.json';shutil.move(p,D/p.name)
run=subprocess.run([str(R/'.venv/bin/python'),str(P/'preflight-013i/vector.py')],capture_output=True,text=True,check=True)
with p.open('x') as f:f.write(run.stdout)
print('Original norm, generator, tests and stdout preserved; stable normalization applied.')
