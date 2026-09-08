"""Compare every blob in an explicit Git revision with current filesystem bytes.

Optional prepend-only exceptions keep the entire historical file as a suffix.
Does not infer semantic equivalence, validate new content or prove remote backup.
"""
from pathlib import Path
import argparse, hashlib, json, os, subprocess

ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--base',required=True)
parser.add_argument('--allow-prepend',action='append',default=[])
parser.add_argument('--report',required=True)
args=parser.parse_args()
base=subprocess.check_output(['git','rev-parse','--verify',args.base+'^{commit}'],cwd=ROOT,text=True).strip()
entries=subprocess.check_output(['git','ls-tree','-rz',base],cwd=ROOT).split(b'\0')
failures=[];count=0;recovery=0;exceptions=[]
for entry in entries:
    if not entry:continue
    meta,name=entry.split(b'\t',1);mode,kind,oid=meta.decode().split();name=os.fsdecode(name)
    if kind!='blob':failures.append({'path':name,'reason':'Unsupported non-blob entry'});continue
    path=ROOT/name
    try:data=os.fsencode(os.readlink(path)) if mode=='120000' else path.read_bytes()
    except OSError as error:failures.append({'path':name,'reason':str(error)});continue
    actual=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
    if actual!=oid:
        if name in args.allow_prepend:
            old=subprocess.check_output(['git','cat-file','blob',oid],cwd=ROOT)
            if data.endswith(old):exceptions.append({'path':name,'addedBytes':len(data)-len(old)})
            else:failures.append({'path':name,'reason':'Old bytes are not preserved as suffix'})
        else:failures.append({'path':name,'reason':'Content differs from base'})
    count+=1
    recovery+=name.startswith('editorial/recovery-2026-09-07-desktop/payload/')
report={'base':base,'status':'passed' if not failures else 'failed','trackedBlobsCompared':count,'recoveryPayloadBlobsCompared':recovery,'prependExceptions':exceptions,'failures':failures,'scope':'All baseline tracked blob bytes, including symbolic-link targets; not permissions, untracked files, semantic review or remote state.'}
output=ROOT/args.report
output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='scope'},ensure_ascii=False))
raise SystemExit(bool(failures))
