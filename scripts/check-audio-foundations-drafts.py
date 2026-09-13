"""Run original tests directly against 011g MDX; keep previous reports immutable."""
from pathlib import Path
import argparse,hashlib,importlib,json,math,re,sys,types,unittest
import numpy as np
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'editorial/pending-011';D=P/'drafts-011g';A=P/'preflight-011g'
MODULES={'audio-signals':'audio','sampling-aliasing':'sampling','stft':'stft','mel-spectrograms':'mel','mfcc':'mfcc'}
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
  if name=='audio':
   self.assertAlmostEqual(r['tone']['rms'][0],.5/math.sqrt(2));self.assertAlmostEqual(r['tone']['rms_dbfs'][0],-9.030899869919436)
   self.assertAlmostEqual(r['offset']['population_variance'][0],.125);self.assertAlmostEqual(r['offset']['rms'][0],math.sqrt(.165));self.assertEqual(r['wav']['bytes'],300);self.assertEqual(r['mono_average']['rms'],[0])
  elif name=='sampling':
   self.assertAlmostEqual(r['amplitudes']['raw']['1000'],.6);self.assertAlmostEqual(r['amplitudes']['filtered']['500'],.9998770395,delta=5e-11);self.assertAlmostEqual(r['amplitudes']['filtered']['1000'],.000399992,delta=5e-11)
   self.assertEqual(r['filter_delay_samples'],31);self.assertLess(r['alias']['max_sample_difference'],2e-12)
  elif name=='stft':
   self.assertLess(r['max_reconstruction_error'],1e-14);self.assertEqual(r['unpadded_missing'],[0]);self.assertAlmostEqual(r['unpadded_first_input'],.8)
   self.assertEqual(r['zero_padding']['short_spacing_hz'],250);self.assertEqual(r['zero_padding']['dense_spacing_hz'],62.5);self.assertLess(r['zero_padding']['old_bins_error'],1e-12)
  elif name=='mel':
   self.assertAlmostEqual(r['time_energy'],20);self.assertAlmostEqual(r['spectral_energy'],20);self.assertAlmostEqual(r['collision']['spectrum_difference'],.25);self.assertLess(r['collision']['feature_difference'],1e-12)
   np.testing.assert_allclose(r['silence_db'],np.full(6,-120));self.assertEqual(float(m.convert(1000)),15)
  else:
   self.assertLess(r['full_inverse_error'],1e-14);self.assertAlmostEqual(r['truncation_error_energy'],3.9343592168,delta=5e-11);self.assertAlmostEqual(r['discarded_coefficient_energy'],r['truncation_error_energy'])
   self.assertAlmostEqual(r['expected_c0_shift'],2*math.log(4));self.assertAlmostEqual(r['max_offdiagonal_covariance'],.563082,delta=5e-7);np.testing.assert_allclose(r['lifter2'],[2,1,0,1],atol=1e-14)
 def test_exercise_arithmetic_and_edge_cases(self):
  if name=='audio':
   a=m.stats([1,-1]);b=m.stats([2,0]);self.assertEqual(a['rms'],[1]);self.assertEqual(a['rms_dbfs'],[0]);self.assertEqual(b['population_variance'],[1]);self.assertAlmostEqual(b['rms_dbfs'][0],3.01029995664)
   self.assertEqual(m.quantize([1],16)['max_error'],1/32768);self.assertEqual(64*2,128);self.assertEqual(64/8000,.008)
  elif name=='sampling':
   self.assertEqual(m.folded_frequency(3000,4000),1000);self.assertEqual(31/8000*1000,3.875)
   np.testing.assert_allclose(m.tone(6500,phase=.4),m.tone(1500,phase=-.4),atol=2e-12);np.testing.assert_allclose(m.tone(4000,count=8,phase=-np.pi/2),np.zeros(8),atol=1e-14)
  elif name=='stft':
   a=m.analyze([1,2,3,4],frame=4,hop=2,pad=False);self.assertAlmostEqual(float(m.frame_energy(a['spectrum'],4)[0]),14)
   x=np.ones(32)*.8
   for n in (32,128):self.assertFalse(m.reconstruct(m.analyze(x,nfft=n,pad=False))['covered'][0])
   self.assertEqual(32/8000,.004);self.assertEqual(8/8000,.001)
  elif name=='mel':
   self.assertEqual((300-0)/2,150);self.assertEqual(2/(300-0),1/150);self.assertEqual(float(m.convert(15,inverse=True)),1000)
   with self.assertRaises(ValueError):m.bank(nfft=4,bands=16)
   r=m.demo();p=np.array(r['collision']['second']);self.assertTrue((p>=0).all());changed=np.flatnonzero(p!=1);self.assertEqual(len(changed),3);self.assertTrue(set(changed)<=set(r['collision']['active_bins']))
  else:
   a=m.transform(np.exp([[0.],[1.]]));np.testing.assert_allclose(a['features'].ravel(),[1/math.sqrt(2),-1/math.sqrt(2)],atol=1e-14)
   b=m.inverse_log(a['features'][:1],2);np.testing.assert_allclose(b.ravel(),[.5,.5]);self.assertAlmostEqual(float(np.sum((b-np.array([[0],[1]]))**2)),.5)
   with self.assertRaises(ValueError):m.inverse_log(np.ones((4,1)),4,lifter=2)
   low=np.array([[1e-14],[1e-10]]);self.assertGreater(abs((m.transform(4*low)['features']-m.transform(low)['features'])[1,0]),.1)
suite=unittest.TestSuite();suite.addTests(unittest.defaultTestLoader.loadTestsFromModule(importlib.import_module('test_'+name)));suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(DraftChecks));suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(ArticleExamples));result=unittest.TextTestRunner(verbosity=2).run(suite)
paths=[folder/(lang+'.mdx') for lang in ['en','zh']]+[folder/'metadata.json',Path(__file__),A/(name+'.py'),A/('test_'+name+'.py'),A/(name+'.stdout.json'),ROOT/'src/data/catalogue.txt']
report={'topic':args.topic,'status':'passed' if result.wasSuccessful() else 'failed','tests':result.testsRun,'skipped':len(result.skipped),'pairedEquations':6,'executedProgram':str((folder/'en.mdx').relative_to(ROOT)),'scope':'Current draft programs, independent finite math/tests and bilateral structural/formula/code/citation checks; not formal publication, human review or page acceptance.','files':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}
with args.report.open('x') as out:json.dump(report,out,indent=2);out.write('\n')
if not result.wasSuccessful() or result.skipped:raise SystemExit(1)
