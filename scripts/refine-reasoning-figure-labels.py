"""Preserve the first013f render and repair English spacing without changing calculations."""
from pathlib import Path
import hashlib,importlib.util,json,shutil
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013';D=P/'figure-revisions-013f/english-spacing'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 assert not D.exists();D.mkdir(parents=True);script=R/'scripts/render-reasoning-examples.py';shutil.copyfile(script,D/'render-before.py')
 originals={}
 for t in json.loads((P/'settings-013f.json').read_text()):
  folder=R/'public/examples/generative'/t;shutil.copytree(folder,D/t)
  for p in folder.iterdir():originals[str(p.relative_to(R))]=sha(p)
 s=script.read_text()
 for a,b in [('Greedy gives18','Greedy gives 18'),('mode is16','mode is 16'),('probability0.4','probability 0.4'),('versus0.35 and0.25','versus 0.35 and 0.25'),('accuracy at51','accuracy at 51'),('Make24 from1,3,4,6.','Make 24 from 1, 3, 4, 6.'),('near24','near 24'),('fraction3/4','fraction 3/4'),('Widths1,5,20 fail;100 and1000 find6/(1-3/4).','Widths 1, 5, 20 fail; 100 and 1000 find 6/(1-3/4).'),('share12','share 12'),('allocation is2,3,6,1','allocation is 2, 3, 6, 1'),('only8','only 8'),('accepts24 and6*4','accepts 24 and 6*4')]:
  assert s.count(a)==1,a;s=s.replace(a,b)
 script.write_text(s);spec=importlib.util.spec_from_file_location('refined',script);f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
 changed={}
 for t in f.TOPICS:
  data=f.compute(t);folder=R/'public/examples/generative'/t;assert data==json.loads((folder/'data.json').read_text())
  for l in ['en','zh']:
   for mobile in [False,True]:
    p=folder/(l+('-mobile' if mobile else '')+'.svg');new=f.render(t,data,l=='zh',mobile)
    if new!=p.read_text():assert l=='en';p.write_text(new);changed[str(p.relative_to(R))]=sha(p)
 with (D/'manifest.json').open('x') as out:json.dump(dict(reason='Editorial pre-browser pass found missing spaces between English words and numbers. Preserved initial renderer and all30 assets; only English prose/numeric-label spacing changed, data.json and all numeric results unchanged. No prior successful browser review claimed.',before=originals,after=changed),out,indent=2);out.write('\n')
 print('English spacing corrected;30 initial assets retained, no numeric change.')
if __name__=='__main__':main()
