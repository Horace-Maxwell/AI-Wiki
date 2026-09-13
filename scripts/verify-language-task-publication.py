"""Check 011a old-content preservation and exact validated-candidate publication."""
from pathlib import Path
import difflib,hashlib,json,re,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-011';BASE='ade5475158c09808a9ad564b9e234e05c5ef21aa'
TOPICS=['semantic-role-labeling','coreference','information-extraction','relation-extraction','sentiment-analysis','text-classification']
JSON=['src/data/aliases.json','src/data/topic-guides.json','src/data/reviews.json'];TS=['src/data/sources.ts','src/data/checks.ts','src/data/relationships.ts']
EXCEPTIONS={'docs/QA.md','README.md','docs/PROGRESS.md','docs/coverage.json','editorial/pending-011/NEXT.md'}
EXCEPTIONS.update({'.github/workflows/check.yml','docs/governance/VALIDATION.md','docs/governance/DECISIONS.md'})
EXCEPTIONS.update(f'editorial/pending-011/drafts-011a/{t}/{l}.mdx' for t in TOPICS for l in ('en','zh'))
def old(name):return subprocess.check_output(['git','show',BASE+':'+name],cwd=R)
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 errors=[];counts={}
 for name in JSON:
  before=json.loads(old(name));after=json.loads((R/name).read_bytes());counts[name]=len(before)
  if any(k not in after or after[k]!=v for k,v in before.items()):errors.append('Old JSON changed: '+name)
  if set(after)-set(before)!=set(TOPICS):errors.append('Unexpected additions: '+name)
 for name in TS+['.github/workflows/check.yml','docs/governance/VALIDATION.md','docs/governance/DECISIONS.md']:
  diff=difflib.SequenceMatcher(None,old(name).splitlines(True),(R/name).read_bytes().splitlines(True),autojunk=False)
  if any(tag not in ('equal','insert') for tag,*_ in diff.get_opcodes()):errors.append('Non-insertion TS change: '+name)
 exact=0;recovery=0
 for entry in subprocess.check_output(['git','ls-tree','-rz',BASE],cwd=R).split(b'\0'):
  if not entry:continue
  meta,raw=entry.split(b'\t',1);name=raw.decode();oid=meta.decode().split()[2]
  if name in EXCEPTIONS or name in JSON+TS:continue
  if not (R/name).is_file():errors.append('Missing baseline file: '+name);continue
  data=(R/name).read_bytes()
  if hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()!=oid:errors.append('Baseline bytes changed: '+name)
  exact+=1;recovery+=name.startswith('editorial/recovery-2026-09-07-desktop/payload/')
 for name in ('docs/QA.md','editorial/pending-011/NEXT.md'):
  if not (R/name).read_bytes().endswith(old(name)):errors.append('Lost history: '+name)
 stage=json.loads((P/'stage-validation-011a.json').read_text())
 correction=json.loads((R/'editorial/corrections/011a-literal-sets/correction.json').read_text())
 deviations=dict(correction['files']);deviations['src/data/reviews.json']=correction['reviewContainer']
 for name,value in stage['candidateFiles'].items():
  if name in deviations:
   if deviations[name]['before']!=value or sha((R/name).read_bytes())!=deviations[name]['after']:errors.append('Correction differs: '+name)
  elif sha((R/name).read_bytes())!=value:errors.append('Candidate differs: '+name)
 for t in TOPICS:
  for l in ('en','zh'):
   original=old(f'editorial/pending-011/drafts-011a/{t}/{l}.mdx').decode().split('---\n',2)[2]
   body=(P/t/f'{l}.mdx').read_text().split('---\n',2)[2]
   stripped=re.sub(r'<figure data-language-task-figure="[^"]+">.*?</figure>\n\n','',body,flags=re.S)
   if stripped!=original:errors.append('Unexpected body edit: '+t+'/'+l)
 coverage=json.loads((R/'docs/coverage.json').read_text())['actual']
 assert coverage['bilingualTopics']==506 and coverage['articles']==1012 and coverage['paperGuides']==0
 report={'status':'failed' if errors else 'passed','date':'2026-09-12','base':BASE,'baselineExactFiles':exact,'recoveryPayloads':recovery,'unchangedJsonObjects':counts,'candidateFiles':len(stage['candidateFiles']),'frozenPayloads':36,'documentedCandidateCorrections':list(deviations),'errors':errors,'scope':'Old blobs and JSON objects, insertion-only TS, original body plus figures, final candidate bytes. Does not certify all 1000-topic content targets.'}
 with (P/'preservation-011a-publication.json').open('x') as out:out.write(json.dumps(report,indent=2)+'\n')
 print(json.dumps(report,indent=2));assert not errors
if __name__=='__main__':main()
