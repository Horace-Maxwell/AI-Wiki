"""Materialize original, standalone 014i teaching programs; refuse overwrites."""
from pathlib import Path
import ast,json,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014';T=P/'program-templates-014i';D=P/'preflight-014i'
def main():
 for name in ['exploration','bandits','ucb','thompson','contextual']:
  src=(T/'common.py').read_text()+(T/(name+'.py')).read_text()+"\n\nif __name__ == '__main__':\n    import json\n    print(json.dumps(demo(), indent=2, allow_nan=False))\n"
  ast.parse(src);p=D/(name+'.py');assert not p.exists()
  with p.open('x') as f:f.write(src)
  r=subprocess.run([str(R/'.venv/bin/python'),str(p)],capture_output=True,text=True,cwd=R)
  with (D/(name+'.stdout.txt')).open('x') as f:f.write(r.stdout)
  if r.returncode:
   with (D/(name+'.stderr.txt')).open('x') as f:f.write(r.stderr)
  assert r.returncode==0,r.stderr;json.loads(r.stdout)
  print(name,'executed',len(src.splitlines()),'lines',flush=True)
if __name__=='__main__':main()
