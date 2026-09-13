"""Run original tests directly against 011e MDX; keep previous reports immutable."""
from pathlib import Path
import argparse,hashlib,importlib,json,math,re,sys,types,unittest
import numpy as np
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'editorial/pending-011';D=P/'drafts-011e';A=P/'preflight-011e'
MODULES={'dialogue-systems':'dialogue','semantic-parsing':'semantic_parsing','multilingual-nlp':'multilingual','low-resource-languages':'low_resource'}
parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('topic',choices=MODULES);parser.add_argument('--report',type=Path,required=True);args=parser.parse_args();assert not args.report.exists(),'Preserve old evidence; choose a fresh report'
name=MODULES[args.topic];folder=D/args.topic;docs={}
for lang in ['en','zh']:
 raw=(folder/(lang+'.mdx')).read_text();front=re.match(r'^---\n(.*?)\n---\n',raw,re.S);assert front
 blocks=re.findall(r'```python\n(.*?)\n```',raw,re.S);assert len(blocks)==1
 docs[lang]=(json.loads(front[1]),raw,blocks[0]+'\n')
meta=json.loads((folder/'metadata.json').read_text())[args.topic];m=types.ModuleType(name);m.__file__=str(folder/'en.mdx');exec(compile(docs['en'][2],m.__file__,'exec'),m.__dict__);sys.modules[name]=m;sys.path.insert(0,str(A))

def same(case,actual,expected):
 if isinstance(expected,dict):
  case.assertEqual(actual.keys(),expected.keys())
  for k in expected:same(case,actual[k],expected[k])
 elif isinstance(expected,list):
  case.assertEqual(len(actual),len(expected))
  for a,b in zip(actual,expected):same(case,a,b)
 elif isinstance(expected,float):case.assertTrue(math.isclose(actual,expected,rel_tol=1e-12,abs_tol=1e-12),(actual,expected))
 else:case.assertEqual(actual,expected)

class DraftChecks(unittest.TestCase):
 def test_bilingual_and_original_program_exact_match(self):
  self.assertEqual(docs['en'][2],docs['zh'][2]);self.assertEqual(docs['en'][2],(A/(name+'.py')).read_text())
 def test_identity_references_anchors_and_answer_count(self):
  catalogue={line.split('|')[0] for line in (ROOT/'src/data/catalogue.txt').read_text().splitlines() if '|' in line};self.assertTrue(set(meta['prerequisites']+meta['related'])<=catalogue)
  for lang,(front,raw,_) in docs.items():
   self.assertEqual(front['topic'],args.topic);self.assertEqual(front['locale'],lang);self.assertEqual(front['review'],'written');self.assertEqual(front['sources'],[s['id'] for s in meta['sources']]);self.assertGreaterEqual(len(front['sources']),2)
   self.assertEqual(re.findall(r'<h2 id="([^"]+)">',raw),['intuition','theory','implementation','limitations','exercises','research']);self.assertEqual(raw.count('**Answer:**' if lang=='en' else '<strong>答案：</strong>'),4)
   for target in re.findall(r'\]\(/'+lang+r'/wiki/([^/]+)/\)',raw):self.assertTrue((ROOT/f'src/content/articles/{lang}/{target}.mdx').exists(),target)
 def test_equations_and_citations_correspond(self):
  equations=[re.findall(r'^\$\$\n(.*?)\n\$\$$',docs[lang][1],re.S|re.M) for lang in ['en','zh']];self.assertEqual(*equations);self.assertEqual(len(equations[0]),6)
  refs=[]
  for lang in ['en','zh']:
   text=re.sub(r'```.*?```','',docs[lang][1],flags=re.S);ref=dict(re.findall(r'^\[([^\]]+)\]: (https://\S+)',text,re.M));self.assertEqual(set(ref),set(re.findall(r'\]\[([^\]]+)\]',text)));self.assertEqual(set(ref.values()),{s['url'] for s in meta['sources']});refs.append(ref)
  self.assertEqual(*refs)
 def test_current_program_output_matches_saved_values(self):same(self,m.demo(),json.loads((A/(name+'.stdout.json')).read_text()))

class ArticleExamples(unittest.TestCase):
 def test_displayed_computations(self):
  r=m.demo()
  if name=='dialogue':
   self.assertEqual(r['no_query']['action'],'handoff');self.assertAlmostEqual(r['no_query']['value'],-.2)
   self.assertEqual(r['one_query']['action'],'ask');self.assertAlmostEqual(r['one_query']['value'],.5)
   self.assertAlmostEqual(r['after_north']['value'],.644);self.assertAlmostEqual(r['after_north']['action_values']['offer:0'],.6)
   np.testing.assert_allclose([x['posterior'] for x in r['trace']],[[.9,.1],[.5,.5],[.9,.1]])
  elif name=='semantic_parsing':
   self.assertAlmostEqual(r['initial_training_loss'],0);np.testing.assert_allclose(r['initial_training_gradient'],0,atol=1e-14)
   self.assertEqual(r['initial_on_b']['best_program'],('literal',2));self.assertEqual(r['trained_on_b']['program_answer'],1)
   self.assertEqual(len(r['training_loss']),101);self.assertLess(r['training_loss'][-1],r['training_loss'][0])
   np.testing.assert_allclose(r['marginal_vs_program']['probabilities'],[3/7,2/7,2/7])
  elif name=='multilingual':
   self.assertEqual(r['seed_pairs'],[(0,0),(2,2),(4,4)]);self.assertEqual(r['heldout_pairs'],[(1,1),(3,3),(5,5)])
   self.assertEqual(r['raw_heldout_accuracy'],0);self.assertEqual(r['aligned']['accuracy'],1)
   self.assertFalse(r['nonidentifiable']['unique']);self.assertGreater(r['distorted_seed_squared_error'],0)
   self.assertAlmostEqual(r['aggregation']['micro'],91/110);self.assertEqual(r['aggregation']['macro'],.5)
  else:
   self.assertEqual(len(r['pool']),12);self.assertEqual(len(r['test']),10)
   for method in ['scratch','transfer']:self.assertEqual(sum(x['subsets'] for x in r[method]),1070)
   for metric,expected in [('micro',.65),('macro',.625)]:self.assertAlmostEqual(r['scratch'][1]['mean'][metric],expected)
   self.assertAlmostEqual(r['transfer'][1]['mean']['micro'],.8);self.assertAlmostEqual(r['transfer'][1]['mean']['macro'],.5)
   self.assertAlmostEqual(r['transfer'][2]['mean']['micro'],.8+.2/66);self.assertAlmostEqual(r['transfer'][2]['mean']['macro'],.5+.5/66)
 def test_exercise_arithmetic_and_edge_cases(self):
  if name=='dialogue':
   result=m.update(m.model(transition=[[.8,.2],[.3,.7]]),[1.,0.],0)
   self.assertAlmostEqual(result['evidence'],.74);np.testing.assert_allclose(result['posterior'],[36/37,1/37])
   self.assertAlmostEqual(-.1+.82*(39/41)+.18*(-.2),.644)
   self.assertEqual(m.demo()['metrics']['joint_goal_accuracy'],0);self.assertEqual(m.demo()['metrics']['slot_accuracy'],.5)
  elif name=='semantic_parsing':
   r=m.demo();self.assertFalse(m.equal(True,1));self.assertEqual(r['marginal_vs_program']['program_answer'],1);self.assertEqual(r['marginal_vs_program']['marginal_answer'],2)
   self.assertGreater(2/7+2/7,3/7)
   for form in r['forms']:self.assertEqual(m.execute(form,r['world_a']),2)
   self.assertEqual([m.execute(form,r['world_b']) for form in r['forms']],[1,2,2])
  elif name=='multilingual':
   x=np.array([[1.,0.]]);a=np.eye(2);b=np.diag([1.,-1.]);np.testing.assert_array_equal(x@a,x@b)
   self.assertFalse(np.array_equal(np.array([[0.,1.]])@a,np.array([[0.,1.]])@b))
   p=m.language_sampling([10000,100],.3);self.assertAlmostEqual(p[0]/p[1],100**.3);self.assertAlmostEqual((p[1]/100)/(p[0]/10000),100**.7)
  else:
   r=m.demo();np.testing.assert_allclose([x['mean'] for x in r['rare_bright_posteriors']],[.9,.6,.45])
   np.testing.assert_allclose([x['variance'] for x in r['rare_bright_posteriors']],[.03,.06,.0495])
   self.assertGreater(r['transfer'][1]['mean']['micro'],r['scratch'][1]['mean']['micro']);self.assertLess(r['transfer'][1]['mean']['macro'],r['scratch'][1]['mean']['macro'])
   pool,test=m.invented_data();strong=m.evaluate(m.fit(pool,r['prior'],4),test);self.assertEqual(strong['per_group']['rare']['accuracy'],0)
suite=unittest.TestSuite();suite.addTests(unittest.defaultTestLoader.loadTestsFromModule(importlib.import_module('test_'+name)));suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(DraftChecks));suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(ArticleExamples));result=unittest.TextTestRunner(verbosity=2).run(suite)
paths=[folder/(lang+'.mdx') for lang in ['en','zh']]+[folder/'metadata.json',Path(__file__),A/(name+'.py'),A/('test_'+name+'.py'),A/(name+'.stdout.json'),ROOT/'src/data/catalogue.txt']
report={'topic':args.topic,'status':'passed' if result.wasSuccessful() else 'failed','tests':result.testsRun,'skipped':len(result.skipped),'pairedEquations':6,'executedProgram':str((folder/'en.mdx').relative_to(ROOT)),'scope':'Current draft programs, independent finite math/tests and bilateral structural/formula/code/citation checks; not formal publication, human review or page acceptance.','files':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}
with args.report.open('x') as out:json.dump(report,out,indent=2);out.write('\n')
if not result.wasSuccessful() or result.skipped:raise SystemExit(1)
