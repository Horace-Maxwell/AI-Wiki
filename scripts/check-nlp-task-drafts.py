"""Run original tests directly against 011d MDX; keep previous reports immutable."""
from pathlib import Path
import argparse,hashlib,importlib,json,math,re,sys,types,unittest
import numpy as np
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'editorial/pending-011';D=P/'drafts-011d';A=P/'preflight-011d'
MODULES={'text-summarization':'summarization','question-answering':'question_answering','reading-comprehension':'reading_comprehension','natural-language-inference':'nli'}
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
  if name=='summarization':
   self.assertEqual(r['summary']['source_order'],[0,2]);self.assertEqual(r['summary']['used_tokens'],12)
   self.assertAlmostEqual(r['rouge1']['f1'],7/12);self.assertAlmostEqual(r['negation_example']['rouge1']['f1'],12/13)
   self.assertEqual([len(m.tokens(x)) for x in r['sentences']],[6,8,6,7,9])
  elif name=='question_answering':
   for depth,recall,accuracy,coverage in [('depth1',.5,2/3,1/3),('depth2',1.,1.,2/3)]:
    out=r[depth];self.assertEqual(out['support_recall'],recall);self.assertEqual(out['accuracy'],accuracy);self.assertEqual(out['coverage'],coverage);self.assertEqual(out['accuracy_when_answered'],1)
    for row in out['rows']:
     for e in row['prediction']['evidence']:
      text=next(d['text'] for d in r['documents'] if d['id']==e['document_id'])
      self.assertTrue(0<=e['start']<e['end']<=len(text));self.assertEqual(text[e['start']:e['end']],e['quote']);self.assertEqual(e['end']-e['start'],len(e['quote']))
  elif name=='reading_comprehension':
   h=r['hand'];self.assertAlmostEqual(h['partition'],16);self.assertAlmostEqual(h['independent_illegal_mass'],11/18);self.assertAlmostEqual(h['gold_loss'],math.log(4))
   self.assertEqual(r['answer']['character_span'],[23,28]);self.assertEqual(r['answer']['answer'],'Cedar');self.assertEqual(r['null_case']['status'],'abstained')
   self.assertAlmostEqual(r['answer']['span_probability'],.842785,delta=5e-7);self.assertAlmostEqual(r['null_case']['null_probability'],.891835,delta=5e-7)
  else:
   expected={'rule_and_fact':(48,48,0),'converse':(96,48,48),'explicit_negation':(128,0,128),'role_reversal':(128,64,64),'no_existential_import':(144,80,64),'inconsistent_premise':(0,0,0)}
   for key,counts in expected.items():self.assertEqual(tuple(r['cases'][key][k] for k in ['premise_worlds','supporting_worlds','refuting_worlds']),counts)
 def test_exercise_arithmetic_and_edge_cases(self):
  if name=='summarization':
   w=np.array([[0,1,1],[1,0,0],[1,0,0]],float);r=m.rank(w)
   np.testing.assert_allclose(r['scores'],[18/37,19/74,19/74],atol=1e-9,rtol=0)
   self.assertAlmostEqual(18/37,.05+.85*(1-18/37));f=m.rouge1('Public visits would happen on Tuesday.','No public visits would happen on Tuesday.')
   self.assertEqual(f['precision'],1);self.assertEqual(f['recall'],6/7);self.assertEqual(f['f1'],12/13)
  elif name=='question_answering':
   s=m.index([dict(id='a',text='River Hall is in Cedar.'),dict(id='b',text='River Hall is in Pine.')]);r=m.answer(s,'Where is River Hall?',2)
   self.assertEqual(r['status'],'conflicting_evidence');self.assertIsNone(r['answer'])
   ex=[dict(question='Where is River Hall?',answers=['Cedar'],support_ids=['a'])]+[dict(question='Where is Unknown?',answers=['Place'],support_ids=['missing']) for _ in range(9)]
   r=m.evaluate(m.index([dict(id='a',text='River Hall is in Cedar.')]),ex,1);self.assertEqual(r['coverage'],.1);self.assertEqual(r['accuracy_when_answered'],1)
  elif name=='reading_comprehension':
   # Two tokens and L=2 provide exactly three legal zero-score spans.
   d=m.distribution([0.,0.],[0.,0.],1.,max_length=2);self.assertEqual(len(d['spans']),4)
   self.assertGreater(sum(d['probabilities'][1:]),d['probabilities'][0]);self.assertEqual(m.decode('Ada Bo',[0.,0.],[0.,0.],null_score=1,max_length=2)['status'],'abstained')
   # Four one-token spans plus NULL give mass .2 each.
   a=np.zeros(4);b=a.copy();loss=m.loss_grad(a,b,0.,[(0,0),(1,1)],max_length=1)
   self.assertAlmostEqual(loss['loss'],-math.log(.4));self.assertLess(-math.log(.4),-math.log(.2))
  else:
   p=('atom','follows','Ada','Bo');h=('atom','follows','Bo','Ada');negative=('all','x',('not',('atom','follows','$x','Ada')))
   r=m.infer([p,negative],h);self.assertEqual(r['label'],'contradiction');self.assertGreater(r['premise_worlds'],0)
   self.assertEqual({'entailment':'entailment','neutral':'non-entailment','contradiction':'non-entailment'}['neutral'],'non-entailment')
suite=unittest.TestSuite();suite.addTests(unittest.defaultTestLoader.loadTestsFromModule(importlib.import_module('test_'+name)));suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(DraftChecks));suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(ArticleExamples));result=unittest.TextTestRunner(verbosity=2).run(suite)
paths=[folder/(lang+'.mdx') for lang in ['en','zh']]+[folder/'metadata.json',Path(__file__),A/(name+'.py'),A/('test_'+name+'.py'),A/(name+'.stdout.json'),ROOT/'src/data/catalogue.txt']
report={'topic':args.topic,'status':'passed' if result.wasSuccessful() else 'failed','tests':result.testsRun,'skipped':len(result.skipped),'pairedEquations':6,'executedProgram':str((folder/'en.mdx').relative_to(ROOT)),'scope':'Current draft programs, independent finite math/tests and bilateral structural/formula/code/citation checks; not formal publication, human review or page acceptance.','files':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}
with args.report.open('x') as out:json.dump(report,out,indent=2);out.write('\n')
if not result.wasSuccessful() or result.skipped:raise SystemExit(1)
