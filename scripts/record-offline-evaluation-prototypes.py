"""Bind actual 015g current prototype outputs and full tests, without publication."""
from pathlib import Path
import hashlib,json,platform,sys
import numpy as np
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 out=P/'preflight-015g/prototype-validation.json';assert not out.exists()
 log=P/'preflight-015g/tests-initial.txt';assert 'Ran 21 tests' in log.read_text() and log.read_text().rstrip().endswith('OK')
 runs=json.loads((P/'preflight-015g/all-seeds-initial.json').read_text());assert len(runs['offline-rl'])==24 and len(runs['off-policy-evaluation'])==8
 files={Path(__file__),P/'test-offline-evaluation-015g.py',P/'prototype-review-015g.md',P/'source-evidence-015g-partial.md',P/'intake-015g.md'}
 for folder in ('program-templates-015g','preflight-015g','prototype-revisions-015g','research-inputs-015g'):
  files.update(f for f in (P/folder).rglob('*') if f.is_file() and '__pycache__' not in f.parts and f.suffix not in ('.pyc','.pyo'))
 for topic in ('offline-rl','off-policy-evaluation'):
  current=json.loads((P/'preflight-015g'/f'{topic}-current.json').read_text());expected=next(r for r in runs[topic] if r['seed']==0 and (topic!='offline-rl' or r['rare_probability']==.05))
  if topic=='off-policy-evaluation':expected=json.loads(json.dumps(expected));expected['estimates'].pop('rows')
  assert current==expected,topic
 report=dict(status='prototype-checkpoint-passed',reviewer='Single AI author',tests=21,offlineSettings=24,evaluationSeeds=8,exactEnumeratedPaths=5,python=sys.version,numpy=np.__version__,platform=platform.platform(),scope='Actual two CLI outputs and independently checked gradients/control/trajectory expectations; all seeds retained. Not manuscript/figure/formal-publication or paper benchmark acceptance.',files={str(f.relative_to(R)):sha(f) for f in sorted(files)})
 with out.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
 print('Two prototypes,21 checks,24 offline settings and8 OPE seeds bound; not published.')
if __name__=='__main__':main()
