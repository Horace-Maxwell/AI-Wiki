"""Verify the existing loopback preview without starting processes or tabs."""
from pathlib import Path
import json,subprocess,urllib.request
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013'
def main():
 out=P/'preview-013h.json';assert not out.exists();origin='http://127.0.0.1:4323'
 listening=subprocess.check_output(['lsof','-tiTCP:4323','-sTCP:LISTEN'],text=True).split();assert len(listening)==1
 pid=int(listening[0]);cwd=subprocess.check_output(['lsof','-a','-p',str(pid),'-d','cwd','-Fn'],text=True);assert 'n'+str(R) in cwd.splitlines()
 paths=['/zh/']+[f'/{l}/wiki/{t}/' for t in json.loads((P/'settings-013h.json').read_text()) for l in ['zh','en']];results=[]
 for path in paths:
  with urllib.request.urlopen(origin+path,timeout=30) as r:results.append(dict(path=path,status=r.status));assert r.status==200
 with out.open('x') as f:json.dump(dict(pid=pid,cwd=str(R),origin=origin,results=results),f,indent=2);f.write('\n')
 print('Existing preview cwd and13 routes verified; no tabs added.')
if __name__=='__main__':main()
