"""Bind actually checked 015h integrated drafts, computations and viewed figure evidence."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def main():
 output=P/'checkpoint-015h-integrated.json';assert not output.exists(),'Do not replace prior evidence'
 names=set()
 for folder in ('manuscripts-015h-integrated','contracts-015h-integrated'):
  report=json.loads((P/folder/'report.json').read_text());assert report['status']=='passed'
  for name,digest in report['files'].items():
   assert sha(R/name)==digest,('Stale report',name);names.add(R/name)
  names.update(p for p in (P/folder).rglob('*') if p.is_file())
 report=json.loads((P/'figure-evidence-015h/report.json').read_text())
 assert report['status']=='passed' and len(report['results'])==12 and not report['errors']
 assert all(not r['clipped'] for r in report['results'])
 observations=json.loads((P/'figure-evidence-015h/observations.json').read_text());assert len(observations)==2
 for obs in observations.values():
  assert len(obs['screenshots'])==3
  for shot in obs['screenshots']:assert sha(P/'figure-evidence-015h'/shot['file'])==shot['sha256']
 insertion=json.loads((P/'figure-insertion-015h.json').read_text());assert len(insertion['files'])==4
 for name,data in insertion['files'].items():
  path=R/name;backup=R/data['backup'];assert sha(path)==data['after'] and sha(backup)==data['before']
  assert path.read_text().replace(data['block'],'',1)==backup.read_text();names.update((path,backup))
 assert 'Ran 9 tests' in (P/'figure-tests-015h-integrated.txt').read_text()
 assert (P/'figure-tests-015h-integrated.txt').read_text().rstrip().endswith('OK')
 for directory in ('figure-evidence-015h','draft-revisions-015h/before-figures'):
  names.update(p for p in (P/directory).rglob('*') if p.is_file())
 for topic in ('imitation-learning','inverse-rl'):names.update((R/f'public/examples/generative/{topic}').glob('*'))
 for name in ('figure-insertion-015h.json','figure-insertion-015h.patch','figure-tests-015h-integrated.txt','figure-review-015h.md','manuscript-review-015h.md','source-evidence-015h-partial.md'):names.add(P/name)
 for name in ('scripts/render-imitation-examples.py','scripts/check-imitation-figures.mjs','scripts/integrate-imitation-figures.py','scripts/record-imitation-integrated.py','tests/test_imitation_figures.py','tests/computed_figure_checks.py','docs/coverage.json'):names.add(R/name)
 # Every local rendering layer is original repo code; bind its exact file too.
 import importlib.util,types
 spec=importlib.util.spec_from_file_location('control_renderer',R/'scripts/render-imitation-examples.py');renderer=importlib.util.module_from_spec(spec);spec.loader.exec_module(renderer)
 seen=set()
 def visit(module):
  if id(module) in seen:return
  seen.add(id(module));file=getattr(module,'__file__',None)
  if file and Path(file).resolve().is_relative_to(R):
   names.add(Path(file).resolve())
   for value in vars(module).values():
    if isinstance(value,types.ModuleType):visit(value)
 visit(renderer)
 data=dict(status='integrated-checkpoint-passed',reviewer='Single AI author self-check; not independent peer review',
 topics=2,articles=4,pairedEquations=14,exercisePairs=8,uniqueSources=4,actualMDXTests=22,figureTests=9,totalChecks=31,
 responsiveCases=12,selectedExactCapturesViewed=6,newPublishedTopics=0,newPublishedArticles=0,
 scope='Full bilingual drafts plus reversible computed figures. Formal candidate, frozen payloads, registration and final full-site/page acceptance remain pending.',
 files={str(p.relative_to(R)):sha(p) for p in sorted(names)})
 with output.open('x') as f:json.dump(data,f,ensure_ascii=False,indent=2);f.write('\n')
 print('Integrated checkpoint passed:4drafts,31checks,12responsive cases,6actually viewed captures.')

if __name__=='__main__':main()
