"""Run original tests directly against 011i MDX; keep previous reports immutable."""
from pathlib import Path
import argparse,hashlib,importlib,json,math,re,sys,types,unittest
import numpy as np
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'editorial/pending-011';D=P/'drafts-011i';A=P/'preflight-011i'
MODULES={'wav2vec':'wav2vec2','hubert':'hubert'}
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
  equations=[re.findall(r'^\$\$\n(.*?)\n\$\$$',docs[lang][1],re.S|re.M) for lang in ['en','zh']];self.assertEqual(*equations);self.assertEqual(len(equations[0]),8)
  refs=[]
  for lang in ['en','zh']:
   text=re.sub(r'```.*?```','',docs[lang][1],flags=re.S);ref=dict(re.findall(r'^\[([^\]]+)\]: (https://\S+)',text,re.M));self.assertEqual(set(ref),set(re.findall(r'\]\[([^\]]+)\]',text)));self.assertEqual(set(ref.values()),{s['url'] for s in meta['sources']});refs.append(ref)
  self.assertEqual(*refs)
 def test_current_program_output_matches_saved_values(self):same(self,m.demo(),json.loads((A/(name+'.stdout.json')).read_text()))

class ArticleExamples(unittest.TestCase):
 def test_displayed_computations(self):
  r=m.demo()
  if name=='wav2vec2':
   self.assertAlmostEqual(r['training_losses'][0],2.076874682252377);self.assertAlmostEqual(r['training_losses'][-1],.46435581738626663)
   self.assertAlmostEqual(r['diversity']['loss'],.04978228391529471);self.assertAlmostEqual(r['uniform_diversity']['probability_perplexity'],6);self.assertAlmostEqual(r['uniform_diversity']['code_perplexity'],2)
   self.assertEqual(sum(r['mask']),6);self.assertEqual(r['geometry'],dict(frames=49,stride_samples=320,receptive_field_samples=400));self.assertEqual(r['duplicate_example']['loss'],0)
  else:
   self.assertAlmostEqual(r['teacher']['inertia'][0],.0408);self.assertAlmostEqual(r['teacher']['inertia'][-1],.0168)
   self.assertAlmostEqual(r['training_losses'][0],1.935602527659059);self.assertAlmostEqual(r['training_losses'][-1],.7516308898154334)
   self.assertEqual(r['teacher']['labels'],r['next_teacher']['labels']);self.assertEqual(sum(r['mask']),6)
   self.assertEqual(r['entropy']['stable'],0);self.assertEqual(r['entropy']['global_relabel'],0);self.assertAlmostEqual(r['entropy']['inconsistent'],math.log(2))
 def test_exercise_arithmetic_and_edge_cases(self):
  if name=='wav2vec2':
   q=[[1,0],[0,1]]
   self.assertAlmostEqual(m.contrastive(q,q,[[1],[0]],kappa=1)['loss'],math.log1p(math.exp(-1)))
   self.assertAlmostEqual(m.contrastive(q,q,[[1,1],[0,0]],kappa=1)['loss'],math.log1p(2*math.exp(-1)))
   l=np.array([[[.2,-.1]]]);books=np.array([[[-1.],[1.]]]);a=l.copy();b=l.copy();a[0,0,0]+=1e-5;b[0,0,0]-=1e-5
   np.testing.assert_array_equal(m.quantize(a,books)['features'],m.quantize(b,books)['features']);self.assertGreater(abs(m.quantizer_vjp(l,books,[[1.]])['logits'][0,0,0]),.5)
  else:
   x=[[1.,0],[1.,0]];e=[[0.,1],[0.,-1]];mask=[True,False]
   self.assertAlmostEqual(m.prediction(x,[0,1],e,mask,weights=(1,0))['loss'],math.log(2))
   self.assertAlmostEqual(m.prediction(x,[0,1],e,mask,weights=(1,1))['loss'],2*math.log(2))
   aligned=m.align_labels([0,1,2,3,4,5,0],4,ratio=2);self.assertEqual(aligned['retained_frames'],3);np.testing.assert_array_equal(aligned['indices'],[0,2,4])
   self.assertEqual(m.prediction(x,[0,0],[[1.,0]],mask)['loss'],0)
suite=unittest.TestSuite();suite.addTests(unittest.defaultTestLoader.loadTestsFromModule(importlib.import_module('test_'+name)));suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(DraftChecks));suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(ArticleExamples));result=unittest.TextTestRunner(verbosity=2).run(suite)
paths=[folder/(lang+'.mdx') for lang in ['en','zh']]+[folder/'metadata.json',Path(__file__),A/(name+'.py'),A/('test_'+name+'.py'),A/(name+'.stdout.json'),ROOT/'src/data/catalogue.txt']
report={'topic':args.topic,'status':'passed' if result.wasSuccessful() else 'failed','tests':result.testsRun,'skipped':len(result.skipped),'pairedEquations':8,'executedProgram':str((folder/'en.mdx').relative_to(ROOT)),'scope':'Current draft programs, independent finite math/tests and bilateral structural/formula/code/citation checks; not formal publication, human review or page acceptance.','files':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}
with args.report.open('x') as out:json.dump(report,out,indent=2);out.write('\n')
if not result.wasSuccessful() or result.skipped:raise SystemExit(1)
