"""Verify a fresh prepared 015b candidate; publish only the exact checked bytes."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,subprocess,sys
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('stage',type=Path);args=parser.parse_args();stage=args.stage.resolve()
 spec=importlib.util.spec_from_file_location('publisher',R/'scripts/publish-policy-optimization-015b.py');pub=importlib.util.module_from_spec(spec);spec.loader.exec_module(pub)
 new,changed=pub.prepare();expected={str(p.relative_to(R)):pub.sha(b) for p,b in (new|changed).items()}
 for name,value in expected.items():assert digest(stage/name)==value,('Stage differs',name)
 tests=[f'test_{t.replace("-","_")}_ml_articles' for t in pub.TOPICS]+['test_policy_optimization_figure_bindings_ml_articles']
 code='import sys,unittest;sys.path.insert(0,"tests");s=unittest.defaultTestLoader.loadTestsFromNames('+repr(tests)+');r=unittest.TextTestRunner(verbosity=2).run(s);assert r.testsRun==111 and not r.skipped and r.wasSuccessful()'
 mdx=[f'src/content/articles/{l}/{t}.mdx' for t in pub.TOPICS for l in ('en','zh')]
 commands=[['node','scripts/check-static-object-keys.mjs','src/data/relationships.ts','src/data/checks.ts','src/data/sources.ts'],[str(R/'.venv/bin/python'),'-c',code],['node','scripts/check-draft-schema.mjs',*mdx,'--report',str(P/'schema-stage-015b-reviewed.json')],['node','scripts/check-draft-mdx.mjs',*mdx],['node','scripts/check-literal-mdx.mjs',*mdx],['node','scripts/check-draft-aliases.mjs',*[f'editorial/pending-015/{t}/metadata.json' for t in pub.TOPICS]],['node','--import','tsx','scripts/validate-content.ts'],[str(R/'.venv/bin/python'),'scripts/check-policy-optimization-manuscript-math.py','--production','--output',str(P/'stage-math-015b-reviewed.json')]]
 records=[]
 for i,cmd in enumerate(commands):
  p=subprocess.run(cmd,cwd=stage,capture_output=True,text=True);log=P/f'stage-015b-reviewed-{i}.txt'
  with log.open('x') as out:out.write(p.stdout+p.stderr)
  records.append({'command':cmd,'cwd':str(stage),'exitCode':p.returncode,'log':str(log.relative_to(R))});assert p.returncode==0,(cmd,p.stdout[-1800:],p.stderr[-2200:]);print(f'Stage check {i+1}/{len(commands)} passed',flush=True)
 # Bind every candidate and every real local input read by these checks, including linked assets.
 deps=[p for base in ['src','public','docs/batches'] for p in (R/base).rglob('*') if p.is_file()]
 deps += [R/'package.json',R/'package-lock.json',R/'requirements-examples.txt',Path(__file__),R/'scripts/publish-policy-optimization-015b.py']
 deps += [R/'tests'/f'{t}.py' for t in tests]+[R/'tests/test_policy_optimization_figures.py',R/'tests/computed_figure_checks.py']
 deps += [R/'tests/policy_optimization_article_support.py']
 deps += [R/'scripts'/x for x in ['validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-policy-optimization-examples.py','render-knowledge-graph-examples.py','render-vector-index-examples.py','render-finetuning-examples.py','render-training-data-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs','check-static-object-keys.mjs','check-policy-optimization-manuscript-math.py']]
 inputs={str(p.relative_to(R)):digest(p) for p in deps}
 for name,value in expected.items():assert digest(stage/name)==value,('Validation mutated candidate',name)
 report={'status':'passed','date':'2026-09-23','formalTests':111,'candidateFiles':expected,'testDependencies':inputs,'commands':records,'scope':'Full current source/data validation, real article schema, MDX/KaTeX, literal-prose AST and aliases;111 tests execute candidate MDX. No production writes or browser acceptance.'}
 with (P/'stage-validation-015b.json').open('x') as out:out.write(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
