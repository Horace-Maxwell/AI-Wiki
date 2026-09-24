"""One-shot explicit prose spacing edits; protect every formula and preserve originals."""
from pathlib import Path
import re,json,hashlib,shutil
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'editorial/pending-015'
archive=P/'draft-revisions-015c/initial-english-spacing'
assert not archive.exists(),'Do not overwrite preserved revisions'
archive.mkdir(parents=True)
replacements={
 'ddpg':{'ICLR2016':'ICLR 2016','Algorithm1':'Algorithm 1'},
 'td3':{'ICML2018':'ICML 2018','page6':'page 6','Eqs14/15':'Eqs. 14/15','Eq13':'Eq. 13','Pages4–6':'Pages 4–6'},
 'maximum-entropy-rl':{'state0':'state 0','state1':'state 1','PDF2–4':'PDF 2–4','PDF3–5':'PDF 3–5','SAC2018':'SAC 2018'},
 'sac':{'ICML2018':'ICML 2018','Seed0':'Seed 0','PDF6':'PDF 6','Eq7':'Eq. 7','Eq9':'Eq. 9','PDF3–5':'PDF 3–5','PDF4–8 and16':'PDF 4–8 and 16',
 'reward1, discount0.9, target Q-values3 and2, next-action log density−0.5, and temperature0.2':'reward 1, discount 0.9, target Q-values 3 and 2, next-action log density −0.5, and temperature 0.2',
 'Choose2, then subtract0.2×(−0.5), giving continuation2.1. The target is1+0.9×2.1=2.89. True termination still gives1.':'Choose 2, then subtract 0.2×(−0.5), giving continuation 2.1. The target is 1+0.9×2.1=2.89. True termination still gives 1.',
 'derivative1 at zero, so its log correction is0. Scaling by2':'derivative 1 at zero, so its log correction is 0. Scaling by 2',
 'does not mean density1':'does not mean density 1',
 'is−0.5, target entropy−0.2 and temperature0.2':'is −0.5, target entropy −0.2 and temperature 0.2',
 'gradient is0.2×(−0.3)=−0.06':'gradient is 0.2×(−0.3)=−0.06',
 'factor gives−0.3':'factor gives −0.3'}
}
changes=[]
for topic,mapping in replacements.items():
 path=P/'manuscript-inputs-015c'/f'{topic}.en.md';old=path.read_text();new=old
 for a,b in mapping.items():
  assert a in new,(topic,a)
  new=new.replace(a,b)
 assert re.findall(r'\$\$\n(.*?)\n\$\$',old,re.S)==re.findall(r'\$\$\n(.*?)\n\$\$',new,re.S)
 assert re.findall(r'(?<!\$)\$(?!\$)([^\n]*?)\$(?!\$)',old)==re.findall(r'(?<!\$)\$(?!\$)([^\n]*?)\$(?!\$)',new)
 shutil.copy2(path,archive/path.name);path.write_text(new)
 changes.append({'path':str(path.relative_to(ROOT)),'before':hashlib.sha256(old.encode()).hexdigest(),'after':hashlib.sha256(new.encode()).hexdigest(),'edits':mapping})
(archive/'changes.json').write_text(json.dumps(changes,ensure_ascii=False,indent=2)+'\n')
(archive/'reason.md').write_text('只修英文正文中明确定位的年份、页码、状态标签和数值间距；所有显示/行内公式逐字保持。源文件无frontmatter或程序，随后一次性拼入正式草稿。\n')
print('Four English prose inputs refined; math identical; originals retained.')
