"""Audit staged 015e whitespace without altering retained raw logs or diff syntax."""
from pathlib import Path
import collections,hashlib,json,re,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015'
def main():
 out=P/'git-whitespace-015e-publication.json';assert not out.exists()
 r=subprocess.run(['git','diff','--cached','--check'],cwd=R,capture_output=True,text=True)
 assert r.returncode in (0,2) and not r.stderr
 logs={'editorial/pending-015/publication-evidence-015e/'+x+'.txt' for x in ('build','types','vitest')};patch='editorial/pending-015/figure-insertion-015e.patch';counts=collections.Counter()
 lines=r.stdout.splitlines();assert len(lines)%2==0
 for a,b in zip(lines[::2],lines[1::2]):
  match=re.fullmatch(r'(.+):(\d+): trailing whitespace\.',a);assert match,('Unexpected diagnostic',a)
  name,n=match[1],int(match[2]);assert name in logs or name==patch,name
  original=(R/name).read_text().splitlines()[n-1];assert b=='+'+original
  if name==patch:assert original==' ','Only required unified-diff blank context prefix is allowed'
  counts[name]+=1
 expected={patch:19,**{'editorial/pending-015/publication-evidence-015e/'+k+'.txt':n for k,n in [('build',1514),('types',2),('vitest',1)]}}
 assert dict(counts)==expected
 names=subprocess.check_output(['git','diff','--cached','--name-only','-z'],cwd=R).decode().split('\0');names=[n for n in names if n]
 record=dict(status='passed-with-preserved-raw-evidence',command='git diff --cached --check',exitCode=r.returncode,allowedDiagnostics=dict(counts),scope='Only exact unmodified build/types/vitest output and required blank-context prefixes in the reversible patch. No source/prose whitespace failure. Dependent commit uses && after this successful audit.',files={n:hashlib.sha256(subprocess.check_output(['git','show',':'+n],cwd=R)).hexdigest() for n in names})
 with out.open('x') as f:json.dump(record,f,indent=2);f.write('\n')
 print('Staged audit passed; all source/prose clean; preserved raw logs and19 diff context lines.')
if __name__=='__main__':main()
