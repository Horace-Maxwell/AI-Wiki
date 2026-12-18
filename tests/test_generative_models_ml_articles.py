"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='generative-models';FORMULAS=9;CODE_LINES=71;name='generative';KIND="concept"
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
    elif isinstance(a,float):case.assertTrue(math.isclose(a,b,rel_tol=1e-11,abs_tol=1e-11),(a,b))
    else:case.assertEqual(a,b)
import numpy as np
docs={lang:(front(read(lang)),read(lang),program(read(lang))) for lang in ["en","zh"]}

import copy,itertools

from fractions import Fraction

class GenerativeTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.r=m.demo()
 def test_01_states_and_bounds(self):
  self.assertEqual({tuple(x) for x in m.states(3)},set(itertools.product([0,1],repeat=3)))
  for d in [0,11,True,2.0]:
   with self.assertRaises(ValueError):m.states(d)
 def test_02_probability_validation(self):
  for p in [[],[True],[.2,.2],[-.1,1.1],[np.nan],[np.inf],[[1]]]:
   with self.assertRaises(ValueError):m.probabilities(p)
 def test_03_independent_marginals(self):
  r=self.r;x=np.array(r['states']);q=np.array(r['models']['independent']);np.testing.assert_allclose(q,1/8);np.testing.assert_allclose(q@x,[.5,.5,.5]);self.assertEqual(q[[0,7]].sum(),.25)
 def test_04_product_distribution_oracle(self):
  theta=[Fraction(1,4),Fraction(2,3),Fraction(3,5)];expected=[math.prod(t if x else 1-t for t,x in zip(theta,row)) for row in itertools.product([0,1],repeat=3)]
  np.testing.assert_allclose(m.bernoulli([float(x) for x in theta]),[float(x) for x in expected]);self.assertEqual(sum(expected),1)
 def test_05_bernoulli_endpoints(self):
  np.testing.assert_array_equal(m.bernoulli([0,1]),[0,1,0,0])
  for t in [[True],[float('nan')],[1.1],[-.01],[[.5]]]:
   with self.assertRaises(ValueError):m.bernoulli(t)
 def test_06_mixture_hand(self):
  q=m.mixture([.5,.5],[[.1]*3,[.9]*3]);np.testing.assert_allclose(q,[.365,.045,.045,.045,.045,.045,.045,.365]);self.assertAlmostEqual(q.sum(),1)
 def test_07_mixture_invalid(self):
  for w,t in [([1],[[.5],[.5]]),([.5,.5],[[.5],[1.1]]),([1],[.5])]:
   with self.assertRaises(ValueError):m.mixture(w,t)
 def test_08_entropy_nll_kl_and_tv(self):
  r=self.r['metrics']['independent'];self.assertAlmostEqual(r['entropy'],math.log(2));self.assertAlmostEqual(r['nll'],math.log(8));self.assertAlmostEqual(r['kl'],math.log(4));self.assertAlmostEqual(r['total_variation'],.75)
 def test_09_support_failure_not_zero(self):
  r=self.r['metrics']['memorizer'];self.assertTrue(r['support_failure']);self.assertIsNone(r['nll']);self.assertIsNone(r['kl']);self.assertEqual(r['valid_mass'],1);self.assertEqual(r['total_variation'],.5)
 def test_10_em_monotonic_and_feasible(self):
  for floor in [.05,.4]:
   r=m.fit_mixture(self.r['truth'],floor=floor);self.assertTrue(np.all(np.diff(r['history'])<=1e-12));self.assertTrue(np.all((r['theta']>=floor)&(r['theta']<=1-floor)))
 def test_11_em_first_update(self):
  r=m.fit_mixture(self.r['truth'],steps=1);np.testing.assert_allclose(r['theta'],[[.05]*3,[.95]*3]);np.testing.assert_allclose(r['weights'],[.5,.5]);self.assertAlmostEqual(r['distribution'][0],.42875)
 def test_12_em_zero_and_invalid(self):
  self.assertEqual(len(m.fit_mixture(self.r['truth'],steps=0)['history']),1)
  for s,f in [(-1,.05),(201,.05),(1,0),(1,.5),(True,.05)]:
   with self.assertRaises(ValueError):m.fit_mixture(self.r['truth'],steps=s,floor=f)
 def test_13_sampling(self):
  q=self.r['models']['latent_mixture'];a=m.sample(q);np.testing.assert_array_equal(a,m.sample(q));self.assertAlmostEqual(a.sum(),1);self.assertLess(abs(a-q).sum()/2,.05)
  with self.assertRaises(ValueError):m.sample(q,count=0)
 def test_14_dimension_bound(self):
  r=m.high_dimensional_mix();self.assertAlmostEqual(r['valid_sample_mass'],.01);self.assertAlmostEqual(r['excess_nll_per_dimension'],math.log(100)/128);self.assertLess(r['excess_nll_per_dimension'],.036)
  for d in [2,3,8,128]:
   r=m.high_dimensional_mix(d);self.assertLessEqual(r['excess_nll_per_dimension'],r['bound_per_dimension']+1e-14)
 def test_15_small_mixture_matches_enumeration(self):
  p=np.zeros(8);p[[0,7]]=.5;q=.01*p+.99/8;r=m.high_dimensional_mix(3);self.assertAlmostEqual(r['valid_sample_mass'],q[[0,7]].sum());self.assertAlmostEqual(r['nll'],-np.log(q[0]))
 def test_16_validity_is_declared(self):
  p=np.ones(2)/2
  with self.assertRaises(ValueError):m.metrics(p,p,[1,0])
  self.assertEqual(m.metrics(p,p,np.array([False,False]))['valid_mass'],0)

class ArticleExamples(unittest.TestCase):
    def test_displayed_numbers(self):
        d=m.demo()
        if name=='generative':
            self.assertAlmostEqual(d['metrics']['independent']['nll'],np.log(8));self.assertAlmostEqual(d['metrics']['independent']['kl'],np.log(4));self.assertEqual(d['metrics']['independent']['valid_mass'],.25)
            self.assertAlmostEqual(d['mixture']['distribution'][0],.42875);self.assertAlmostEqual(d['metrics']['latent_mixture']['valid_mass'],.8575);self.assertAlmostEqual(d['metrics']['latent_mixture']['nll'],.8468812805019874)
            self.assertIsNone(d['metrics']['memorizer']['nll']);self.assertTrue(d['metrics']['memorizer']['support_failure']);self.assertAlmostEqual(d['high_dimensional']['excess_nll_per_dimension'],.03597789207803196)
        else:
            extreme={k:np.full_like(v,20) for k,v in m.initialize().items()};r=m.objective(m.all_states(),extreme);self.assertTrue(np.any(r['probabilities']==1));self.assertTrue(np.isfinite(r['log_joint']).all())
            self.assertEqual(d['parameter_count'],74);self.assertEqual(sum(d['active_weights'].values())+10,40);self.assertEqual(d['causal_error'],0)
            self.assertAlmostEqual(d['total'],1);self.assertAlmostEqual(d['reversed_total'],1);self.assertAlmostEqual(d['training']['first'],2.7721572985761216);self.assertAlmostEqual(d['training']['last'],1.6702760782392034)
    def test_exercise_answers(self):
        if name=='generative':
            d=m.demo();self.assertEqual(d['metrics']['memorizer']['total_variation'],.5);self.assertEqual(d['metrics']['memorizer']['valid_mass'],1)
            self.assertAlmostEqual(.75**3/(.75**3+.25**3),27/28);self.assertAlmostEqual(1/28,.03571428571428571)
            r=m.fit_mixture(d['truth'],steps=1);np.testing.assert_allclose(r['theta'],[[.05]*3,[.95]*3]);self.assertAlmostEqual(m.high_dimensional_mix()['valid_sample_mass'],.01)
        else:
            mask,degree,hidden=m.masks();self.assertTrue(mask['w'][1,1]);self.assertFalse(mask['v'][1,1]);self.assertTrue(mask['v'][1,2]);self.assertEqual(sum(x.size-int(x.sum()) for x in mask.values()),34)
            self.assertGreater(m.leaky_identity(4)['total'],14);self.assertLess(m.leaky_identity(4)['per_row_reconstruction_nll'],.08)
            d=m.demo();self.assertGreater(np.max(abs(np.array(d['distribution'])-d['reversed_distribution'])),.01)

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
        folder=ROOT/'public/examples/generative'/TOPIC;data=json.loads((folder/'data.json').read_text())
        self.assertEqual(data['programSHA256'],hashlib.sha256(program(read('en')).encode()).hexdigest())
        equivalent(self,data['result'],m.demo())
        for locale in ('en','zh'):
            text=read(locale);self.assertEqual(text.count('<figure data-generative-figure='),1)
            for suffix in ('','-mobile'):
                name=f'/examples/generative/{TOPIC}/{locale}{suffix}.svg';self.assertIn(name,text)
                svg=ET.parse(ROOT/'public'/name.lstrip('/')).getroot();self.assertEqual(svg.attrib['role'],'img')
                for tag in ('title','desc'):self.assertTrue(svg.find('{http://www.w3.org/2000/svg}'+tag).text)

if __name__=='__main__':unittest.main()
