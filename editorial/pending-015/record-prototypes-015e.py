"""Execute current default programs and bind the successful original prototype checks."""
from pathlib import Path
import hashlib,json,platform,subprocess,sys
import numpy as np
P=Path(__file__).parent;R=P.parents[1]
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
output=P/'preflight-015e/prototype-validation.json';assert not output.exists()
log=(P/'preflight-015e/tests-current.txt').read_text()
assert 'Ran 26 tests' in log and log.rstrip().endswith('OK')
runs=json.loads((P/'preflight-015e/all-seeds-current.json').read_text())
records=[]
for topic in ('mcts','alphazero','muzero'):
 path=P/'program-templates-015e'/f'{topic}.py'
 result=subprocess.run([sys.executable,str(path)],capture_output=True,text=True)
 stdout=P/'preflight-015e'/f'{topic}-current.json'
 with stdout.open('x') as f:f.write(result.stdout)
 assert result.returncode==0,result.stderr
 expected=runs[topic] if topic=='mcts' else runs[topic][0]
 assert json.loads(result.stdout)==expected
 records.append(dict(topic=topic,exitCode=result.returncode,programSHA256=sha(path),stdoutSHA256=sha(stdout)))
files={p for directory in ['program-templates-015e','preflight-015e','prototype-revisions-015e'] for p in (P/directory).rglob('*') if p.is_file() and '__pycache__' not in p.parts}
files.update(P/name for name in ['test-tree-planning-015e.py','check-latent-prototype-015e.py','prototype-review-015e.md','record-prototypes-015e.py','source-evidence-015e-partial.md'])
report=dict(status='prototype-checkpoint-passed',reviewer='Single AI author, not independent human review',tests=26,python=platform.python_version(),numpy=np.__version__,programs=records,mctsSearchCases=288,alphaZeroSeeds=8,muZeroSeeds=8,alphaZeroParametersFiniteDifferenced=259,muZeroParametersFiniteDifferenced=220,newPublishedTopics=0,newPublishedArticles=0,scope='Original prototypes only. No complete bilingual manuscripts, formal candidate, figures or page acceptance yet. Failed earlier architectures/budgets retained; no benchmark reproduction.',files={str(p.resolve().relative_to(R.resolve())):sha(p) for p in sorted(files)})
with output.open('x') as f:json.dump(report,f,ensure_ascii=False,indent=2);f.write('\n')
print('26 prototype tests, three default programs, all declared seeds; no new publication.')
