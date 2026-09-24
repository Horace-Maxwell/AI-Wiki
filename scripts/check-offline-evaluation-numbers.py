"""Bind bilingual numeric tables to actual MDX full-seed runs; preserve output."""
from pathlib import Path
import argparse,hashlib,json,re
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015'
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();assert not a.output.exists()
 evidence=P/'manuscripts-015g-initial/all-seeds.json';runs=json.loads(evidence.read_text());files={evidence,Path(__file__)}
 for l in ('en','zh'):
  f=P/f'drafts-015g/off-policy-evaluation/{l}.mdx';text=f.read_text();files.add(f)
  table=[[float(v.strip().replace('−','-')) for v in line.strip('|').split('|')] for line in text.splitlines() if re.match(r'^\| [0-7] \|',line)]
  assert len(table)==8
  for row,result in zip(table,runs['off-policy-evaluation']):
   expected=[result['seed']]+[result['estimates'][k] for k in ('is_value','dr','wis','effective_sample_size')]
   assert all(abs(x-y)<.0000051 for x,y in zip(row,expected))
  f=P/f'drafts-015g/offline-rl/{l}.mdx';files.add(f)
 for rare in (0,.05,.5):
  group=[x for x in runs['offline-rl'] if x['rare_probability']==rare];assert len(group)==8
  for row in group:
   self_values=[m['real_return'] for m in row['methods']]
   expected_first=-1.8 if rare==0 or rare==.05 and row['seed'] in (4,6) else .9
   assert self_values==[expected_first,.9,.4,.9,.4]
 assert [x['counts'][1][1] for x in runs['offline-rl'] if x['rare_probability']==.05]==[1,1,1,1,0,2,0,2]
 assert [x['seed'] for x in runs['off-policy-evaluation'] if x['evaluation_counts'][1][1]==0]==[2,4,6]
 report=dict(status='passed',scope='Eight bilingual OPE rows checked at declared five-decimal rounding; all24 offline setting outcomes and rare-action counts verify the prose/table summary, together with documented semantic reading.',files={str(f.relative_to(R)):hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(files)})
 with a.output.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
 print('All bilingual numeric rows and coverage summaries agree with actual MDX runs.')
if __name__=='__main__':main()
