"""Validate complete 014i bilingual manuscripts, preserving each run's inputs."""
from pathlib import Path
import argparse,hashlib,json,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--label',required=True);a=ap.parse_args()
 assert a.label.replace('-','').isalnum();label=a.label
 target=P/f'draft-commands-014i-{label}.json';assert not target.exists()
 settings=json.loads((P/'settings-014i.json').read_text());paths=[str(P/'drafts-014i'/t/(l+'.mdx')) for t in settings for l in ['en','zh']]
 commands=[
 ('tests',[str(R/'.venv/bin/python'),'scripts/check-draft-group.py','--settings',str(P/'settings-014i.json'),'--drafts',str(P/'drafts-014i'),'--programs',str(P/'preflight-014i'),'--tests',str(P/'preflight-014i/test_bandits.py'),'--report',str(P/f'draft-validation-014i-{label}.json')]),
 ('schema',['node','scripts/check-draft-schema.mjs','--report',str(P/f'draft-schema-014i-{label}.json'),*paths]),
 ('prose',['node','scripts/check-draft-prose.mjs','--report',str(P/f'draft-prose-014i-{label}.json'),*paths]),
 ('mdx',['node','scripts/check-draft-mdx.mjs',*paths]),
 ('literal',['node','scripts/check-literal-mdx.mjs',*paths]),
 ('aliases',['node','scripts/check-draft-aliases.mjs',*[str(P/'drafts-014i'/t/'metadata.json') for t in settings]])]
 files=[Path(p) for p in paths]+[P/'settings-014i.json',Path(__file__)];records=[]
 for name,cmd in commands:
  log=P/f'draft-{name}-014i-{label}.txt';assert not log.exists()
  r=subprocess.run(cmd,cwd=R,capture_output=True,text=True)
  with log.open('x') as f:f.write(r.stdout+r.stderr)
  records.append(dict(check=name,command=cmd,exitCode=r.returncode,log=str(log.relative_to(R))))
  print(name,r.returncode,flush=True)
 with target.open('x') as f:json.dump(dict(status='passed' if all(x['exitCode']==0 for x in records) else 'failed',commands=records,files={str(p.relative_to(R)):sha(p) for p in files}),f,indent=2);f.write('\n')
 assert all(x['exitCode']==0 for x in records),target
if __name__=='__main__':main()
