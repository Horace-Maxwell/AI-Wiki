"""Preserve pre-012b publication content and verify exact accepted candidates."""
from pathlib import Path
import difflib,hashlib,json,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-012';BASE='59e78349b956c6472c7022eda9eccc785296a792';TOPICS=['vqvae','gans','gan-training','wgan']
JSON=['src/data/aliases.json','src/data/topic-guides.json','src/data/reviews.json'];TS=['src/data/sources.ts','src/data/checks.ts','src/data/relationships.ts'];EXCEPTIONS={'docs/QA.md','README.md','docs/PROGRESS.md','docs/coverage.json','editorial/pending-012/NEXT.md'}
def old(name):return subprocess.check_output(['git','show',BASE+':'+name],cwd=R)
def sha(data):return hashlib.sha256(data).hexdigest()
def main():
 errors=[];objects={};exact=0;recovery=0
 correction=json.loads((R/'editorial/corrections/012b-wgan-slope-magnitude/manifest.json').read_text())
 for name,item in correction['files'].items():
  if sha((R/item['original']).read_bytes())!=item['before'] or sha((R/name).read_bytes())!=item['after']:errors.append('Correction bytes differ: '+name)
 inserted=json.loads((P/'figure-insertion-012b.json').read_text())['files']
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
 stage=json.loads((P/'stage-validation-012b.json').read_text())
 for name,value in stage['candidateFiles'].items():
  if sha((R/name).read_bytes())!=value:
   item=correction['files'].get(name)
   if not item or item['before']!=value or sha((R/name).read_bytes())!=item['after']:errors.append('Candidate differs beyond preserved correction: '+name)
 for topic in TOPICS:
  for lang in ['en','zh']:
   draft=(P/f'drafts-012b/{topic}/{lang}.mdx').read_text().split('---\n',2)[2];published=(R/f'src/content/articles/{lang}/{topic}.mdx').read_text().split('---\n',2)[2]
   if topic=='wgan':
    before,after=correction['files'][f'src/content/articles/{lang}/wgan.mdx']['replacement'];assert draft.count(before)==1;draft=draft.replace(before,after,1)
   if draft!=published:errors.append('Authored body differs: '+topic+'/'+lang)
 coverage=json.loads((R/'docs/coverage.json').read_text())['actual'];assert coverage['bilingualTopics']==558 and coverage['articles']==1116 and coverage['paperGuides']==0
 report={'status':'failed' if errors else 'passed','date':'2026-09-13','base':BASE,'exactPriorFiles':exact,'recoveryPayloads':recovery,'unchangedJsonObjects':objects,'candidateFiles':len(stage['candidateFiles']),'frozenPayloads':24,'errors':errors,'scope':'Old blobs/objects including earlier corrections, insertion-only data, exact authored body and accepted candidate. Whole edition remains incomplete.'}
 report['postFreezeCorrection']='Exact two-language magnitude wording and figure headings; immutable payloads unchanged.'
 with (P/'preservation-012b-corrected.json').open('x') as out:json.dump(report,out,indent=2);out.write('\n')
 print(json.dumps({k:v for k,v in report.items() if k!='scope'}));assert not errors
if __name__=='__main__':main()
