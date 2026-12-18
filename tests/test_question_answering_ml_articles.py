"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='question-answering';FORMULAS=6;CODE_LINES=102;name='question_answering';KIND='engineering'
FOLDER=ROOT/'editorial/pending-011'/TOPIC
def full(locale):return (ROOT/f'src/content/articles/{locale}/{TOPIC}.mdx').read_text()
def read(locale):return later_animation.strip(full(locale),TOPIC)
def front(text):return json.loads(re.match(r'^---\n(.*?)\n---',text,re.S)[1])
def program(text):return re.search(r'```python\n(.*?)\n```',text,re.S)[1]+'\n'
m=types.ModuleType(TOPIC)
exec(compile(program(read('en')),TOPIC+'-production-mdx','exec'),m.__dict__)
def equivalent(case,a,b):
    if isinstance(a,dict):
        case.assertEqual(set(a),set(b))
        for key in a:equivalent(case,a[key],b[key])
    elif isinstance(a,(list,tuple)):
        case.assertEqual(len(a),len(b))
        for x,y in zip(a,b):equivalent(case,x,y)
    elif isinstance(a,float):case.assertTrue(math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12),(a,b))
    else:case.assertEqual(a,b)
import unittest
import numpy as np


class QATests(unittest.TestCase):
    def test_tfidf_and_cosine_by_hand(self):
        store=m.index([dict(id='a',text='red red'),dict(id='b',text='red blue')])
        self.assertEqual(store['vocabulary'],['blue','red']);np.testing.assert_allclose(store['idf'],[np.log(3/2)+1,1])
        hits=m.retrieve(store,'red',2);self.assertEqual(hits[0]['document']['id'],'a');self.assertAlmostEqual(hits[0]['score'],1)
        self.assertAlmostEqual(hits[1]['score'],1/np.sqrt(1+(np.log(3/2)+1)**2))

    def test_no_terms_or_only_unknown_terms(self):
        store=m.index([dict(id='a',text='the is in')])
        self.assertEqual(m.retrieve(store,'Where is Unknown?',2),[])

    def test_retrieval_is_not_sufficient_for_answer(self):
        r=m.demo();self.assertEqual(r['depth1']['support_recall'],.5);self.assertEqual(r['depth1']['accuracy'],2/3)
        first=r['depth1']['rows'][0]['prediction'];self.assertEqual(first['retrieved'][0]['id'],'river-no-answer');self.assertIsNone(first['answer'])

    def test_depth_two_recovers_supported_fact(self):
        r=m.demo()['depth2'];self.assertEqual(r['support_recall'],1);self.assertEqual(r['accuracy'],1);self.assertEqual(r['coverage'],2/3)

    def test_evidence_offsets_match_source_exactly(self):
        doc=dict(id='x',text='  A note.  River Hall is in Cedar. Another note.')
        e=m.read_fact(doc,'River Hall')[0]
        self.assertEqual(doc['text'][e['start']:e['end']],e['quote']);self.assertEqual(e['quote'],'River Hall is in Cedar.')

    def test_name_and_tense_must_match_reader_contract(self):
        for text in ['River Hall was in Birch.','Other Hall is in Cedar.','If River Hall is in Cedar.','River Hall is not in Cedar.']:
            self.assertEqual(m.read_fact(dict(id='x',text=text),'River Hall'),[])

    def test_conflicting_evidence_abstains(self):
        s=m.index([dict(id='a',text='River Hall is in Cedar.'),dict(id='b',text='River Hall is in Pine.')])
        r=m.answer(s,'Where is River Hall?',2);self.assertEqual(r['status'],'conflicting_evidence');self.assertIsNone(r['answer']);self.assertEqual(len(r['evidence']),2)

    def test_duplicate_same_answer_is_not_conflict(self):
        s=m.index([dict(id='a',text='River Hall is in Cedar.'),dict(id='b',text='River Hall is in Cedar.')])
        self.assertEqual(m.answer(s,'Where is River Hall?',2)['answer'],'Cedar')

    def test_unsupported_and_empty_metric_denominators(self):
        s=m.index([dict(id='a',text='River Hall is in Cedar.')])
        self.assertEqual(m.answer(s,'Who built River Hall?',2)['status'],'unsupported_question')
        r=m.evaluate(s,[dict(question='Where is Unknown?',answers=[],support_ids=[])],1)
        self.assertIsNone(r['support_recall']);self.assertIsNone(r['accuracy_when_answered']);self.assertEqual(r['accuracy'],1)

    def test_inputs_copied_and_ties_deterministic(self):
        docs=[dict(id='z',text='red'),dict(id='a',text='red')];s=m.index(docs);docs[0]['text']='blue'
        self.assertEqual(s['documents'][0]['text'],'red');self.assertEqual([h['document']['id'] for h in m.retrieve(s,'red',2)],['a','z'])

    def test_invalid_index_and_depth(self):
        for docs in ([],[dict(id='',text='x')],[dict(id='x',text='a'),dict(id='x',text='b')]):
            with self.assertRaises(ValueError):m.index(docs)
        s=m.index([dict(id='a',text='x')])
        for k in (0,65,True):
            with self.assertRaises(ValueError):m.retrieve(s,'x',k)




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

class PublicationChecks(unittest.TestCase):
    def test_complete_program_and_bilingual_equations(self):
        en,zh=read('en'),read('zh')
        self.assertEqual(program(en),program(zh));self.assertEqual(program(en),(FOLDER/'example.py').read_text())
        self.assertEqual(len(program(en).splitlines()),CODE_LINES)
        equations=[re.findall(r'^\$\$\n(.*?)\n\$\$$',x,re.S|re.M) for x in (en,zh)]
        self.assertEqual(*equations);self.assertEqual(len(equations[0]),FORMULAS)
    def test_identity_anchors_answers_and_real_internal_links(self):
        for locale in ('en','zh'):
            text=read(locale);data=front(text)
            self.assertEqual(data['review'],'checked');self.assertEqual(data['locale'],locale)
            self.assertEqual(data['topic'],TOPIC);self.assertEqual(data['kind'],KIND)
            self.assertEqual(re.findall(r'<h2 id="([^"]+)">',text),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(text.count('**Answer:**' if locale=='en' else '<strong>答案：</strong>'),4)
            prose=re.sub(r'```.*?```','',text,flags=re.S)
            for target in re.findall(r'\]\(/'+locale+r'/wiki/([^/]+)/\)',prose):
                self.assertTrue((ROOT/f'src/content/articles/{locale}/{target}.mdx').exists(),target)
    def test_metadata_guides_aliases_and_reference_targets(self):
        meta=json.loads((FOLDER/'metadata.json').read_text())[TOPIC]
        guide=json.loads((ROOT/'src/data/topic-guides.json').read_text())[TOPIC]
        aliases=json.loads((ROOT/'src/data/aliases.json').read_text())[TOPIC]
        self.assertEqual(aliases,meta['aliases']);self.assertEqual(guide['objectives'],meta['objectives'])
        sources=[s['id'] for s in meta['sources']];self.assertEqual(guide['sources'],sources);self.assertEqual(guide['level'],front(read('en'))['level'])
        for locale in ('en','zh'):
            text=read(locale);self.assertEqual(front(text)['sources'],sources)
            body=re.sub(r'```.*?```','',text,flags=re.S);body=re.sub(r'`[^`]*`','',body)
            refs=dict(re.findall(r'^\[([^\]]+)\]: (https://\S+)',body,re.M))
            used=set(re.findall(r'\[[^\]\n]+\]\[([^\]\n]+)\]',body))
            self.assertEqual(set(refs),used);self.assertEqual(set(refs.values()),{s['url'] for s in meta['sources']})
    def test_recorded_output_is_reproduced(self):
        equivalent(self,m.demo(),json.loads((FOLDER/'example.stdout.txt').read_text()))
    def test_frozen_files_and_final_review_bindings(self):
        hashes=json.loads((FOLDER/'sha256.json').read_text());self.assertEqual(len(hashes),6)
        for name,digest in hashes.items():self.assertEqual(hashlib.sha256((FOLDER/name).read_bytes()).hexdigest(),digest,name)
        self.assertEqual((FOLDER/Path(__file__).name).read_bytes(),later_animation.frozen_form(__file__).encode())
        review=json.loads((ROOT/'src/data/reviews.json').read_text())[TOPIC]
        self.assertEqual(review['kind'],'ai-technical-check')
        self.assertEqual({s['source'] for s in review['sourceChecks']},set(front(read('en'))['sources']))
        for locale in ('en','zh'):
            self.assertEqual((FOLDER/f'{locale}.mdx').read_text(),read(locale))
            self.assertEqual(review['files'][locale],hashlib.sha256(full(locale).encode()).hexdigest())
        self.assertEqual(len(review['dependencies']),5)
        for name,digest in review['dependencies'].items():self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),digest,name)
    def test_responsive_figures_use_the_actual_program(self):
        import xml.etree.ElementTree as ET
        folder=ROOT/'public/examples/nlp'/TOPIC;data=json.loads((folder/'data.json').read_text())
        self.assertEqual(data['programSHA256'],hashlib.sha256(program(read('en')).encode()).hexdigest())
        equivalent(self,data['result'],m.demo())
        for locale in ('en','zh'):
            text=read(locale);self.assertEqual(text.count('<figure data-nlp-task-figure='),1)
            for suffix in ('','-mobile'):
                name=f'/examples/nlp/{TOPIC}/{locale}{suffix}.svg';self.assertIn(name,text)
                svg=ET.parse(ROOT/'public'/name.lstrip('/')).getroot();self.assertEqual(svg.attrib['role'],'img')
                for tag in ('title','desc'):self.assertTrue(svg.find('{http://www.w3.org/2000/svg}'+tag).text)



if __name__=='__main__':unittest.main()
