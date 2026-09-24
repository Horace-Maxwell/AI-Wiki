"""Bind actual 015b integrated manuscripts, computed figures and inspected captures."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 target=P/'checkpoint-015b-integrated.json';assert not target.exists()
 files={Path(__file__)}
 for path in [P/'manuscripts-015b-integrated/report.json',P/'contracts-015b-integrated/report.json',P/'manuscript-math-015b-integrated.json']:
  data=json.loads(path.read_text());assert data['status']=='passed';files.add(path)
  for name,digest in data['files'].items():assert sha(R/name)==digest,name;files.add(R/name)
 previous=json.loads((P/'checkpoint-015b-drafts.json').read_text());insert=json.loads((P/'figure-insertion-015b.json').read_text())
 for name,digest in previous['files'].items():
  if name in insert['files']:
   row=insert['files'][name];assert row['before']==digest and sha(R/name)==row['after'];assert sha(R/row['backup'])==digest
   text=(R/name).read_text();assert text.count(row['block'])==1;assert hashlib.sha256(text.replace(row['block'],'',1).encode()).hexdigest()==digest
  else:assert sha(R/name)==digest,name
 for name,digest in json.loads((P/'figure-inputs-015b-integrated.json').read_text()).items():assert sha(R/name)==digest,name;files.add(R/name)
 browser=json.loads((P/'figure-evidence-015b/report.json').read_text());assert browser['status']=='passed' and len(browser['results'])==36 and not browser['errors']
 assert insert['numericTests']==16 and insert['directlyViewedCurrentCaptures']==12
 for row in json.loads((P/'figure-evidence-015b/observations.json').read_text()).values():
  for capture in row['screenshots']:assert sha(P/'figure-evidence-015b'/capture['file'])==capture['sha256']
 log=(P/'figure-tests-015b-final.txt').read_text();assert 'Ran 16 tests' in log and log.rstrip().endswith('OK')
 files.update(p for p in P.glob('*015b*') if p.is_file())
 for folder in ['drafts-015b','draft-revisions-015b','preflight-015b','program-templates-015b','research-inputs-015b','figure-evidence-015b','figure-revisions-015b','contracts-015b-integrated','manuscripts-015b-integrated']:
  files.update(p for p in (P/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
 files.update(R/'scripts'/n for n in ['render-policy-optimization-examples.py','refine-policy-optimization-figure-labels.py','refine-policy-baseline-caption.py','integrate-policy-optimization-figures.py','check-policy-optimization-manuscript-math.py','check-figure-group.mjs'])
 result=dict(status='passed',date='2026-09-23',baseline='bad8cb27a1dfa34ee9d5e6d1b915e11ce9e29766',topics=6,articles=12,pairedEquations=35,exercisePairs=24,
  candidateSources=9,totalTests=75,actualMDXTests=59,figureTests=16,responsiveCases=36,selectedCurrentCapturesViewed=12,newPublishedTopics=0,newPublishedArticles=0,
  scope='Single AI author substantive and visual self-check. Twelve integrated manuscripts,24 computed SVGs and12 selected current captures directly viewed. Formal candidate, freeze, production and full-page acceptance pending.',
  files={str(p.relative_to(R)):sha(p) for p in sorted(files)})
 with target.open('x') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
 print('75 tests;36 responsive cases;12 current viewed captures. Ready for formal candidate.')
if __name__=='__main__':main()
