"""Run original tests directly against 011c MDX; keep previous reports immutable."""
from pathlib import Path
import argparse,hashlib,importlib,json,math,re,sys,types,unittest
import numpy as np
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'editorial/pending-011';D=P/'drafts-011c';A=P/'preflight-011c'
MODULES={'machine-translation':'machine_translation','seq2seq':'seq2seq','teacher-forcing':'teacher_forcing','exposure-bias':'exposure_bias'}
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
  if name=='machine_translation':
   self.assertAlmostEqual(r['hand_probability'],.21);np.testing.assert_allclose(r['output_order_log_probabilities'],[-1.386294,-1.386294],rtol=0,atol=5e-7)
  elif name=='seq2seq':
   self.assertEqual(r['training_pairs'],15);self.assertEqual(r['training_exact_matches'],15)
   self.assertAlmostEqual(r['initial_token_nll'],1.111693,delta=5e-7);self.assertAlmostEqual(r['final_token_nll'],.002948,delta=5e-7)
  elif name=='teacher_forcing':
   self.assertAlmostEqual(r['initial_token_nll'],1.090521,delta=5e-7);self.assertAlmostEqual(r['final_token_nll'],.205453,delta=5e-7)
   self.assertAlmostEqual(r['full_vs_detached_embedding_gradient_l2'],.018125,delta=5e-7)
   self.assertEqual(r['greedy']['tokens'],[1,0,1,2]);self.assertTrue(r['greedy']['terminated']);self.assertAlmostEqual(r['greedy']['log_probability'],-.820675,delta=5e-7)
  else:
   self.assertAlmostEqual(r['no_recovery'][-1],.878423,delta=5e-7);self.assertAlmostEqual(r['recovery_point_four'][-1],.1999998,delta=5e-8)
   np.testing.assert_allclose([x['gold_second_token_nll'] for x in r['schedules']],[0,.133531,.287682,.470004,.693147],rtol=0,atol=5e-7)
 def test_exercise_arithmetic_and_edge_cases(self):
  if name=='machine_translation':
   t=np.array([[.5,.5],[.8,.2],[.1,.9]]);q,_=m.posterior([1,1],[0,1],t)
   self.assertAlmostEqual(q[0,1:].sum(),16/21)
   learned,_=m.fit([([1,1],[0,1])],t,1);np.testing.assert_allclose(learned[:2],[[3/10,7/10],[12/19,7/19]])
  elif name=='seq2seq':
   import copy
   p=m.initialize(hidden=2);pairs=[([0,1],[1]),([],[0]),([1],[])]
   loss,g=m.loss_grad(p,pairs);self.assertAlmostEqual(loss,-sum(m.sequence_log_probability(p,x,y) for x,y in pairs)/5)
   for key,value in p.items():
    for index in np.ndindex(value.shape):
     hi=copy.deepcopy(p);lo=copy.deepcopy(p);hi[key][index]+=1e-6;lo[key][index]-=1e-6
     self.assertAlmostEqual(g[key][index],(m.loss_grad(hi,pairs)[0]-m.loss_grad(lo,pairs)[0])/2e-6,places=8)
  elif name=='teacher_forcing':
   x,y,mask=m.pack([[1,0]]);np.testing.assert_array_equal(x,[[3,1,0]]);np.testing.assert_array_equal(y,[[1,0,2]]);self.assertEqual(mask.sum(),3)
   self.assertEqual((3*2+6)/4,3);self.assertEqual((2+6)/2,4)
  else:
   np.testing.assert_allclose(m.deviation(.1,.4,2),[0,.1,.15]);q=m.conditional_fit(m.scheduled_joint(.5));np.testing.assert_allclose(q[0],[.75,.25])
   self.assertAlmostEqual(m.cross_entropy(m.scheduled_joint(0),q),-math.log(.75));self.assertIsNone(m.prefix_comparison([1,0],[1,0],[0,0])['ratio'])
suite=unittest.TestSuite();suite.addTests(unittest.defaultTestLoader.loadTestsFromModule(importlib.import_module('test_'+name)));suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(DraftChecks));suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(ArticleExamples));result=unittest.TextTestRunner(verbosity=2).run(suite)
paths=[folder/(lang+'.mdx') for lang in ['en','zh']]+[folder/'metadata.json',Path(__file__),A/(name+'.py'),A/('test_'+name+'.py'),A/(name+'.stdout.json'),ROOT/'src/data/catalogue.txt']
report={'topic':args.topic,'status':'passed' if result.wasSuccessful() else 'failed','tests':result.testsRun,'skipped':len(result.skipped),'pairedEquations':6,'executedProgram':str((folder/'en.mdx').relative_to(ROOT)),'scope':'Current draft programs, independent finite math/tests and bilateral structural/formula/code/citation checks; not formal publication, human review or page acceptance.','files':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}
with args.report.open('x') as out:json.dump(report,out,indent=2);out.write('\n')
if not result.wasSuccessful() or result.skipped:raise SystemExit(1)
