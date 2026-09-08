"""Snapshot-specific preservation check for publication 010s; no network needed."""
from pathlib import Path
import hashlib,json,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
BASE='ccb0aca71919b37d1458d826ce57992e3aaee015'
ALLOWED={'README.md','docs/PROGRESS.md','docs/QA.md','docs/coverage.json','docs/research/010-depth-stereo-preparation.md','editorial/pending-010/NEXT.md','editorial/pending-010/depth-estimation/README.md','editorial/pending-010/depth-estimation/en.mdx','editorial/pending-010/depth-estimation/zh.mdx','editorial/pending-010/preflight-010s/README.md','src/data/aliases.json','src/data/checks.ts','src/data/relationships.ts','src/data/reviews.json','src/data/sources.ts','src/data/timeline.ts','src/data/topic-guides.json','tests/e2e/wiki.spec.ts'}
def old(path):return subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT)
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
count=recovery=0;changed=[]
for item in subprocess.check_output(['git','ls-tree','-rz',BASE],cwd=ROOT).split(b'\0'):
 if not item:continue
 header,name=item.split(b'\t',1);name=name.decode();path=ROOT/name;assert path.is_file(),name
 data=path.read_bytes();blob=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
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
with tempfile.TemporaryDirectory(prefix='aiwiki-010s-preservation-') as temp:
 folder=Path(temp)
 for name in ['sources.ts','timeline.ts','relationships.ts','checks.ts']:(folder/name).write_bytes(old('src/data/'+name))
 previous=snapshot(folder)
current=snapshot(ROOT/'src/data')
for name in ['sources','timeline']:
 lookup={row['id']:row for row in current[name]}
 for row in previous[name]:assert lookup[row['id']]==row,(name,row['id'])
 old_records[name]=len(previous[name])
for name in ['prerequisites','checks']:
 for key,value in previous[name].items():assert current[name][key]==value,(name,key)
assert current['historicalInfluences']==previous['historicalInfluences']
assert {tuple(row) for row in previous['relatedPairs']} <= {tuple(row) for row in current['relatedPairs']}
assert (ROOT/'tests/e2e/wiki.spec.ts').read_bytes().startswith(old('tests/e2e/wiki.spec.ts'))
assert old('editorial/pending-010/NEXT.md') in (ROOT/'editorial/pending-010/NEXT.md').read_bytes()
reviews=json.loads((ROOT/'src/data/reviews.json').read_text());frozen=deps=0
for topic in ['depth-estimation','stereo-vision']:
 folder=ROOT/f'editorial/pending-010/{topic}'
 for name,value in json.loads((folder/'sha256.json').read_text()).items():assert digest(folder/name)==value,(topic,name);frozen+=1
 for locale,value in reviews[topic]['files'].items():assert digest(ROOT/f'src/content/articles/{locale}/{topic}.mdx')==value
 for name,value in reviews[topic]['dependencies'].items():assert digest(ROOT/name)==value,name;deps+=1
renderer=json.loads((ROOT/'editorial/pending-010/illustration-renderer-010s.json').read_text());assert digest(ROOT/renderer['path'])==renderer['sha256']
strong=json.loads((ROOT/'editorial/corrections/010s-chinese-emphasis/manifest.json').read_text());epi=json.loads((ROOT/'editorial/corrections/010s-epipolar-explanation/manifest.json').read_text())
for name,record in strong.items():
 assert digest(ROOT/record['original'])==record['originalSha256']
 if name.endswith('/depth-estimation.mdx'):assert digest(ROOT/name)==record['correctedSha256']
 else:assert epi['zh']['originalSha256']==record['correctedSha256']
for locale in ['en','zh']:
 row=epi[locale];assert digest(ROOT/row['original'])==row['originalSha256'];assert digest(ROOT/row['corrected'])==row['correctedSha256']
assert len(reviews)==475 and len(current['sources'])==1066 and len(current['timeline'])==294
result={'baseline':BASE,'oldTrackedFilesVerified':count,'oldRecordsPreserved':old_records,'oldPrerequisitesChecksRelatedPairsAndHistoricalInfluencesPreserved':True,'oldE2ETestsAndHandoffRetained':True,'recoveryFilesVerified':recovery,'newFrozenFilesVerified':frozen,'illustrationDependenciesVerified':deps,'rendererBindingVerified':True,'correctionOriginalsAndChainVerified':True,'allowedChangedOldPaths':changed,'method':'Every baseline file exists and its Git blob SHA is compared. Old data objects are imported offline from baseline snapshots and compared with current objects. Frozen files, review dependencies, renderer and ordered corrections are hashed separately.'}
(ROOT/'editorial/pending-010/preservation-010s.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(result,ensure_ascii=False))
