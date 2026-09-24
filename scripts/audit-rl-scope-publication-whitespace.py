"""Strict staged whitespace audit; preserve raw build logs and unified-diff syntax.
Only the explicit publication group's build/types/vitest logs and its reversible
insertion patch can have diagnostic whitespace. Other changes must be clean.
"""
from pathlib import Path
import argparse,collections,hashlib,json,re,subprocess
R=Path(__file__).resolve().parents[1]
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--pending',required=True);ap.add_argument('--group',required=True);args=ap.parse_args()
 assert re.fullmatch(r'\d{3}[a-z]',args.group)
 p=(R/args.pending).resolve();assert p.is_relative_to(R/'editorial')
 g=args.group;out=p/f'git-whitespace-{g}-publication.json';assert not out.exists()
 assert args.group=='015i','This audit only admits the retained015i pre-E2E type log'
 logs={str((p/f'publication-evidence-{g}'/(x+'.txt')).relative_to(R)) for x in ('build','types','vitest','types-before-e2e')}
 patch=str((p/f'figure-insertion-{g}.patch').relative_to(R));counts=collections.Counter()
 r=subprocess.run(['git','diff','--cached','--check'],cwd=R,capture_output=True,text=True);assert r.returncode in (0,2) and not r.stderr
 lines=r.stdout.splitlines();i=0
 while i<len(lines):
  match=re.fullmatch(r'(.+):(\d+): (trailing whitespace|new blank line at EOF)\.',lines[i]);assert match,lines[i]
  name,n,kind=match[1],int(match[2]),match[3];assert name in logs or name==patch,name
  original=subprocess.check_output(['git','show',':'+name],cwd=R).decode().splitlines();value=original[n-1]
  if kind=='trailing whitespace':assert lines[i+1]=='+'+value;i+=2
  else:assert n==len(original) and value==(' ' if name==patch else '');i+=1
  if name==patch:assert value==' ','Only the required blank-context prefix is allowed'
  counts[name]+=1
 names=[x for x in subprocess.check_output(['git','diff','--cached','--name-only','-z'],cwd=R).decode().split('\0') if x]
 assert names,'No staged increment'
 record=dict(status='passed-with-preserved-raw-evidence' if counts else 'passed',command='git diff --cached --check',exitCode=r.returncode,allowedDiagnostics=dict(counts),scope='Exact staged bytes checked. Only group-specific unmodified raw build/types/vitest output including the retained earlier type check and required single-space unified-diff context prefixes accepted. Other source/prose whitespace diagnostics are errors.',files={n:hashlib.sha256(subprocess.check_output(['git','show',':'+n],cwd=R)).hexdigest() for n in names})
 with out.open('x') as f:json.dump(record,f,indent=2);f.write('\n')
 print(json.dumps(dict(status=record['status'],allowedDiagnostics=dict(counts))))
if __name__=='__main__':main()
