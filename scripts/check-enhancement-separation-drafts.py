"""Run original tests directly against 011k MDX; keep previous reports immutable."""
from pathlib import Path
import argparse,hashlib,importlib,json,math,re,sys,types,unittest
import numpy as np
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'editorial/pending-011';D=P/'drafts-011k';A=P/'preflight-011k'
MODULES={'speech-enhancement':'enhancement','source-separation':'separation'}
FORMULAS={'enhancement':8,'separation':9}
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
  equations=[re.findall(r'^\$\$\n(.*?)\n\$\$$',docs[lang][1],re.S|re.M) for lang in ['en','zh']];self.assertEqual(*equations);self.assertEqual(len(equations[0]),FORMULAS[name])
  refs=[]
  for lang in ['en','zh']:
   text=re.sub(r'```.*?```','',docs[lang][1],flags=re.S);ref=dict(re.findall(r'^\[([^\]]+)\]: (https://\S+)',text,re.M));self.assertEqual(set(ref),set(re.findall(r'\]\[([^\]]+)\]',text)));self.assertEqual(set(ref.values()),{s['url'] for s in meta['sources']});refs.append(ref)
  self.assertEqual(*refs)
 def test_current_program_output_matches_saved_values(self):same(self,m.demo(),json.loads((A/(name+'.stdout.json')).read_text()))

class ArticleExamples(unittest.TestCase):
 def test_displayed_computations(self):
  r=m.demo()
  if name=='enhancement':
   self.assertEqual(r['calibration_frames'],7);self.assertAlmostEqual(r['before']['mse'],.08);self.assertAlmostEqual(r['before']['snr_db'],3.5218251811,delta=5e-11)
   values={'magnitude':.0002449868510111392,'power':.0007291918602135405,'wiener':.0003821854148469517}
   for key,value in values.items():self.assertAlmostEqual(r['methods'][key]['score']['mse'],value,delta=1e-15)
   self.assertAlmostEqual(r['stale_calibration']['mse'],.07997579201210184,delta=1e-14)
  else:
   self.assertAlmostEqual(r['training']['first'],.065);self.assertAlmostEqual(r['training']['last'],.0014196147351307033,delta=1e-14)
   np.testing.assert_allclose([v['db'] for v in r['scores']],[22.925613499017725,20.28785141464999],atol=1e-10)
   self.assertEqual(r['temporal_swap']['whole_clip_mse'],1);self.assertEqual(r['temporal_swap']['independent_block_mse'],[0,0]);self.assertLess(r['mixture_residual'],1e-15)
 def test_exercise_answers_and_independent_checks(self):
  if name=='enhancement':
   r=m.demo();self.assertAlmostEqual(r['three_gains']['power'],math.sqrt(5)/3);self.assertAlmostEqual(r['three_gains']['wiener'],5/9)
   self.assertAlmostEqual(m.wiener_risk(.2,1,4),.8);b=m.band_target([1],[-.5],[[1]])
   self.assertEqual(b['raw'][0],2);self.assertEqual(float(b['clipped'][0]*(-.5)),-.5)
   x=np.sin(np.arange(37));a=m.analyze(x);np.testing.assert_allclose(m.synthesize(a,a['z']),x,atol=1e-15)
  else:
   a=np.array([1.,-1,1,-1]);b=np.array([1.,1,-1,-1]);self.assertAlmostEqual(m.sisdr(a,a+b)['db'],0);self.assertAlmostEqual(m.sisdr(a,(a+b)/2)['db'],0)
   self.assertEqual(m.sisdr(a,2*a)['status'],'exact-up-to-scale');self.assertIsNone(m.sisdr(a,2*a)['db'])
   z=m.oracle_masks([[1],[-1.5]]);np.testing.assert_allclose(z['phase'][:,0],[-2,3]);np.testing.assert_allclose(z['wiener'][:,0],[4/13,9/13])
   delta=np.array([.3,-.7,.2,-.1]);np.testing.assert_allclose((a+delta)+(b-delta),a+b)
suite=unittest.TestSuite();suite.addTests(unittest.defaultTestLoader.loadTestsFromModule(importlib.import_module('test_'+name)));suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(DraftChecks));suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(ArticleExamples));result=unittest.TextTestRunner(verbosity=2).run(suite)
paths=[folder/(lang+'.mdx') for lang in ['en','zh']]+[folder/'metadata.json',Path(__file__),A/(name+'.py'),A/('test_'+name+'.py'),A/(name+'.stdout.json'),ROOT/'src/data/catalogue.txt']
report={'topic':args.topic,'status':'passed' if result.wasSuccessful() else 'failed','tests':result.testsRun,'skipped':len(result.skipped),'pairedEquations':FORMULAS[name],'executedProgram':str((folder/'en.mdx').relative_to(ROOT)),'scope':'Current draft programs, independent finite math/tests and bilateral structural/formula/code/citation checks; not formal publication, human review or page acceptance.','files':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}
with args.report.open('x') as out:json.dump(report,out,indent=2);out.write('\n')
if not result.wasSuccessful() or result.skipped:raise SystemExit(1)
