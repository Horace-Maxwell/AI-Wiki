"""Preserve the 1a5894a draft baseline and validate the three 010ab NLP additions.

JSON containers retain every prior value; production TS containers only insert
bytes. All other baseline blobs stay exact except declared progress/snapshots.
Frozen drafts and their original code are separately bound by formal tests.
"""
from pathlib import Path
import difflib, hashlib, json, re, subprocess
ROOT=Path(__file__).resolve().parents[1];BASE='1a5894aa8d6883670eddbdd6af1792236db25816'
TOPICS=['word2vec','glove','fasttext']
JSON_FILES=['src/data/aliases.json','src/data/topic-guides.json','src/data/reviews.json']
TS_FILES=['src/data/sources.ts','src/data/checks.ts','src/data/relationships.ts','.github/workflows/check.yml']
REVIEWED_FILES=['.gitignore','package.json','package-lock.json','scripts/sync-search.mjs','src/components/SearchDialog.tsx']
EXCEPTIONS={'docs/QA.md','README.md','docs/PROGRESS.md','docs/coverage.json','editorial/pending-010/NEXT.md'}
for t in TOPICS:EXCEPTIONS.update(f'editorial/pending-010/drafts-010ab/{t}/{n}' for n in ['en.mdx','zh.mdx'])

def old(name):return subprocess.check_output(['git','show',BASE+':'+name],cwd=ROOT)
errors=[];json_counts={}
patch_path=ROOT/'editorial/pending-010/publication-evidence-010ab/search-integration.diff'
actual_patch=subprocess.check_output(['git','diff','--no-ext-diff',BASE,'--',*REVIEWED_FILES],cwd=ROOT)
if actual_patch!=patch_path.read_bytes():errors.append('Reviewed search integration patch differs')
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
 if name in EXCEPTIONS or name in JSON_FILES+TS_FILES+REVIEWED_FILES:continue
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
  before=old(f'editorial/pending-010/drafts-010ab/{t}/{lang}.mdx').decode().split('---\n',2)[2]
  current=(folder/f'{lang}.mdx').read_text().split('---\n',2)[2]
  without_figure=re.sub(r'<figure data-word-vector-figure="[^"]+">.*?</figure>\n\n','',current,flags=re.S)
  if before!=without_figure:errors.append('Draft prose changed beyond inserted figure '+t+'/'+lang)
before_readme=old('README.md').decode();after_readme=(ROOT/'README.md').read_text()
if before_readme.replace('492 个主题的 984 篇','495 个主题的 990 篇',1)!=after_readme:errors.append('Unexpected README edit')
before_progress=old('docs/PROGRESS.md').decode();after_progress=(ROOT/'docs/PROGRESS.md').read_text()
marker='第10批新增词袋、TF-IDF与语言模型平滑：'
head,tail=before_progress.split(marker,1)
for a,b in [('492','495'),('984','990'),('415','418'),('42/50','45/50')]:head=head.replace(a,b)
current_head,current_tail=after_progress.split(marker,1)
if current_tail!=tail or not current_head.startswith(head):errors.append('Historical progress changed')
inserted=current_head[len(head):]
if inserted.count('第10批新增Word2vec、GloVe与fastText')!=1 or 'research/010-word-vectors-publication.md' not in inserted:errors.append('Missing explicit new progress entry')
before_coverage=json.loads(old('docs/coverage.json'));after_coverage=json.loads((ROOT/'docs/coverage.json').read_text())
if before_coverage['targets']!=after_coverage['targets'] or before_coverage['editionCutoff']!=after_coverage['editionCutoff']:errors.append('Edition targets changed')
report={'base':BASE,'status':'passed' if not errors else 'failed','exactBaselineBlobs':exact,'preservedOldJSONObjects':json_counts,'insertOnlyTSFiles':TS_FILES,'recoveryPayloadBlobs':recovery,'frozenFiles':18,'draftBodiesPreservedExceptFigures':6,'declaredMutablePaths':sorted(EXCEPTIONS),'reviewedSearchIntegrationFiles':REVIEWED_FILES,'reviewedPatchSHA256':hashlib.sha256(actual_patch).hexdigest(),'errors':errors}
destination=ROOT/'editorial/pending-010/preservation-010ab-publication.json'
with destination.open('x') as output: output.write(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(report,ensure_ascii=False));raise SystemExit(bool(errors))
