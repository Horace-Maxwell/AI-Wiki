"""Run original tests directly against 011j MDX; keep previous reports immutable."""
from pathlib import Path
import argparse,hashlib,importlib,json,math,re,sys,types,unittest
import numpy as np
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'editorial/pending-011';D=P/'drafts-011j';A=P/'preflight-011j'
MODULES={'speaker-recognition':'speaker','speaker-diarization':'diarization','voice-activity-detection':'vad'}
FORMULAS={'speaker':8,'diarization':6,'vad':8}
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
  if name=='speaker':
   np.testing.assert_allclose(r['uniform']['mean'],[2,1]);np.testing.assert_allclose(r['uniform']['variance'],[1,1])
   self.assertEqual(r['curve']['eer']['rate'],.25);self.assertEqual(r['curve']['points'][r['curve']['min_dcf_index']]['threshold'],.9);self.assertAlmostEqual(r['curve']['min_dcf'],.75)
   self.assertAlmostEqual(r['gaussian']['same'],.5*math.log(4/3)+1/6);self.assertAlmostEqual(r['gaussian']['opposite'],.5*math.log(4/3)-.5)
   self.assertEqual(r['identification']['open_set'],[0,1,None])
  elif name=='diarization':
   self.assertAlmostEqual(r['strict']['reference'],6);self.assertAlmostEqual(r['strict']['miss'],1.2);self.assertAlmostEqual(r['strict']['false_alarm'],.2);self.assertEqual(r['strict']['confusion'],0)
   self.assertAlmostEqual(r['strict']['der'],1.4/6);self.assertAlmostEqual(r['collar']['der'],.6/4.4);self.assertAlmostEqual(r['without_overlap']['der'],.1);self.assertEqual(r['clustering']['labels'],[0,0,1,1,2])
  else:
   self.assertEqual(r['segmentation']['spans'],[[1,6]]);self.assertEqual(r['segmentation']['events'][0]['detected_at'],8);self.assertFalse(r['segmentation']['events'][1]['kept']);self.assertEqual(r['padded'],[[0,7]])
   self.assertEqual(r['segmentation'],r['chunked']);self.assertAlmostEqual(r['energy_metrics']['miss_rate'],.5);self.assertAlmostEqual(r['energy_metrics']['false_alarm_rate'],.4)
 def test_exercise_arithmetic_and_edge_cases(self):
  if name=='speaker':
   np.testing.assert_allclose(m.enroll([[2,0],[0,1]]),np.array([1,1])/math.sqrt(2));self.assertFalse(np.allclose(m.enroll([[2,0],[0,1]]),np.array([2,1])/math.sqrt(5)))
   r=m.operating_curve([.5,.5],[True,False]);self.assertFalse(r['eer']['attainable']);self.assertEqual(r['eer']['rate'],.5);self.assertEqual(len(r['points']),2)
   self.assertEqual(m.identify([[-1,-1]],[[1,0],[0,1]])['open_set'],[None])
  elif name=='diarization':
   r=m.score([(0,2,'A'),(0,2,'B')],[(0,2,'x')],(0,2));self.assertEqual(r['reference'],4);self.assertEqual(r['miss'],2);self.assertEqual(r['der'],.5)
   r=m.score([(1,2,'A')],[(1.1,2,'x')],(0,3),collar=.2);self.assertAlmostEqual(r['reference'],.8);self.assertAlmostEqual(r['der'],0)
   r=m.score([],[(1,2,'x')],(0,6));self.assertIsNone(r['der']);self.assertEqual(r['false_alarm'],1)
  else:
   h=m.Hysteresis(min_speech=1,min_silence=1);h.feed([.6,.4,.3]);self.assertEqual(h.finish()['spans'],[[0,2]])
   self.assertAlmostEqual(6*.02,.12);self.assertAlmostEqual(8*.02,.16);self.assertAlmostEqual((8-6)*.02,.04)
   h=m.Hysteresis(min_speech=1,min_silence=2);h.feed([.7,.1]);self.assertEqual(h.finish()['spans'],[[0,2]])
suite=unittest.TestSuite();suite.addTests(unittest.defaultTestLoader.loadTestsFromModule(importlib.import_module('test_'+name)));suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(DraftChecks));suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(ArticleExamples));result=unittest.TextTestRunner(verbosity=2).run(suite)
paths=[folder/(lang+'.mdx') for lang in ['en','zh']]+[folder/'metadata.json',Path(__file__),A/(name+'.py'),A/('test_'+name+'.py'),A/(name+'.stdout.json'),ROOT/'src/data/catalogue.txt']
report={'topic':args.topic,'status':'passed' if result.wasSuccessful() else 'failed','tests':result.testsRun,'skipped':len(result.skipped),'pairedEquations':FORMULAS[name],'executedProgram':str((folder/'en.mdx').relative_to(ROOT)),'scope':'Current draft programs, independent finite math/tests and bilateral structural/formula/code/citation checks; not formal publication, human review or page acceptance.','files':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}
with args.report.open('x') as out:json.dump(report,out,indent=2);out.write('\n')
if not result.wasSuccessful() or result.skipped:raise SystemExit(1)
