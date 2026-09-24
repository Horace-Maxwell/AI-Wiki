"""Verify exact 015c staged bytes, production-path tests and full content registration."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,os,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('stage',type=Path);ap.add_argument('--attempt',default='initial');args=ap.parse_args();stage=args.stage.resolve()
 assert args.attempt.replace('-','').isalnum()
 logs=P/('stage-evidence-015c-'+args.attempt);assert not logs.exists(),'Use a fresh attempt';logs.mkdir()
 spec=importlib.util.spec_from_file_location('publisher',R/'scripts/publish-continuous-control-015c.py');pub=importlib.util.module_from_spec(spec);spec.loader.exec_module(pub)
 new,changed=pub.prepare();expected={str(p.relative_to(R)):pub.sha(b) for p,b in (new|changed).items()}
 for name,digest in expected.items():assert sha(stage/name)==digest,('Candidate mismatch',name)
 tests=[f'test_{t.replace("-","_")}_ml_articles' for t in pub.TOPICS]+['test_continuous_control_math_ml_articles','test_continuous_control_figure_bindings_ml_articles']
 code='import sys,unittest;sys.path.insert(0,"tests");s=unittest.defaultTestLoader.loadTestsFromNames('+repr(tests)+');r=unittest.TextTestRunner(verbosity=2).run(s);assert r.testsRun==60 and not r.skipped and r.wasSuccessful()'
 mdx=[f'src/content/articles/{l}/{t}.mdx' for t in pub.TOPICS for l in ('en','zh')]
 commands=[['node','scripts/check-static-object-keys.mjs','src/data/relationships.ts','src/data/checks.ts','src/data/sources.ts'],
 [str(R/'.venv/bin/python'),'-c',code],['node','scripts/check-draft-schema.mjs',*mdx,'--report',str(logs/'schema.json')],
 ['node','scripts/check-draft-mdx.mjs',*mdx],['node','scripts/check-literal-mdx.mjs',*mdx],
 ['node','scripts/check-draft-aliases.mjs',*[f'editorial/pending-015/{t}/metadata.json' for t in pub.TOPICS]],
 ['node','--import','tsx','scripts/validate-content.ts']]
 env=dict(os.environ,AIWIKI_015C_SEED_REPORT=str(logs/'all-seeds.json'));records=[]
 for i,cmd in enumerate(commands):
  result=subprocess.run(cmd,cwd=stage,capture_output=True,text=True,env=env);log=logs/f'{i}.txt'
  with log.open('x') as f:f.write(result.stdout+result.stderr)
  records.append(dict(command=cmd,cwd=str(stage),exitCode=result.returncode,log=str(log.relative_to(R))))
  (logs/'commands.json').write_text(json.dumps(records,indent=2)+'\n')
  assert result.returncode==0,(i,result.stdout[-1000:],result.stderr[-1800:]);print(f'Stage check {i+1}/{len(commands)} passed',flush=True)
 # Compare real candidate training with the exact recorded seed evidence behind figures.
 from math import isclose
 def same(a,b):
  if isinstance(a,dict):return isinstance(b,dict) and a.keys()==b.keys() and all(same(v,b[k]) for k,v in a.items())
  if isinstance(a,list):return isinstance(b,list) and len(a)==len(b) and all(same(x,y) for x,y in zip(a,b))
  if isinstance(a,float):return isinstance(b,(float,int)) and isclose(a,b,rel_tol=1e-11,abs_tol=1e-11)
  return a==b
 assert same(json.loads((logs/'all-seeds.json').read_text()),json.loads((P/'manuscripts-015c-initial/all-seeds.json').read_text()))
 deps={p for folder in ('src','public','docs/batches') for p in (R/folder).rglob('*') if p.is_file()}
 deps.update(p for p in (stage/'scripts').iterdir() if p.is_file())
 # Map copied script paths to their authoritative originals.
 deps={R/p.relative_to(stage) if p.is_relative_to(stage) else p for p in deps}
 deps.update(R/'tests'/f'{t}.py' for t in tests)
 deps.update(R/name for name in ('tests/continuous_control_article_support.py','tests/test_continuous_control_figures.py','tests/computed_figure_checks.py','package.json','package-lock.json','requirements-examples.txt','scripts/validate-continuous-control-stage.py','scripts/publish-continuous-control-015c.py','editorial/pending-015/checkpoint-015c-integrated.json'))
 checkpoint=json.loads((P/'checkpoint-015c-integrated.json').read_text());deps.update(R/name for name in checkpoint['files'])
 deps.update((P/'checkpoint-015c-drafts.json',P/'manuscripts-015c-initial/all-seeds.json'))
 deps.update(P/'program-templates-015c'/f'{t}.py' for t in pub.TOPICS)
 for name,digest in expected.items():assert sha(stage/name)==digest,('Validation changed candidate',name)
 output=P/'stage-validation-015c.json';assert not output.exists()
 record=dict(status='passed',date='2026-09-23',formalTests=60,candidateFiles=expected,testDependencies={str(p.relative_to(R)):sha(p) for p in sorted(deps)},commands=records,
 scope='Exact isolated production candidate:26 math/training,24 publication and10 figure checks; full content schema/registration, MDX/KaTeX, literal AST and aliases. All candidate seed outputs match prior figure evidence. No repository production write or final page acceptance.')
 with output.open('x') as f:json.dump(record,f,indent=2);f.write('\n')
 print('60 formal checks;42 exact candidate files; current inputs bound; ready for guarded apply.')

if __name__=='__main__':main()
