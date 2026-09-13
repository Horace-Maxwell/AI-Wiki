"""Preserve pre-012a publication content and verify exact accepted candidates."""
from pathlib import Path
import difflib,hashlib,json,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-012';BASE='93d155c5819f10bcb0b4b5ba64af8e4d51c7efeb';TOPICS=['pixelcnn', 'variational-autoencoders', 'elbo', 'reparameterization']
JSON=['src/data/aliases.json','src/data/topic-guides.json','src/data/reviews.json'];TS=['src/data/sources.ts','src/data/checks.ts','src/data/relationships.ts'];EXCEPTIONS={'package.json','package-lock.json','docs/QA.md','README.md','docs/PROGRESS.md','docs/coverage.json','editorial/pending-012/NEXT.md'}
def old(name):return subprocess.check_output(['git','show',BASE+':'+name],cwd=R)
def sha(data):return hashlib.sha256(data).hexdigest()
def main():
 errors=[];objects={};exact=0;recovery=0
 before_package=json.loads(old('package.json'));after_package=json.loads((R/'package.json').read_text())
 before_package['dependencies']['katex']='0.16.47'
 before_package['scripts']['check']='node --test tests/katex-version.node.mjs && node scripts/astro.mjs check'
 if before_package!=after_package:errors.append('Unexpected package manifest change')
 before_lock=json.loads(old('package-lock.json'));after_lock=json.loads((R/'package-lock.json').read_text())
 packages=before_lock['packages'];root=packages[''];root['dependencies']['katex']='0.16.47'
 packages['node_modules/katex']=packages['node_modules/rehype-katex/node_modules/katex']
 packages['node_modules/commander']=packages['node_modules/rehype-katex/node_modules/commander']
 for parent in ['rehype-katex','micromark-extension-math']:
  for child in ['katex','commander']:del packages[f'node_modules/{parent}/node_modules/{child}']
 if before_lock!=after_lock:errors.append('Unexpected lockfile change beyond CSS/renderer alignment and deduplication')

 inserted={} # Baseline already includes the validated figure insertion; preserve these exact draft bytes.
 for name,item in inserted.items():
  text=(R/name).read_text()
  if text.count(item['block'])!=1 or text.replace(item['block'],'',1).encode()!=old(name):errors.append('Draft body was not preserved beyond figure insertion: '+name)
 for name in JSON:
  before=json.loads(old(name));after=json.loads((R/name).read_text());objects[name]=len(before)
  if any(after.get(k)!=v for k,v in before.items()) or set(after)-set(before)!=set(TOPICS):errors.append('Old objects or additions differ: '+name)
 for name in TS:
  diff=difflib.SequenceMatcher(None,old(name).splitlines(True),(R/name).read_bytes().splitlines(True),autojunk=False)
  if any(tag not in ('equal','insert') for tag,*_ in diff.get_opcodes()):errors.append('Non-insertion data change: '+name)
 for item in subprocess.check_output(['git','ls-tree','-rz',BASE],cwd=R).split(b'\0'):
  if not item:continue
  header,name=item.split(b'\t',1);name=name.decode()
  if name in EXCEPTIONS or name in JSON+TS:continue
  if name in inserted:continue
  path=R/name
  if not path.is_file():errors.append('Missing baseline file: '+name);continue
  data=path.read_bytes();oid=header.decode().split()[2]
  if hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()!=oid:errors.append('Baseline bytes differ: '+name)
  exact+=1;recovery+=name.startswith('editorial/recovery-2026-09-07-desktop/payload/')
 for name in ['docs/QA.md','editorial/pending-012/NEXT.md']:
  if not (R/name).read_bytes().endswith(old(name)):errors.append('Lost history: '+name)
 stage=json.loads((P/'stage-validation-012a.json').read_text())
 for name,value in stage['candidateFiles'].items():
  if sha((R/name).read_bytes())!=value:errors.append('Candidate differs: '+name)
 for topic in TOPICS:
  for lang in ['en','zh']:
   draft=(P/f'drafts-012a/{topic}/{lang}.mdx').read_text().split('---\n',2)[2];published=(R/f'src/content/articles/{lang}/{topic}.mdx').read_text().split('---\n',2)[2]
   if draft!=published:errors.append('Authored body differs: '+topic+'/'+lang)
 coverage=json.loads((R/'docs/coverage.json').read_text())['actual'];assert coverage['bilingualTopics']==554 and coverage['articles']==1108 and coverage['paperGuides']==0
 report={'status':'failed' if errors else 'passed','date':'2026-09-13','base':BASE,'exactPriorFiles':exact,'recoveryPayloads':recovery,'unchangedJsonObjects':objects,'candidateFiles':len(stage['candidateFiles']),'frozenPayloads':24,'errors':errors,'scope':'Old blobs/objects including earlier corrections, insertion-only data, exact authored body and accepted candidate. Whole edition remains incomplete.'}
 with (P/'preservation-012a-publication.json').open('x') as out:json.dump(report,out,indent=2);out.write('\n')
 print(json.dumps({k:v for k,v in report.items() if k!='scope'}));assert not errors
if __name__=='__main__':main()
