"""Snapshot-specific preservation audit for SfM/point-cloud publication 010t."""
from pathlib import Path
import hashlib,json,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
BASE='424122bc3b719039f5fa5516723562b5e91333bf'
ALLOWED={'README.md','docs/PROGRESS.md','docs/QA.md','docs/coverage.json','docs/research/010-sfm-points-preparation.md','editorial/pending-010/NEXT.md','editorial/pending-010/preflight-010t/README.md','editorial/pending-010/structure-from-motion/en.mdx','editorial/pending-010/structure-from-motion/zh.mdx','editorial/pending-010/point-clouds/en.mdx','editorial/pending-010/point-clouds/zh.mdx','editorial/pending-010/point-clouds/metadata.json','src/data/aliases.json','src/data/checks.ts','src/data/relationships.ts','src/data/reviews.json','src/data/sources.ts','src/data/timeline.ts','src/data/topic-guides.json','src/styles/global.css','tests/e2e/wiki.spec.ts'}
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
with tempfile.TemporaryDirectory(prefix='aiwiki-010t-preservation-') as temp:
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
for topic in ['structure-from-motion','point-clouds']:
 folder=ROOT/f'editorial/pending-010/{topic}'
 for name,value in json.loads((folder/'sha256.json').read_text()).items():assert digest(folder/name)==value,(topic,name);frozen+=1
 for locale,value in reviews[topic]['files'].items():assert digest(ROOT/f'src/content/articles/{locale}/{topic}.mdx')==value
 for path,value in reviews[topic]['dependencies'].items():assert digest(ROOT/path)==value,path;deps+=1
renderer=json.loads((ROOT/'editorial/pending-010/illustration-renderer-010t.json').read_text());assert digest(ROOT/renderer['path'])==renderer['sha256']
assert len(reviews)==477 and len(current['sources'])==1081 and len(current['timeline'])==297
# Prove the global style edit is only the reviewed default-figure margin rule.
rule=b'.article-prose figure:not([class]) {\n  margin: 1.8rem 0;\n}\n'
style=(ROOT/'src/styles/global.css').read_bytes();assert style.count(rule)==1
assert style.replace(rule,b'',1)==old('src/styles/global.css')
result={'baseline':BASE,'oldTrackedFilesVerified':count,'oldRecordsPreserved':old_records,'oldRelationshipsAndChecksPreserved':True,'oldE2ETestsAndHandoffRetained':True,'recoveryFilesVerified':recovery,'newFrozenFilesVerified':frozen,'illustrationDependenciesVerified':deps,'rendererBindingVerified':True,'onlyReviewedFigureMarginRuleAdded':True,'allowedChangedOldPaths':changed,'method':'Every baseline path exists and its Git blob hash is compared. Old structured records are imported offline from the baseline and compared by ID. Frozen originals, article reviews, figure dependencies, renderer and exact scoped CSS change are checked separately.'}
(ROOT/'editorial/pending-010/preservation-010t-publication.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='allowedChangedOldPaths'},ensure_ascii=False))
