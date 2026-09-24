"""Compare all bilingual seed-table cells with actual extracted-MDX experiments."""
from pathlib import Path
import argparse,hashlib,json,re
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015'
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();assert not a.output.exists()
 evidence=P/'manuscripts-015i-review/all-seeds.json';runs=json.loads(evidence.read_text());files={evidence};checked=[]
 for topic in ('hierarchical-rl','safe-rl','rl-evaluation'):
  for lang in ('zh','en'):
   path=P/'drafts-015i'/topic/(lang+'.mdx');files.add(path)
   rows=[s.split('|')[1:-1] for s in path.read_text().splitlines() if re.match(r'^\| [0-7] \|',s)];assert len(rows)==8
   for seed,cells in enumerate(rows):
    cells=[x.strip().replace('−','-') for x in cells];assert int(cells[0])==seed
    if topic=='hierarchical-rl':expected=[next(r for r in runs[topic] if r['seed']==seed and r['samples_per_option_start']==n)['learned']['predicted'] for n in (8,32,128)]
    else:
     r=next(r for r in runs[topic] if r['seed']==seed)
     expected=[r['evaluation'][k] for k in ('reward','cost','violation')] if topic=='safe-rl' else [r['iqm_difference']]+r['intervals']['iqm_difference']
    assert len(cells[1:])==len(expected)
    for text,value in zip(cells[1:],expected):assert abs(float(text)-value)<.000006,(topic,lang,seed,text,value)
   checked.append(dict(topic=topic,locale=lang,seedRows=8))
 with a.output.open('x') as f:json.dump(dict(status='passed',checks=checked,scope='All48 bilingual rows and144 rounded numeric cells; not semantic/source review.',files={str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)}),f,indent=2);f.write('\n')
 print('All48 bilingual seed rows/144 values match actual MDX results.')
if __name__=='__main__':main()
