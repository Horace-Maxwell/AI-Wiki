"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='autoregressive-models';FORMULAS=10;CODE_LINES=84;name='autoregressive';KIND="concept"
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

class AutoregressiveTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.r=m.demo()
 def test_01_all_74_gradients(self):
  p=m.initialize();x=m.all_states();w=m.target();r=m.objective(x,p,w);eps=1e-6;count=0
  for k,a in p.items():
   for idx in np.ndindex(a.shape):
    plus=copy.deepcopy(p);minus=copy.deepcopy(p);plus[k][idx]+=eps;minus[k][idx]-=eps
    expected=(m.objective(x,plus,w)['loss']-m.objective(x,minus,w)['loss'])/(2*eps)
    self.assertAlmostEqual(expected,r['gradient'][k][idx],places=7);count+=1
  self.assertEqual(count,74)
 def test_02_uniform_normalization(self):
  p={k:np.zeros_like(v) for k,v in m.initialize().items()};r=m.objective(m.all_states(),p);np.testing.assert_allclose(np.exp(r['log_joint']),1/16);self.assertAlmostEqual(r['loss'],math.log(16))
 def test_03_every_order_normalized(self):
  for permutation in itertools.permutations(range(4)):
   q=np.exp(m.objective(m.all_states(),m.initialize(),permutation=permutation)['log_joint']);self.assertAlmostEqual(q.sum(),1,places=12)
 def test_04_mask_reachability(self):
  for sequence in itertools.permutations(range(4)):
   mask,degree,h=m.masks(sequence);reach=mask['w'].astype(int)@mask['v'].astype(int)+mask['a'];self.assertTrue(np.all(reach[degree[:,None]>=degree]==0));self.assertFalse(mask['v'][:,degree.argmin()].any())
 def test_05_causal_flip_all_inputs(self):
  x=m.all_states();p=m.initialize();base=m.objective(x,p)['probabilities']
  for i in range(4):
   changed=x.copy();changed[:,i]=1-changed[:,i];q=m.objective(changed,p)['probabilities'];np.testing.assert_array_equal(q[:,:i+1],base[:,:i+1])
 def test_06_masked_parameters_have_zero_gradient(self):
  p=m.initialize();r=m.objective(m.all_states(),p);mask,_,_=m.masks()
  for k in mask:np.testing.assert_array_equal(r['gradient'][k][~mask[k]],0)
 def test_07_masked_parameter_change_has_no_effect(self):
  p=m.initialize();x=m.all_states();r=m.objective(x,p);mask,_,_=m.masks()
  for k in mask:p[k][~mask[k]]=19
  np.testing.assert_array_equal(m.objective(x,p)['log_joint'],r['log_joint'])
 def test_08_training_and_target_entropy(self):
  r=self.r;self.assertLess(r['training']['last'],r['training']['first']);p=np.array(r['target']);q=np.array(r['distribution']);h=-p@np.log(p);self.assertGreaterEqual(r['training']['last']+1e-12,h);self.assertAlmostEqual(r['training']['last'],-p@np.log(q))
 def test_09_joint_from_sequential_conditionals(self):
  x=m.all_states();p={k:np.array(v) for k,v in self.r['parameters'].items()};q=[]
  for row in x:
   prefix=np.zeros((1,4));product=1.
   for j in range(4):
    probability=m.objective(prefix,p)['probabilities'][0,j];product*=probability if row[j] else 1-probability;prefix[0,j]=row[j]
   q.append(product)
  np.testing.assert_allclose(q,self.r['distribution'],atol=1e-14)
 def test_10_sampling(self):
  p={k:np.array(v) for k,v in self.r['parameters'].items()};a=m.sample(p,count=10);np.testing.assert_array_equal(a,m.sample(p,count=10));self.assertLess(np.abs(np.array(self.r['sampled'])-self.r['distribution']).sum()/2,.05)
 def test_11_leaky_is_not_joint(self):
  r=m.leaky_identity(4);expected=(2/(1+math.exp(-4)))**4;self.assertAlmostEqual(r['total'],expected);self.assertGreater(r['total'],14);self.assertLess(r['per_row_reconstruction_nll'],.08)
 def test_12_published_nade_pseudocode_counterexample(self):
  # The PDF prints initial p=0 and a plus instead of the Bernoulli product.
  self.assertEqual(0*math.prod([.5]*4),0);self.assertEqual(sum([(.5+1)**4]*16),3**4)
  self.assertEqual(sum([math.prod([.5]*4)]*16),1)
 def test_13_parameter_and_binary_bounds(self):
  p=m.initialize()
  for x in [[],[[0]*3],[[True]*4],[[2]*4],[[np.nan]*4]]:
   with self.assertRaises(ValueError):m.objective(x,p)
  p['a']=np.full((4,4),np.iinfo(np.int64).min)
  with self.assertRaises(ValueError):m.parameters(p)
 def test_14_order_and_training_validation(self):
  for o in [[0,0,2,3],[0,1,2],[0.,1.,2.,3.],[True,False,True,False]]:
   with self.assertRaises(ValueError):m.masks(o)
  for n,rate in [(-1,.1),(1001,.1),(2,0),(2,1),(True,.1)]:
   with self.assertRaises(ValueError):m.fit(n,rate)
 def test_15_reverse_is_valid_but_different(self):
  self.assertAlmostEqual(self.r['reversed_total'],1);self.assertGreater(np.max(abs(np.array(self.r['reversed_distribution'])-self.r['distribution'])),.01)
 def test_16_invalid_weights_sampling_and_stability(self):
  p=m.initialize();x=m.all_states()
  for w in [np.zeros(16),np.ones(15)/15,np.full(16,np.nan)]:
   with self.assertRaises(ValueError):m.objective(x,p,w)
  with self.assertRaises(ValueError):m.sample(p,count=0)
  p['c']=np.array([-20,20,-20,20]);self.assertTrue(np.isfinite(m.objective(x,p)['log_joint']).all())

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
