"""Independently bind every printed seed row to actual MDX experiment results."""
from pathlib import Path
import argparse,hashlib,json,re
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015'
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();assert not a.output.exists()
 evidence=P/'manuscripts-015h-initial/all-seeds.json';runs=json.loads(evidence.read_text());files={evidence};checked=[]
 for topic in ('imitation-learning','inverse-rl'):
  for lang in ('zh','en'):
   file=P/'drafts-015h'/topic/(lang+'.mdx');files.add(file)
   rows=[line.split('|')[1:-1] for line in file.read_text().splitlines() if re.match(r'^\| [0-7] \|',line)]
   assert len(rows)==8
   for cells,r in zip(rows,runs[topic]):
    cells=[x.strip().replace('−','-') for x in cells];assert int(cells[0])==r['seed']
    if topic=='imitation-learning':
     expected=[r[k]['cost'] for k in ('bc','dagger','expert_augmented','expert')]
     for text,value in zip(cells[1:],expected):assert abs(float(text)-value)<.000006,(topic,lang,r['seed'])
    else:
     expected=r['fit']['weights'][:2]+[r['exact_kl']]
     for text,value in zip(cells[1:4],expected):assert abs(float(text)-value)<.000006
     assert cells[4]==''.join(map(str,r['actions'][r['transfer_choice']]))
     assert abs(float(cells[5])-r['transfer_regret'])<1e-12
   checked.append(dict(topic=topic,locale=lang,seedRows=8))
 report=dict(status='passed',checks=checked,scope='All32 printed seed rows; not semantic or source review.',files={str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)})
 with a.output.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
 print('32 bilingual seed rows match actual MDX runs.')
if __name__=='__main__':main()
