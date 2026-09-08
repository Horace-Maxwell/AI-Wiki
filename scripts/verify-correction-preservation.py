"""Check baseline blobs, with an explicit exact patch and prepend-only logs.

Does not approve the patch's semantics. The caller must review every declared
changed file. A saved exact diff accounts for those changes; all others must
retain their bytes. Never writes to the checkout except a fresh report.
"""
from pathlib import Path
import argparse, hashlib, json, os, subprocess

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--base', required=True)
parser.add_argument('--changed', action='append', required=True)
parser.add_argument('--patch', type=Path, required=True)
parser.add_argument('--allow-prepend', action='append', default=[])
parser.add_argument('--report', type=Path, required=True)
args = parser.parse_args()
if args.report.exists(): raise ValueError('Preserve earlier evidence; choose a fresh report')
if set(args.changed) & set(args.allow_prepend): raise ValueError('Patch and prepend exceptions must be disjoint')
for name in args.changed + args.allow_prepend:
    if not (ROOT/name).resolve().is_relative_to(ROOT): raise ValueError('Repository-relative exceptions required')
base = subprocess.check_output(['git', 'rev-parse', '--verify', args.base+'^{commit}'], text=True, cwd=ROOT).strip()
actual_diff = subprocess.check_output(['git', 'diff', '--no-ext-diff', base, '--', *args.changed], cwd=ROOT)
if not actual_diff or actual_diff != args.patch.read_bytes(): raise ValueError('Saved patch does not match the entire current diff for declared files')
entries = subprocess.check_output(['git', 'ls-tree', '-rz', base], cwd=ROOT).split(b'\0')
failures=[]; exceptions=[]; count=0; recovery=0; found=set()
for entry in entries:
    if not entry: continue
    meta, raw_name = entry.split(b'\t', 1); mode, kind, oid = meta.decode().split(); name=os.fsdecode(raw_name)
    if kind != 'blob': failures.append({'path':name,'reason':'Unsupported non-blob entry'}); continue
    found.add(name); count+=1; recovery+=name.startswith('editorial/recovery-2026-09-07-desktop/payload/')
    try: data=os.fsencode(os.readlink(ROOT/name)) if mode=='120000' else (ROOT/name).read_bytes()
    except OSError as error: failures.append({'path':name,'reason':str(error)}); continue
    actual = hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
    if actual == oid: continue
    if name in args.changed:
        exceptions.append({'path':name,'type':'exact saved patch','beforeBlob':oid,'afterBlob':actual})
    elif name in args.allow_prepend and data.endswith(subprocess.check_output(['git','cat-file','blob',oid],cwd=ROOT)):
        exceptions.append({'path':name,'type':'prepend only','beforeBlob':oid,'afterBlob':actual})
    else: failures.append({'path':name,'reason':'Unexpected baseline change'})
for name in set(args.changed+args.allow_prepend)-found: failures.append({'path':name,'reason':'Exception absent from baseline'})
report={'base':base,'status':'failed' if failures else 'passed','baselineBlobsCompared':count,
        'recoveryPayloadBlobsCompared':recovery,'exceptions':exceptions,'failures':failures,
        'patch':str(args.patch),'patchSHA256':hashlib.sha256(actual_diff).hexdigest(),
        'scope':'Every baseline blob byte or symlink target. Explicit reviewed diff and prepend-only exceptions. Not patch correctness, file modes, new-file completeness or remote verification.'}
with args.report.open('x') as out: json.dump(report,out,ensure_ascii=False,indent=2); out.write('\n')
print(json.dumps({key:report[key] for key in ['status','baselineBlobsCompared','recoveryPayloadBlobsCompared','failures']}))
raise SystemExit(bool(failures))
