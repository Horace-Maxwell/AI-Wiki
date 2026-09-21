"""Preserve a reproduced Decimal conversion failure, then fix only bounded input handling."""
from pathlib import Path
import hashlib,importlib.util,json,shutil,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013';D=P/'preflight-013g'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 out=P/'preflight-revisions-013g/decimal-conversion';assert not out.exists();out.mkdir()
 paths=[D/'structured.py',D/'test_prototypes.py',P/'drafts-013g/structured-output/en.mdx',P/'drafts-013g/structured-output/zh.mdx']
 records={}
 for path in paths:
  dest=out/('structured-'+path.name if path.suffix=='.mdx' else path.name);shutil.copyfile(path,dest);records[str(path.relative_to(R))]=dict(before=sha(path),preserved=str(dest.relative_to(R)))
 spec=importlib.util.spec_from_file_location('before',D/'structured.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 bad='{"a":1e9999999999999999999999999}'
 try:m.inspect(bad);raise AssertionError('Failure no longer reproduces')
 except ArithmeticError as e:
  failure=dict(input=bad,exception=type(e).__name__,message=str(e));assert failure['exception']=='InvalidOperation'
 (out/'reproduced-failure.json').write_text(json.dumps(failure,indent=2)+'\n')
 path=D/'structured.py';old=path.read_text();new=old.replace('from decimal import Decimal','from decimal import Decimal,InvalidOperation').replace('        result=Decimal(value)',"        try:result=Decimal(value)\n        except InvalidOperation as exc:raise ValueError('unrepresentable decimal') from exc")
 assert old!=new;path.write_text(new)
 for lang in ['en','zh']:
  path=P/f'drafts-013g/structured-output/{lang}.mdx';s=path.read_text();assert s.count(old.rstrip())==1;path.write_text(s.replace(old.rstrip(),new.rstrip(),1))
 path=D/'test_prototypes.py';s=path.read_text();a="'{\"x\":1e9999}',";b="'{\"x\":1e9999}', '{\"a\":1e9999999999999999999999999}',";assert a in s;s=s.replace(a,b)
 a="        self.assertIsInstance(st.parse('['*16+'0'+']'*16),list)";assert a in s;s=s.replace(a,"        self.assertFalse(st.inspect("+repr(bad)+")[\"parse\"])\n"+a);path.write_text(s)
 r=subprocess.run([str(R/'.venv/bin/python'),str(D/'structured.py')],capture_output=True,text=True);assert r.returncode==0 and r.stdout==(D/'structured.stdout.json').read_text()
 for name,rec in records.items():rec['after']=sha(R/name)
 with (out/'manifest.json').open('x') as f:json.dump(dict(reason='Huge syntactically valid exponent raised Decimal InvalidOperation before the declared bounds; translate it to the normal rejected-input path. Exact program replacement only in the two assembled drafts. Bodies, equations, sources and normal stdout unchanged.',files=records),f,indent=2);f.write('\n')
 print('Actual huge-exponent failure retained; parser and two draft code blocks fixed; stdout unchanged.')
if __name__=='__main__':main()
