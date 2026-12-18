"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='exposure-bias';FORMULAS=6;CODE_LINES=111;name='exposure_bias';KIND='concept'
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
import itertools
import math
import unittest
import numpy as np


class ExposureBiasTests(unittest.TestCase):
    def test_markov_path_enumeration(self):
        epsilon,recovery,initial=.2,.3,.4
        p=np.array([[1-epsilon,epsilon],[recovery,1-recovery]])
        trace=m.deviation(epsilon,recovery,6,initial)
        for n in range(7):
            exact=0.
            for path in itertools.product((0,1),repeat=n+1):
                mass=[1-initial,initial][path[0]]
                for a,b in zip(path,path[1:]):mass*=p[a,b]
                exact+=mass*path[-1]
            self.assertAlmostEqual(trace[n],exact)

    def test_absorbing_error_closed_form(self):
        t=np.arange(21)
        np.testing.assert_allclose(m.deviation(.1,0),1-.9**t,atol=1e-15)

    def test_recovery_closed_form_and_limit(self):
        t=np.arange(21); fixed=.1/(.1+.4)
        np.testing.assert_allclose(m.deviation(.1,.4),fixed*(1-.5**t),atol=1e-15)
        self.assertAlmostEqual(m.deviation(.1,.4,100)[-1],.2)

    def test_boundaries_include_periodic_case(self):
        np.testing.assert_array_equal(m.deviation(1,1,6),[0,1,0,1,0,1,0])
        np.testing.assert_array_equal(m.deviation(0,0,5,.4),np.full(6,.4))
        np.testing.assert_array_equal(m.deviation(0,1,2,1),[1,0,0])
        self.assertEqual(m.deviation(.2,.3,0,.7).tolist(),[.7])

    def test_recovery_can_reduce_current_deviation(self):
        values=m.deviation(.1,.4,20,initial=.8)
        self.assertTrue(np.all(np.diff(values)<0))

    def test_scheduled_joint_by_independent_coin_enumeration(self):
        for r in (0,.25,.5,.75,1):
            joint=np.zeros((2,2))
            for original,replace,draw in itertools.product((0,1),repeat=3):
                mass=.5*([1-r,r][replace])*.5
                prefix=draw if replace else original
                joint[prefix,original]+=mass
            np.testing.assert_allclose(m.scheduled_joint(r),joint)

    def test_conditional_fit_and_gold_objective(self):
        for r in (0,.25,.5,1):
            a=m.scheduled_joint(r); q=m.conditional_fit(a)
            np.testing.assert_allclose(q,[[1-r/2,r/2],[r/2,1-r/2]])
            self.assertAlmostEqual(m.cross_entropy(m.scheduled_joint(0),q),-math.log(1-r/2))

    def test_fit_minimizes_perturbed_objective(self):
        a=m.scheduled_joint(.4); best=m.cross_entropy(a,m.conditional_fit(a))
        for first in np.linspace(.05,.95,10):
            for second in np.linspace(.05,.95,10):
                q=np.array([[first,1-first],[second,1-second]])
                self.assertGreaterEqual(m.cross_entropy(a,q)+1e-14,best)

    def test_fully_synthetic_loses_dependence(self):
        a=m.scheduled_joint(1); q=m.conditional_fit(a)
        np.testing.assert_array_equal(a,np.full((2,2),.25))
        np.testing.assert_array_equal(q,np.full((2,2),.5))
        self.assertAlmostEqual(m.cross_entropy(m.scheduled_joint(0),q),math.log(2))

    def test_unobserved_zero_vs_impossible_observed(self):
        self.assertEqual(m.cross_entropy(m.scheduled_joint(0),np.eye(2)),0)
        self.assertTrue(math.isinf(m.cross_entropy(m.scheduled_joint(1),np.eye(2))))

    def test_prefix_diagnostic_and_undefined_ratio(self):
        a=m.prefix_comparison([1,0],[.8,.2],[.1,.9])
        self.assertAlmostEqual(a['model_error'],.26); self.assertAlmostEqual(a['ratio'],2.6)
        b=m.prefix_comparison([1,0],[.8,.2],[0,.9])
        self.assertIsNone(b['ratio']); self.assertEqual(b['ratio_status'],'undefined_zero_denominator')
        self.assertIsNone(m.prefix_comparison([1,0],[1,0],[0,0])['ratio'])
        self.assertAlmostEqual(m.prefix_comparison([.5,.5],[.9,.1],[.1,.9])['gap'],-.32)

    def test_invalid_probability_shapes_and_unidentified_prefix(self):
        for value in (-1,2,True,'0.5',float('nan'),float('inf'),[.5]):
            with self.assertRaises(ValueError):m.deviation(value,.1)
        for steps in (-1,True,1.5,10001):
            with self.assertRaises(ValueError):m.deviation(.1,.1,steps)
        for a in ([[1,0],[0,0]],[[.5,.5]],[[.5,-.1],[.1,.5]]):
            with self.assertRaises(ValueError):m.conditional_fit(a)
        with self.assertRaises(ValueError):m.prefix_comparison([1,0],[1,1],[0,1])
        with self.assertRaises(ValueError):m.prefix_comparison([1,0],[1,0],[0,2])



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
