"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='reading-comprehension';FORMULAS=6;CODE_LINES=76;name='reading_comprehension';KIND='concept'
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
import math
import unittest
import numpy as np


class ReadingTests(unittest.TestCase):
    def test_hand_partition_and_probabilities(self):
        d=m.distribution(np.log([1.,4.,1.]),np.log([4.,1.,1.]),math.log(2),2)
        self.assertEqual(d['spans'],[None,(0,0),(0,1),(1,1),(1,2),(2,2)])
        np.testing.assert_allclose(d['probabilities'],np.array([2,4,1,4,4,1])/16)
        self.assertAlmostEqual(math.exp(d['log_partition']),16)

    def test_independent_argmax_can_be_illegal(self):
        r=m.demo()['hand'];self.assertEqual(r['independent_argmax'],[1,0]);self.assertAlmostEqual(r['independent_illegal_mass'],11/18)

    def test_all_loss_gradients_by_central_differences(self):
        a=np.array([.2,-.3,.7]);b=np.array([-.1,.5,.2]);null=.4;eps=1e-6
        for gold in [[(1,1)],[(0,0),(2,2)],[None]]:
            g=m.loss_grad(a,b,null,gold,2)
            for which,values in [('start',a),('end',b)]:
                for i in range(3):
                    hi=values.copy();lo=values.copy();hi[i]+=eps;lo[i]-=eps
                    plus=m.loss_grad(hi,b,null,gold,2) if which=='start' else m.loss_grad(a,hi,null,gold,2)
                    minus=m.loss_grad(lo,b,null,gold,2) if which=='start' else m.loss_grad(a,lo,null,gold,2)
                    self.assertAlmostEqual(g[which+'_gradient'][i],(plus['loss']-minus['loss'])/(2*eps),places=8)
            numeric=(m.loss_grad(a,b,null+eps,gold,2)['loss']-m.loss_grad(a,b,null-eps,gold,2)['loss'])/(2*eps)
            self.assertAlmostEqual(g['null_gradient'],numeric,places=8)

    def test_alternative_spans_use_probability_sum_not_average(self):
        g=m.loss_grad([0,0],[0,0],0,[(0,0),(1,1)],1)
        self.assertAlmostEqual(g['loss'],-math.log(2/3))
        duplicate=m.loss_grad([0,0],[0,0],0,[(0,0),(1,1),(1,1)],1)
        self.assertEqual(g['loss'],duplicate['loss'])

    def test_shift_invariance_including_null(self):
        a=np.array([.2,.5]);b=np.array([.1,.3]);x=m.distribution(a,b,.7,2);y=m.distribution(a+3,b,3.7,2)
        np.testing.assert_allclose(x['probabilities'],y['probabilities'])
        g=m.loss_grad(a,b,.7,[(0,0)],2);self.assertAlmostEqual(g['start_gradient'].sum()+g['null_gradient'],0)

    def test_character_offsets_and_unicode(self):
        passage='  Ada moved to Café.';tok=m.tokenize(passage);a=np.zeros(len(tok));b=a.copy();a[3]=b[3]=3
        r=m.decode(passage,a,b);left,right=r['character_span'];self.assertEqual(passage[left:right],r['answer']);self.assertEqual(r['answer'],'Café')

    def test_null_ties_and_policy_margin(self):
        self.assertEqual(m.decode('red',[0],[0],0)['status'],'abstained')
        self.assertEqual(m.decode('red',[1],[1],1,threshold=2)['status'],'abstained')
        self.assertEqual(m.decode('red',[1],[1],1)['status'],'answered')

    def test_empty_passage_null_distribution(self):
        self.assertEqual(m.decode('',[],[])['status'],'empty_passage')
        d=m.distribution([],[],2);np.testing.assert_array_equal(d['probabilities'],[1])
        g=m.loss_grad([],[],2,[None]);self.assertEqual(g['loss'],0);self.assertEqual(g['null_gradient'],0)

    def test_numerically_extreme_valid_scores(self):
        d=m.distribution([100,-100],[-100,100],-100,2)
        self.assertTrue(np.isfinite(d['log_probabilities']).all());self.assertAlmostEqual(d['probabilities'].sum(),1)

    def test_rejects_illegal_gold_mixed_null_and_bad_inputs(self):
        for gold in ([],[(1,0)],[(0,2)],[None,(0,0)],[(True,0)]):
            with self.assertRaises(ValueError):m.loss_grad([0,0],[0,0],0,gold,1)
        with self.assertRaises(ValueError):m.decode('two words',[0],[0])
        with self.assertRaises(ValueError):m.distribution([np.nan],[0])
        with self.assertRaises(ValueError):m.distribution([0],[0],max_length=True)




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
