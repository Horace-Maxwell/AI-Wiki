"""Preserve the failed 013e browser evidence, shorten three English titles only."""
from pathlib import Path
import hashlib,importlib.util,json,shutil
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013';D=P/'figure-revisions-013e/title-width'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 assert not D.exists();D.mkdir(parents=True)
 old=R/'scripts/render-alignment-examples.py';shutil.copyfile(old,D/'render-before.py')
 shutil.copytree('/private/tmp/aiwiki-013e-figures-initial',D/'browser-initial')
 originals={}
 for topic in json.loads((P/'settings-013e.json').read_text()):
  folder=R/'public/examples/generative'/topic;shutil.copytree(folder,D/topic)
  for f in folder.iterdir():originals[str(f.relative_to(R))]=sha(f)
 s=old.read_text()
 for a,b in [('A better proxy, a worse outcome','Proxy versus outcome'),('A relative ratio changes a policy','Ratios change policies'),('Order fixed, style bias remains','Style bias survives')]:
  assert s.count(a)==1;s=s.replace(a,b)
 old.write_text(s)
 spec=importlib.util.spec_from_file_location('refined_alignment',old);f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
 revised={}
 for t in f.TOPICS:
  d=f.compute(t);folder=R/'public/examples/generative'/t
  assert json.loads((folder/'data.json').read_text())==d,'Numeric data must not change'
  for lang in ['en','zh']:
   for mobile in [False,True]:
    p=folder/(lang+('-mobile' if mobile else '')+'.svg');new=f.render(t,d,lang=='zh',mobile)
    if new!=p.read_text():
     assert lang=='en' and t in ['reward-modeling','dpo','rlai-feedback'];p.write_text(new);revised[str(p.relative_to(R))]=sha(p)
 with (D/'manifest.json').open('x') as out:json.dump(dict(reason='Browser fallback-font bounds found three English mobile titles clipped. Shortened only English SVG titles; all computed data and other text unchanged. Initial browser report and every original asset retained.',before=originals,after=revised),out,indent=2);out.write('\n')
 print('Preserved initial clipping evidence; changed six English SVG title variants, no numerical data.')
if __name__=='__main__':main()
