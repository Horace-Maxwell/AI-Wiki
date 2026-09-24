"""Explicit 015d English spacing edits; preserve original inputs and all math."""
from pathlib import Path
import hashlib,json,re,shutil
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015'
archive=P/'draft-revisions-015d/english-spacing';archive.mkdir(parents=True,exist_ok=False)
mappings={
 'model-based-rl':{'copyright2014/2015':'copyright 2014/2015','pages209–220':'pages 209–220','final2018':'final 2018','NeurIPS2019':'NeurIPS 2019','pages2–6':'pages 2–6','page1':'page 1','pages4 and6':'pages 4 and 6'},
 'dyna':{'pages215 and220':'pages 215 and 220','states0,1,2':'states 0, 1, 2','terminal3':'terminal 3','rewards0,0,1':'rewards 0, 0, 1','to1.':'to 1.','edge1 then edge0':'edge 1 then edge 0','of10 steps':'of 10 steps','exactly3,000':'exactly 3,000','rate0.2':'rate 0.2','size0.5':'size 0.5','discount0.95':'discount 0.95','compare0,5,20':'compare 0, 5, 20','seeds0–7':'seeds 0–7','every500':'every 500','the3,000':'the 3,000','but20':'but 20','beat5':'beat 5','Seed5 completes217 and213':'Seed 5 completes 217 and 213','and60,000':'and 60,000','settings:86,447,63,331,143,297,96,265':'settings: 86, 447, 63, 331, 143, 297, 96, 265','uses3,000':'uses 3,000','and5 planning':'and 5 planning','are3,000':'are 3,000',',15,000 model':', 15,000 model','and3,000 new':'and 3,000 new','are18,000':'are 18,000','edge0':'edge 0','edge1':'edge 1','to0.9':'to 0.9','for0.81':'for 0.81','to99':'to 99','reward1':'reward 1','target1':'target 1','pages209–220':'pages 209–220','copyright2014/2015':'copyright 2014/2015','page215':'page 215','final2018':'final 2018','The1990':'The 1990','lines139–244 and286–334':'lines 139–244 and 286–334'}}
changes=[]
for topic,mapping in mappings.items():
 path=P/'manuscript-inputs-015d'/f'{topic}.en.md';old=path.read_text();new=old
 for a,b in mapping.items():
  assert a in new,(topic,a);new=new.replace(a,b)
 for pattern in (r'\$\$\n(.*?)\n\$\$',r'(?<!\$)\$(?!\$)([^\n]*?)\$(?!\$)',r'`[^`]+`',r'\]\([^)]*\)'):
  assert re.findall(pattern,old,re.S)==re.findall(pattern,new,re.S),(topic,pattern)
 shutil.copy2(path,archive/path.name);path.write_text(new)
 changes.append(dict(path=str(path.relative_to(R)),before=hashlib.sha256(old.encode()).hexdigest(),after=hashlib.sha256(new.encode()).hexdigest(),replacements=mapping))
(archive/'changes.json').write_text(json.dumps(changes,indent=2)+'\n')
(archive/'reason.md').write_text('Explicit English prose spacing only; inline/display math, code spans and links remain identical. Originals retained. No assembled drafts existed yet.\n')
