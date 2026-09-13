"""Validate each member of a local static tar.gz against the current dist tree."""
from pathlib import Path
import argparse,hashlib,json,tarfile
ROOT=Path(__file__).resolve().parents[1]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('archive',type=Path);parser.add_argument('--report',required=True,type=Path);args=parser.parse_args()
 expected={str(p.relative_to(ROOT/'dist')):sha(p) for p in (ROOT/'dist').rglob('*') if p.is_file()};seen={}
 with tarfile.open(args.archive,'r|gz') as tar:
  for member in tar:
   if member.isdir():continue
   assert member.isfile(),('Non-file member',member.name)
   name=member.name.removeprefix('./');assert name in expected and name not in seen,('Unexpected/duplicate member',name)
   seen[name]=hashlib.sha256(tar.extractfile(member).read()).hexdigest()
 assert seen==expected,'Archive differs from current static build'
 report={'status':'passed','archive':str(args.archive.resolve()),'bytes':args.archive.stat().st_size,'sha256':sha(args.archive),'verifiedFiles':len(seen),'files':seen,'scope':'Every archive file matches current dist; no extra filesystem metadata. Does not certify editorial completeness or source-code review.'}
 with args.report.open('x') as out:out.write(json.dumps(report,indent=2)+'\n')
 args.archive.with_suffix(args.archive.suffix+'.sha256').write_text(report['sha256']+'  '+args.archive.name+'\n')
 print(json.dumps({k:report[k] for k in ['status','bytes','sha256','verifiedFiles']}))
if __name__=='__main__':main()
