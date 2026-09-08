"""Preserve the f251cf9 figure baseline and validate the two 010x additions.

JSON containers retain every prior value; production TS containers only insert
bytes. All other baseline blobs stay exact except declared progress/snapshots.
Frozen drafts and their original code are separately bound by formal tests.
"""
from pathlib import Path
import difflib, hashlib, json, subprocess
ROOT=Path(__file__).resolve().parents[1];BASE='f251cf961f4777cabf190e9fbd2f09fb6ea7d9f2'
TOPICS=['visual-data-augmentation','vision-robustness']
JSON_FILES=['src/data/aliases.json','src/data/topic-guides.json','src/data/reviews.json']
TS_FILES=['src/data/sources.ts','src/data/checks.ts','src/data/relationships.ts']
EXCEPTIONS={'src/components/SearchDialog.tsx','docs/QA.md','README.md','docs/PROGRESS.md','docs/coverage.json','editorial/pending-010/NEXT.md','editorial/pending-010/draft-validation-010x.json'}
for t in TOPICS:EXCEPTIONS.update(f'editorial/pending-010/{t}/{n}' for n in ['en.mdx','zh.mdx'])

def old(name):return subprocess.check_output(['git','show',BASE+':'+name],cwd=ROOT)
errors=[];json_counts={}
archive=ROOT/'editorial/corrections/010x-search-pagination/SearchDialog.before.tsx.txt'
if archive.read_bytes()!=old('src/components/SearchDialog.tsx'):errors.append('Original search component archive changed')
recorded=(ROOT/'editorial/corrections/010x-search-pagination/change.diff').read_bytes()
actual=subprocess.check_output(['git','diff',BASE,'--','src/components/SearchDialog.tsx'],cwd=ROOT)
if actual!=recorded:errors.append('Search change differs from reviewed correction diff')
for name in JSON_FILES:
 before=json.loads(old(name));after=json.loads((ROOT/name).read_bytes());json_counts[name]=len(before)
 if any(k not in after or after[k]!=v for k,v in before.items()):errors.append('Old JSON objects changed: '+name)
 if set(after)-set(before)!=set(TOPICS):errors.append('Unexpected additions: '+name)
for name in TS_FILES:
 before=old(name).decode();after=(ROOT/name).read_text()
 # All original characters must remain in order. Content/type validation rejects duplicate IDs separately.
 matcher=difflib.SequenceMatcher(None,before.splitlines(keepends=True),after.splitlines(keepends=True),autojunk=False)
 if any(tag not in ['equal','insert'] for tag,*_ in matcher.get_opcodes()):errors.append('Non-insertion TS edit: '+name)
entries=subprocess.check_output(['git','ls-tree','-rz',BASE],cwd=ROOT).split(b'\0');exact=0;recovery=0
for entry in entries:
 if not entry:continue
 meta,name=entry.split(b'\t',1);mode,kind,oid=meta.decode().split();name=name.decode()
 if name in EXCEPTIONS or name in JSON_FILES+TS_FILES:continue
 data=(ROOT/name).read_bytes()
 if hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()!=oid:errors.append('Baseline bytes changed: '+name)
 exact+=1;recovery+=name.startswith('editorial/recovery-2026-09-07-desktop/payload/')
for name in ['editorial/pending-010/NEXT.md','docs/QA.md']:
 if not (ROOT/name).read_bytes().endswith(old(name)):errors.append('Prepended history lost: '+name)
for t in TOPICS:
 folder=ROOT/'editorial/pending-010'/t;hashes=json.loads((folder/'sha256.json').read_text())
 if len(hashes)!=6:errors.append('Incorrect frozen count '+t)
 for name,digest in hashes.items():
  if hashlib.sha256((folder/name).read_bytes()).hexdigest()!=digest:errors.append('Frozen mismatch '+t+'/'+name)
 for lang in ['en','zh']:
  before=old(f'editorial/pending-010/{t}/{lang}.mdx').decode().split('---\n',2)[2]
  current=(folder/f'{lang}.mdx').read_text().split('---\n',2)[2]
  if before!=current:errors.append('Draft body changed '+t+'/'+lang)
report={'base':BASE,'status':'passed' if not errors else 'failed','exactBaselineBlobs':exact,'preservedOldJSONObjects':json_counts,'insertOnlyTSFiles':TS_FILES,'recoveryPayloadBlobs':recovery,'frozenFiles':12,'draftBodiesUnchanged':4,'declaredMutablePaths':sorted(EXCEPTIONS),'errors':errors}
(ROOT/'editorial/pending-010/preservation-010x-publication.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(report,ensure_ascii=False));raise SystemExit(bool(errors))
