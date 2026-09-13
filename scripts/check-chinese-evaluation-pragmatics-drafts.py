"""Run original tests directly against 011f MDX; keep previous reports immutable."""
from pathlib import Path
import argparse,hashlib,importlib,json,math,re,sys,types,unittest
import numpy as np
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'editorial/pending-011';D=P/'drafts-011f';A=P/'preflight-011f'
MODULES={'chinese-nlp':'chinese','language-evaluation':'language_evaluation','computational-pragmatics':'pragmatics'}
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
  if name=='chinese':
   self.assertAlmostEqual(r['scores']['word']['f1'],2/5);self.assertAlmostEqual(r['scores']['boundary']['f1'],2/3)
   self.assertAlmostEqual(r['coarse']['expected_selected'],1.05);self.assertAlmostEqual(r['coarse']['expected_expanded'],3.0696);self.assertAlmostEqual(r['fine']['expected_expanded'],2.267625)
   self.assertEqual(r['single_seed']['coarse'],[3,4,5,6]);self.assertEqual(r['single_seed']['fine'],[3,4]);self.assertEqual(r['code_points']['python_length'],3);self.assertEqual(r['code_points']['utf16_units'],4)
  elif name=='language_evaluation':
   self.assertAlmostEqual(r['negation']['score']['score'],.775790,delta=5e-7)
   self.assertAlmostEqual(r['paired']['mean'],1/15);self.assertEqual(r['paired']['resamples'],4);np.testing.assert_allclose(r['paired']['interval95'],[-1,.6])
   self.assertEqual(r['settings'][0]['score'],0);self.assertEqual(r['settings'][1]['score'],1);self.assertAlmostEqual(r['settings'][2]['score'],5/11)
  else:
   np.testing.assert_allclose(r['base']['literal'][0],[.5,.5,0]);np.testing.assert_allclose(r['base']['listener'][0],[.4,.6,0]);self.assertAlmostEqual(r['costly_square']['listener'][0][1],.388505,delta=5e-7)
   self.assertAlmostEqual(r['biased']['listener'][0][0],.953930,delta=5e-7);np.testing.assert_allclose(r['only_red']['listener'],[[.5,.5]]);self.assertAlmostEqual(r['strong']['listener'][0][1],33/35)
 def test_exercise_arithmetic_and_edge_cases(self):
  if name=='chinese':
   from itertools import product
   p=.15;mean=second=0.
   for a,b in product((0,1),repeat=2):
    w=p**(a+b)*(1-p)**(2-a-b);k=3*a+4*b;mean+=w*k;second+=w*k*k
   self.assertAlmostEqual(mean,1.05);self.assertAlmostEqual(second-mean*mean,3.1875);self.assertAlmostEqual(7*p*(1-p),.8925)
   self.assertEqual(m.masking('甲乙',['甲乙'],0)['expected_partial_words'],0);self.assertEqual(m.masking('甲乙',['甲乙'],1)['expected_partial_words'],0)
  elif name=='language_evaluation':
   r=m.demo();a=r['aggregation'];self.assertEqual(a['A']['macro'],.5);self.assertAlmostEqual(a['B']['macro'],.7);self.assertAlmostEqual(a['A']['score'],10/12);self.assertAlmostEqual(a['B']['score'],6/12)
   self.assertEqual(r['identical']['interval95'],[0,0]);self.assertEqual(r['identical']['positive_fraction'],0)
  else:
   d=m.demo();self.assertAlmostEqual((1/3)*(1/3)+(1/2)*(1/3),5/18);self.assertAlmostEqual((1/6)/(5/18),3/5)
   a=m.infer(d['meaning']);b=m.infer(d['meaning'],costs=[1,1,1,1]);np.testing.assert_allclose(a['speaker'],b['speaker'])
   self.assertAlmostEqual(m.infer(d['meaning'],costs=[0,math.log(2),0,0])['listener'][0][1],.5)
suite=unittest.TestSuite();suite.addTests(unittest.defaultTestLoader.loadTestsFromModule(importlib.import_module('test_'+name)));suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(DraftChecks));suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(ArticleExamples));result=unittest.TextTestRunner(verbosity=2).run(suite)
paths=[folder/(lang+'.mdx') for lang in ['en','zh']]+[folder/'metadata.json',Path(__file__),A/(name+'.py'),A/('test_'+name+'.py'),A/(name+'.stdout.json'),ROOT/'src/data/catalogue.txt']
report={'topic':args.topic,'status':'passed' if result.wasSuccessful() else 'failed','tests':result.testsRun,'skipped':len(result.skipped),'pairedEquations':6,'executedProgram':str((folder/'en.mdx').relative_to(ROOT)),'scope':'Current draft programs, independent finite math/tests and bilateral structural/formula/code/citation checks; not formal publication, human review or page acceptance.','files':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}
with args.report.open('x') as out:json.dump(report,out,indent=2);out.write('\n')
if not result.wasSuccessful() or result.skipped:raise SystemExit(1)
