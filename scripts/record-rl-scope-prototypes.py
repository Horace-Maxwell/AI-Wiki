"""Bind three actual 015i prototypes and independent checks, not publication."""
from pathlib import Path
import hashlib,json,platform,sys
import numpy as np
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015'
def main():
 output=P/'preflight-015i/prototype-validation.json';assert not output.exists()
 text=(P/'preflight-015i/tests-initial.txt').read_text();assert 'Ran 30 tests' in text and text.rstrip().endswith('OK')
 rows=json.loads((P/'preflight-015i/all-seeds-initial.json').read_text())
 for topic,count in [('hierarchical-rl',24),('safe-rl',8),('rl-evaluation',8)]:
  assert len(rows[topic])==count
  expected=next(r for r in rows[topic] if r['seed']==0 and (topic!='hierarchical-rl' or r['samples_per_option_start']==32))
  expected=json.loads(json.dumps(expected))
  if topic=='safe-rl':expected['dual'].pop('trace')
  if topic=='rl-evaluation':expected={k:v for k,v in expected.items() if k not in ('episode_returns','bootstrap_draws','raw_scores')}
  assert expected==json.loads((P/f'preflight-015i/{topic}-initial.json').read_text()),topic
 files={Path(__file__),P/'test-rl-scope-015i.py',P/'intake-015i.md',P/'prototype-review-015i.md',P/'source-evidence-015i-partial.md'}
 for folder in ('program-templates-015i','preflight-015i','research-inputs-015i'):
  files.update(p for p in (P/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
 report=dict(status='prototype-checkpoint-passed',reviewer='Single AI author',tests=30,settings={t:len(r) for t,r in rows.items()},python=sys.version,numpy=np.__version__,platform=platform.platform(),scope='Actual CLI outputs, independent math/optimization/statistical-unit checks and all seed runs. No manuscripts/figures/formal publication or real benchmark acceptance.',files={str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)})
 with output.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
 print('Three prototypes;30 independent checks;40 settings; no publication.')
if __name__=='__main__':main()
