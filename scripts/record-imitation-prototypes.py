"""Bind the actual 015h prototype runs, not manuscript or publication acceptance."""
from pathlib import Path
import hashlib,json,platform,sys
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 output=P/'preflight-015h/prototype-validation.json';assert not output.exists()
 log=(P/'preflight-015h/tests-initial.txt').read_text();assert 'Ran 22 tests' in log and log.rstrip().endswith('OK')
 rows=json.loads((P/'preflight-015h/all-seeds-initial.json').read_text())
 for t in ('imitation-learning','inverse-rl'):
  assert len(rows[t])==8
  expected=rows[t][0]
  if t=='imitation-learning':expected={k:v for k,v in expected.items() if k not in ('initial_trace','traces','initial_counts')}
  assert json.loads((P/f'preflight-015h/{t}-initial.json').read_text())==expected
 files={Path(__file__),P/'test-imitation-015h.py',P/'prototype-review-015h.md',P/'source-evidence-015h-partial.md',P/'intake-015h.md'}
 for folder in ('program-templates-015h','preflight-015h','research-inputs-015h'):
  files.update(p for p in (P/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
 report=dict(status='prototype-checkpoint-passed',reviewer='Single AI author',tests=22,seedsPerTopic=8,python=sys.version,platform=platform.platform(),scope='Two actual CLI runs, 22 independent math/control/probability checks, all seeds; not manuscript/figure/formal publication or paper benchmark reproduction.',files={str(f.relative_to(R)):sha(f) for f in sorted(files)})
 with output.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
 print('Two original prototypes/22 checks/all 16 seed runs bound; no publication.')
if __name__=='__main__':main()
