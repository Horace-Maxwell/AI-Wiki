"""Check additive publication against a Git baseline and accepted candidate.

Fresh 014f drafts must reverse exactly to their checked pre-insertion hashes. Policy/production
corrections require a separate verifier; this tool rejects unlisted changes.
"""
from pathlib import Path
import argparse,difflib,hashlib,json,subprocess
R=Path(__file__).resolve().parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for k in ['baseline','pending','group','output']:p.add_argument('--'+k,required=True)
 a=p.parse_args();P=R/a.pending;g=a.group;out=R/a.output;assert not out.exists()
 def old(name):return subprocess.check_output(['git','show',a.baseline+':'+name],cwd=R)
 topics=set(json.loads((P/f'settings-{g}.json').read_text()));inserted=json.loads((P/f'figure-insertion-{g}.json').read_text())['files'];errors=[];objects={};exact=0;recovery=0
 data_json=['src/data/aliases.json','src/data/topic-guides.json','src/data/reviews.json'];data_ts=['src/data/sources.ts','src/data/checks.ts','src/data/relationships.ts']
 exceptions={'README.md','docs/PROGRESS.md','docs/QA.md','docs/coverage.json',str((P/'NEXT.md').relative_to(R))}
 for name,item in inserted.items():
  text=(R/name).read_text()
  if subprocess.run(['git','cat-file','-e',a.baseline+':'+name],cwd=R,capture_output=True).returncode==0:errors.append('014f expects fresh draft, baseline already contains: '+name)
  if text.count(item['block'])!=1 or sha(text.replace(item['block'],'',1).encode())!=item['before']:errors.append('Non-figure draft change: '+name)
 for name in data_json:
  before=json.loads(old(name));after=json.loads((R/name).read_text());objects[name]=len(before)
  if any(after.get(k)!=v for k,v in before.items()) or set(after)-set(before)!=topics:errors.append('Nonadditive metadata: '+name)
 for name in data_ts:
  diff=difflib.SequenceMatcher(None,old(name).splitlines(True),(R/name).read_bytes().splitlines(True),autojunk=False)
  if any(tag not in ('equal','insert') for tag,*_ in diff.get_opcodes()):errors.append('Non-insertion data: '+name)
 for item in subprocess.check_output(['git','ls-tree','-rz',a.baseline],cwd=R).split(b'\0'):
  if not item:continue
  header,name=item.split(b'\t',1);name=name.decode()
  if name in exceptions or name in data_json+data_ts or name in inserted:continue
  f=R/name
  if not f.is_file():errors.append('Lost baseline file: '+name);continue
  b=f.read_bytes();oid=header.decode().split()[2]
  if hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()!=oid:errors.append('Changed baseline bytes: '+name)
  exact+=1;recovery+=name.startswith('editorial/recovery-2026-09-07-desktop/payload/')
 for name in ['docs/QA.md',str((P/'NEXT.md').relative_to(R))]:
  if not (R/name).read_bytes().endswith(old(name)):errors.append('Lost document history: '+name)
 stage=json.loads((P/f'stage-validation-{g}.json').read_text())
 assert stage['status']=='passed'
 for name,h in stage['candidateFiles'].items():
  if sha((R/name).read_bytes())!=h:errors.append('Candidate mismatch: '+name)
 for t in topics:
  for lang in ['en','zh']:
   draft=(P/f'drafts-{g}/{t}/{lang}.mdx').read_text().split('---\n',2)[2];production=(R/f'src/content/articles/{lang}/{t}.mdx').read_text().split('---\n',2)[2]
   if draft!=production:errors.append('Authored body differs: '+t+'/'+lang)
 report=dict(status='failed' if errors else 'passed',baseline=a.baseline,exactPriorFiles=exact,recoveryPayloads=recovery,unchangedJsonObjects=objects,candidateFiles=len(stage['candidateFiles']),frozenPayloads=6*len(topics),errors=errors,scope='Exact baseline files, additive data, reversible draft figures and exact accepted production candidate. Separate logs establish substantive review and final page behavior.')
 with out.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
 print(json.dumps(report));assert not errors
if __name__=='__main__':main()
