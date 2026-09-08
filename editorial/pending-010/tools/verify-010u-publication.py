"""Snapshot-specific preservation audit for NeRF publication 010u."""
from pathlib import Path
import hashlib,json,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
BASE='661b65ec8721820c419586cb9f75abba28f8022f'
ALLOWED={'editorial/pending-010/preflight-010u/README.md', 'docs/research/010-radiance-fields-preparation.md', 'editorial/pending-010/NEXT.md', 'src/data/reviews.json', 'README.md', 'src/data/timeline.ts', 'src/data/aliases.json', 'editorial/pending-010/nerf/metadata.json', 'src/data/topic-guides.json', 'src/data/checks.ts', 'docs/PROGRESS.md', 'src/data/sources.ts', 'docs/coverage.json', 'src/data/relationships.ts', 'docs/QA.md', 'editorial/pending-010/nerf/zh.mdx', 'editorial/pending-010/nerf/en.mdx'}
def old(path):return subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT)
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
count=recovery=0;changed=[]
for item in subprocess.check_output(['git','ls-tree','-rz',BASE],cwd=ROOT).split(b'\0'):
 if not item:continue
 header,name=item.split(b'\t',1);name=name.decode();p=ROOT/name;assert p.is_file(),name
 data=p.read_bytes();blob=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
 if blob!=header.split()[2].decode():assert name in ALLOWED,name;changed.append(name)
 if name.startswith('editorial/recovery-2026-09-07-desktop/payload/'):
  assert blob==header.split()[2].decode(),name;recovery+=1
 count+=1
assert recovery==137
old_records={}
for name in ['reviews.json','aliases.json','topic-guides.json']:
 previous=json.loads(old('src/data/'+name));current=json.loads((ROOT/'src/data'/name).read_text())
 for key,value in previous.items():assert current[key]==value,(name,key)
 old_records[name]=len(previous)
def snapshot(folder):
 code=';'.join([f'import {{sources}} from {json.dumps((folder/"sources.ts").as_uri())}',f'import {{timeline}} from {json.dumps((folder/"timeline.ts").as_uri())}',f'import {{prerequisites,relatedPairs,historicalInfluences}} from {json.dumps((folder/"relationships.ts").as_uri())}',f'import {{checks}} from {json.dumps((folder/"checks.ts").as_uri())}','console.log(JSON.stringify({sources,timeline,prerequisites,relatedPairs,historicalInfluences,checks}))'])
 return json.loads(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',code],cwd=ROOT))
with tempfile.TemporaryDirectory(prefix='aiwiki-010u-preservation-') as temp:
 folder=Path(temp)
 for name in ['sources.ts','timeline.ts','relationships.ts','checks.ts']:(folder/name).write_bytes(old('src/data/'+name))
 previous=snapshot(folder)
current=snapshot(ROOT/'src/data')
for name in ['sources','timeline']:
 lookup={r['id']:r for r in current[name]}
 for r in previous[name]:assert lookup[r['id']]==r,(name,r['id'])
 old_records[name]=len(previous[name])
for name in ['prerequisites','checks']:
 for key,value in previous[name].items():assert current[name][key]==value,(name,key)
assert current['historicalInfluences']==previous['historicalInfluences']
assert {tuple(p) for p in previous['relatedPairs']}<={tuple(p) for p in current['relatedPairs']}
assert (ROOT/'tests/e2e/wiki.spec.ts').read_bytes().startswith(old('tests/e2e/wiki.spec.ts'))
assert old('editorial/pending-010/NEXT.md') in (ROOT/'editorial/pending-010/NEXT.md').read_bytes()
reviews=json.loads((ROOT/'src/data/reviews.json').read_text());frozen=deps=0
for topic in ['nerf']:
 folder=ROOT/f'editorial/pending-010/{topic}'
 for name,value in json.loads((folder/'sha256.json').read_text()).items():assert digest(folder/name)==value,(topic,name);frozen+=1
 for locale,value in reviews[topic]['files'].items():assert digest(ROOT/f'src/content/articles/{locale}/{topic}.mdx')==value
 for path,value in reviews[topic]['dependencies'].items():assert digest(ROOT/path)==value,path;deps+=1
renderer=json.loads((ROOT/'editorial/pending-010/illustration-renderer-010u.json').read_text());assert digest(ROOT/renderer['path'])==renderer['sha256']
assert len(reviews)==478 and len(current['sources'])==1085 and len(current['timeline'])==298
# Exact scope of the sole post-freeze correction.
correction=json.loads((ROOT/'editorial/corrections/010u-chinese-emphasis/manifest.json').read_text())
original=(ROOT/correction['original']).read_bytes()
assert original==(ROOT/'editorial/pending-010/nerf/zh.mdx').read_bytes()
assert hashlib.sha256(original).hexdigest()==correction['originalSha256']
assert digest(ROOT/correction['file'])==correction['correctedSha256']
restored=(ROOT/correction['file']).read_text()
for span in correction['exactSpans']:restored=restored.replace('<strong>'+span+'</strong>','**'+span+'**',1)
assert restored.encode()==original
result={'baseline':BASE,'oldTrackedFilesVerified':count,'oldRecordsPreserved':old_records,'oldRelationshipsAndChecksPreserved':True,'oldE2ETestsAndHandoffRetained':True,'recoveryFilesVerified':recovery,'newFrozenFilesVerified':frozen,'illustrationDependenciesVerified':deps,'rendererBindingVerified':True,'chineseEmphasisRoundTripVerified':True,'allowedChangedOldPaths':changed,'method':'Every baseline path exists and its Git blob hash is compared. Old structured records are imported offline from the baseline and compared by ID. Frozen originals, article reviews, figure dependencies, renderer and exact scoped Chinese emphasis change are checked separately.'}
(ROOT/'editorial/pending-010/preservation-010u-publication.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='allowedChangedOldPaths'},ensure_ascii=False))
