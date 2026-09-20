"""Verify additive 013d publication, new drafts and preserved prior payloads."""
from pathlib import Path
import argparse,difflib,hashlib,json,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013'
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--baseline',required=True);args=parser.parse_args()
 out=P/'preservation-013d-publication.json';assert not out.exists()
 def old(name):return subprocess.check_output(['git','show',args.baseline+':'+name],cwd=R)
 tracked={}
 for row in subprocess.check_output(['git','ls-tree','-rz',args.baseline],cwd=R).split(b'\0'):
  if row:
   header,name=row.split(b'\t',1);tracked[name.decode()]=header.decode().split()[2]
 topics=set(json.loads((P/'settings-013d.json').read_text()));insertion=json.loads((P/'figure-insertion-013d.json').read_text())['files']
 prior=json.loads((P/'checkpoint-013d-drafts.json').read_text());errors=[];objects={};exact=0;recovery=0
 for name,record in insertion.items():
  assert name not in tracked,'This increment starts from new, previously uncommitted drafts'
  text=(R/name).read_text()
  if text.count(record['block'])!=1 or sha(text.replace(record['block'],'',1).encode())!=record['before'] or record['before']!=prior['files'][name]:errors.append('Nonreversible draft: '+name)
 data_json=['src/data/aliases.json','src/data/topic-guides.json','src/data/reviews.json'];data_ts=['src/data/sources.ts','src/data/checks.ts','src/data/relationships.ts']
 for name in data_json:
  before=json.loads(old(name));after=json.loads((R/name).read_text());objects[name]=len(before)
  if any(after.get(k)!=v for k,v in before.items()) or set(after)-set(before)!=topics:errors.append('Nonadditive metadata: '+name)
 for name in data_ts:
  diff=difflib.SequenceMatcher(None,old(name).splitlines(True),(R/name).read_bytes().splitlines(True),autojunk=False)
  if any(tag not in ('equal','insert') for tag,*_ in diff.get_opcodes()):errors.append('Non-insertion data: '+name)
 exceptions={'README.md','docs/PROGRESS.md','docs/QA.md','docs/coverage.json','editorial/pending-013/NEXT.md',*data_json,*data_ts}
 for name,oid in tracked.items():
  if name in exceptions:continue
  f=R/name
  if not f.is_file():errors.append('Lost baseline file: '+name);continue
  b=f.read_bytes()
  if hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()!=oid:errors.append('Changed baseline bytes: '+name)
  exact+=1;recovery+=name.startswith('editorial/recovery-2026-09-07-desktop/payload/')
 for name in ['docs/QA.md','editorial/pending-013/NEXT.md']:
  if not (R/name).read_bytes().endswith(old(name)):errors.append('Lost document history: '+name)
 stage=json.loads((P/'stage-validation-013d.json').read_text());assert stage['status']=='passed'
 correction=json.loads((R/'editorial/corrections/013d-adapter-grid-scope/manifest.json').read_text())
 for name,item in correction['files'].items():
  assert sha((R/item['original']).read_bytes())==item['before'] and sha((R/name).read_bytes())==item['after']
 for name,digest in stage['candidateFiles'].items():
  if name in correction['files']:
   item=correction['files'][name]
   if sha((R/item['original']).read_bytes())!=digest:errors.append('Original candidate mismatch: '+name)
  elif sha((R/name).read_bytes())!=digest:errors.append('Candidate mismatch: '+name)
 for t in topics:
  for lang in ['en','zh']:
   a=(P/f'drafts-013d/{t}/{lang}.mdx').read_text().split('---\n',2)[2]
   b=(R/f'src/content/articles/{lang}/{t}.mdx').read_text().split('---\n',2)[2]
   if t=='adapters':
    before,after=correction['files'][f'src/content/articles/{lang}/{t}.mdx']['replacement'];assert a.count(before)==1;a=a.replace(before,after,1)
   if a!=b:errors.append('Authored body differs outside correction: '+t+'/'+lang)
 report=dict(status='failed' if errors else 'passed',baseline=args.baseline,exactPriorFiles=exact,recoveryPayloads=recovery,unchangedJsonObjects=objects,candidateFiles=len(stage['candidateFiles']),frozenPayloads=6*len(topics),errors=errors,scope='Exact old files and metadata; twelve new drafts reverse to reviewed originals. No old code or dependency changes. Candidate equals publication except exact documented bilingual grid-scope correction and review binding; no quality/CI inference.')
 with out.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
 print(json.dumps(report));assert not errors
if __name__=='__main__':main()
