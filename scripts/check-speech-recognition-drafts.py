"""Run original tests directly against 011h MDX; keep previous reports immutable."""
from pathlib import Path
import argparse,hashlib,importlib,json,math,re,sys,types,unittest
import numpy as np
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'editorial/pending-011';D=P/'drafts-011h';A=P/'preflight-011h'
MODULES={'speech-recognition':'asr','hmm-speech':'speech_hmm','ctc':'ctc','rnnt':'rnnt','whisper':'whisper_contracts'}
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
  if name=='asr':
   for system,micro,macro in [('A',1/11,.5),('B',2/11,.1)]:
    self.assertAlmostEqual(r[system]['micro_error_rate'],micro);self.assertAlmostEqual(r[system]['macro_error_rate'],macro)
   self.assertEqual(r['above_one']['micro_error_rate'],2);self.assertEqual(r['empty']['micro_error_rate'],2);self.assertEqual(r['empty']['macro_error_rate'],0)
   self.assertEqual(r['units']['word']['errors'],2);self.assertEqual(r['units']['character']['errors'],0);self.assertAlmostEqual(r['semantic_counterexample']['micro_error_rate'],1/3)
   self.assertEqual(r['cost_policy']['unit']['counts']['S'],2);self.assertEqual(r['cost_policy']['sclite_weights']['counts'],dict(C=1,S=0,D=1,I=1))
  elif name=='speech_hmm':
   self.assertAlmostEqual(r['inference']['log_likelihood'],-5.6090145623,delta=5e-11);self.assertAlmostEqual(r['inference']['viterbi_log_joint'],-6.3891122128,delta=5e-11)
   self.assertEqual(r['inference']['path'],[0,0,1,1,2,2]);self.assertEqual(len(r['enumeration']['paths']),10)
   self.assertAlmostEqual(r['training_log_likelihood'][-1],.3320660592,delta=5e-11);self.assertAlmostEqual(r['density_peak'],1/math.sqrt(2*math.pi*.01));self.assertAlmostEqual(r['duration']['mean'],2.5)
  elif name=='ctc':
   self.assertEqual(r['enumeration']['best_path_labels'],[]);self.assertAlmostEqual(r['enumeration']['best_path_probability'],.16)
   self.assertAlmostEqual(math.exp(r['inference']['log_probability']),.4025);self.assertAlmostEqual(r['training_losses'][0],.9100601821,delta=5e-11);self.assertAlmostEqual(r['training_losses'][-1],.5118689252,delta=5e-11)
   self.assertFalse(r['repeated']['too_short']['possible']);self.assertAlmostEqual(math.exp(r['repeated']['minimal']['log_probability']),1/8)
  elif name=='rnnt':
   self.assertEqual(r['enumeration']['count'],3);self.assertAlmostEqual(r['inference']['probability'],.0457723522,delta=5e-11)
   self.assertAlmostEqual(r['training_losses'][0],3.0840750335,delta=5e-11);self.assertAlmostEqual(r['training_losses'][-1],1.4990869166,delta=5e-11)
   self.assertAlmostEqual(r['uniform']['inference']['probability'],1/27);self.assertAlmostEqual(r['longer_than_input']['inference']['probability'],1/16)
  else:
   np.testing.assert_allclose(r['normalized_first_band'],[-.5,0,1,1.5]);np.testing.assert_allclose(r['silence_first_band'],[-1.5,-1.5])
   self.assertEqual(r['geometry']['mel_frames'],3000);self.assertEqual(r['geometry']['encoder_frames'],1500);self.assertEqual(r['geometry']['timestamp_seconds'],.02)
   self.assertFalse(r['threshold']['retry']);self.assertTrue(r['threshold']['skip']);self.assertFalse(r['threshold']['reset_prompt']);self.assertTrue(r['exhausted']['exhausted'])
 def test_exercise_arithmetic_and_edge_cases(self):
  if name=='asr':
   self.assertEqual(m.evaluate([''],['two words'])['empty_reference_insertions'],2);self.assertIsNone(m.evaluate([''],['two words'])['micro_error_rate'])
   self.assertEqual(m.evaluate(['go'],['go now please'])['micro_error_rate'],2);self.assertEqual(m.tokens("Don't!",normalize=True),["don't"])
   r=m.demo();self.assertLess(r['A']['micro_error_rate'],r['B']['micro_error_rate']);self.assertGreater(r['A']['macro_error_rate'],r['B']['macro_error_rate'])
  elif name=='speech_hmm':
   r=m.infer([0,0],m.model([0],[1],[.6]));self.assertAlmostEqual(math.exp(r['log_likelihood']),.6*.4/(2*math.pi))
   with self.assertRaises(ValueError):m.infer([0,1],m.model([0,1,2],[1]*3,[.6]*3))
   d=m.demo();original=m.infer(d['observations'],m.model(d['means'],d['variances'],d['stay']));scaled=m.infer(2*np.array(d['observations']),m.model(2*np.array(d['means']),4*np.array(d['variances']),d['stay']))
   np.testing.assert_allclose(original['posterior'],scaled['posterior'],atol=1e-14);self.assertAlmostEqual(scaled['log_likelihood']-original['log_likelihood'],-6*math.log(2))
  elif name=='ctc':
   self.assertEqual(m.collapse([1,1]),(1,));self.assertEqual(m.collapse([1,0,1]),(1,1));self.assertAlmostEqual(math.exp(m.infer(np.log([[.4,.6],[.4,.6]]),[1])['log_probability']),.84)
   bad=m.infer(np.zeros((2,2)),[1,1]);self.assertFalse(bad['possible']);self.assertIsNone(bad['loss']);self.assertEqual(bad['minimum_frames'],3)
   self.assertEqual(m.infer(np.zeros((0,2)),[])['loss'],0)
  elif name=='rnnt':
   a=m.enumerate_alignments(np.zeros((2,3,3)),[1,1]);self.assertEqual(a['count'],math.comb(3,2));self.assertAlmostEqual(a['probability'],3*(1/3)**4)
   b=m.enumerate_alignments(np.zeros((1,4,2)),[1,1,1]);self.assertEqual([x[2] for x in b['alignments'][0]['steps']],[1,1,1,0]);self.assertAlmostEqual(b['probability'],1/16)
   c=m.infer(np.zeros((2,1,2)),[]);self.assertAlmostEqual(c['probability'],.25);self.assertAlmostEqual(np.sum(c['state_visits']),2)
  else:
   np.testing.assert_allclose(m.normalize_mel(np.zeros((80,1)))['features'],np.full((80,1),-1.5))
   self.assertEqual(m.prefix('zh','translate'),['<|startoftranscript|>','<|zh|>','<|translate|>','<|notimestamps|>'])
   r=m.decision(-1,.9,1);self.assertFalse(r['retry']);self.assertTrue(r['skip'])
   self.assertFalse(m.decision(-2,.9,3,temperature=.8)['reset_prompt']);self.assertAlmostEqual(320/16000,.02)
suite=unittest.TestSuite();suite.addTests(unittest.defaultTestLoader.loadTestsFromModule(importlib.import_module('test_'+name)));suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(DraftChecks));suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(ArticleExamples));result=unittest.TextTestRunner(verbosity=2).run(suite)
paths=[folder/(lang+'.mdx') for lang in ['en','zh']]+[folder/'metadata.json',Path(__file__),A/(name+'.py'),A/('test_'+name+'.py'),A/(name+'.stdout.json'),ROOT/'src/data/catalogue.txt']
report={'topic':args.topic,'status':'passed' if result.wasSuccessful() else 'failed','tests':result.testsRun,'skipped':len(result.skipped),'pairedEquations':6,'executedProgram':str((folder/'en.mdx').relative_to(ROOT)),'scope':'Current draft programs, independent finite math/tests and bilateral structural/formula/code/citation checks; not formal publication, human review or page acceptance.','files':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}
with args.report.open('x') as out:json.dump(report,out,indent=2);out.write('\n')
if not result.wasSuccessful() or result.skipped:raise SystemExit(1)
