"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='seq2seq';FORMULAS=6;CODE_LINES=129;name='seq2seq';KIND='concept'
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
import copy
import itertools
import unittest
import numpy as np


class Seq2seqTests(unittest.TestCase):
    def test_full_encoder_and_decoder_gradients(self):
        p=m.initialize(hidden=2);pairs=[([0,1],[1,0]),([1],[0]),([],[])]
        _,g=m.loss_grad(p,pairs);eps=1e-6
        for key,value in p.items():
            for index in np.ndindex(value.shape):
                high=copy.deepcopy(p);low=copy.deepcopy(p)
                high[key][index]+=eps;low[key][index]-=eps
                numeric=(m.loss_grad(high,pairs)[0]-m.loss_grad(low,pairs)[0])/(2*eps)
                self.assertAlmostEqual(g[key][index],numeric,places=8,msg=str((key,index)))

    def test_uniform_loss_and_empty_encoding(self):
        p={k:np.zeros_like(v) for k,v in m.initialize().items()}
        loss,_=m.loss_grad(p,[([0],[1]),([],[])])
        self.assertAlmostEqual(loss,np.log(3))
        np.testing.assert_array_equal(m.encode(p,[]),[np.zeros(8)])
        self.assertAlmostEqual(m.sequence_log_probability(p,[0],[1]),-2*np.log(3))

    def test_token_weighting_and_sequence_product(self):
        p=m.initialize();pairs=[([0,1],[1,0]),([],[])]
        loss,g=m.loss_grad(p,pairs)
        self.assertAlmostEqual(loss,-sum(m.sequence_log_probability(p,x,y) for x,y in pairs)/4)
        a,ga=m.loss_grad(p,pairs[:1]);b,gb=m.loss_grad(p,pairs[1:])
        self.assertAlmostEqual(loss,(3*a+b)/4)
        for key in g:np.testing.assert_allclose(g[key],(3*ga[key]+gb[key])/4,atol=1e-15)

    def test_empty_source_has_no_encoder_parameter_gradient(self):
        _,g=m.loss_grad(m.initialize(),[([],[1,0])])
        for key in ('Es','A','a'):np.testing.assert_array_equal(g[key],0)

    def test_encoder_affects_first_prediction(self):
        p=m.initialize();a=m.encode(p,[0,1])[-1];b=m.encode(p,[1,0])[-1]
        self.assertGreater(np.linalg.norm(a-b),.01)
        self.assertGreater(np.linalg.norm(m.step(p,a,m.BOS)[1]-m.step(p,b,m.BOS)[1]),.001)

    def test_beam_with_enough_capacity_matches_finite_exhaustion(self):
        p=m.initialize(hidden=2);source=[1,0];horizon=3
        candidates=[]
        for length in range(horizon):
            for content in itertools.product((0,1),repeat=length):
                candidates.append((content+(m.EOS,),m.sequence_log_probability(p,source,content),True))
        for content in itertools.product((0,1),repeat=horizon):
            h=m.encode(p,source)[-1];prev=m.BOS;score=0.
            for token in content:
                h,lp=m.step(p,h,prev);score+=float(lp[token]);prev=token
            candidates.append((content,score,False))
        expected=sorted(candidates,key=lambda a:(-a[1],a[0]))[0]
        actual=m.decode(p,source,width=64,max_steps=horizon)
        self.assertEqual(actual['tokens'],list(expected[0]));self.assertEqual(actual['terminated'],expected[2])
        self.assertAlmostEqual(actual['log_probability'],expected[1])

    def test_greedy_termination_cap_and_tie_rule(self):
        p={k:np.zeros_like(v) for k,v in m.initialize().items()}
        out=m.decode(p,[0],max_steps=3)
        self.assertEqual(out['tokens'],[0,0,0]);self.assertFalse(out['terminated'])
        p['c'][2]=1
        out=m.decode(p,[0],max_steps=3)
        self.assertEqual(out['tokens'],[2]);self.assertTrue(out['terminated'])

    def test_training_reduces_nll_and_fits_toy_reversal(self):
        result=m.demo()
        self.assertLess(result['final_token_nll'],.2)
        self.assertEqual(result['training_exact_matches'],15)

    def test_deterministic_initialization(self):
        a=m.initialize();b=m.initialize()
        for k in a:np.testing.assert_array_equal(a[k],b[k])

    def test_invalid_inputs_and_bounds(self):
        p=m.initialize()
        for bad in ([2],[True],[.5],[0]*33):
            with self.assertRaises(ValueError):m.encode(p,bad)
        with self.assertRaises(ValueError):m.loss_grad(p,[])
        for width in (0,True,65):
            with self.assertRaises(ValueError):m.decode(p,[0],width=width)
        p['W'][0,0]=np.nan
        with self.assertRaises(ValueError):m.decode(p,[])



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
            text=read(locale);self.assertEqual(text.count('<figure data-sequence-figure='),1)
            for suffix in ('','-mobile'):
                name=f'/examples/nlp/{TOPIC}/{locale}{suffix}.svg';self.assertIn(name,text)
                svg=ET.parse(ROOT/'public'/name.lstrip('/')).getroot();self.assertEqual(svg.attrib['role'],'img')
                for tag in ('title','desc'):self.assertTrue(svg.find('{http://www.w3.org/2000/svg}'+tag).text)



if __name__=='__main__':unittest.main()
