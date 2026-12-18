"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='music-generation';FORMULAS=10;CODE_LINES=104;name='generation';KIND="concept"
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

class GenerationTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.output=m.demo()
 def test_01_all_143_gradients(self):
  p=m.initialize();y=[0,3,4,8,0];eps=1e-6;r=m.objective(y,p,1);count=0
  for key,value in p.items():
   for index in np.ndindex(value.shape):
    plus=copy.deepcopy(p);minus=copy.deepcopy(p);plus[key][index]+=eps;minus[key][index]-=eps
    exact=(m.objective(y,plus,1)['loss']-m.objective(y,minus,1)['loss'])/(2*eps)
    self.assertAlmostEqual(exact,r['gradient'][key][index],places=7);count+=1
  self.assertEqual(count,143)
 def test_02_uniform_baseline(self):
  p={k:np.zeros_like(v) for k,v in m.initialize().items()};r=m.objective([0,1,8],p)
  self.assertAlmostEqual(r['loss'],np.log(9));np.testing.assert_allclose(r['probabilities'],1/9)
 def test_03_attention_masks(self):
  r=m.objective([0,1,2,3],m.initialize());np.testing.assert_allclose(r['attention'].sum(axis=1),1);np.testing.assert_array_equal(np.triu(r['attention'],1),0)
 def test_04_strict_target_shift(self):
  y=[0,1,2,3,4,5];z=y.copy();z[3]=8;p=m.initialize();a=m.objective(y,p);b=m.objective(z,p)
  np.testing.assert_array_equal(a['logits'][:4],b['logits'][:4]);self.assertGreater(abs(a['logits'][4:]-b['logits'][4:]).max(),0)
 def test_05_relative_lag_saturation(self):
  p=m.initialize();r=m.objective([0]*12,p)
  self.assertGreater(abs(r['gradient']['relative'][7]).max(),0);self.assertEqual(r['gradient']['relative'].shape,(8,4))
 def test_06_condition_gradient(self):
  r=m.objective([0,1,2],m.initialize(),1);np.testing.assert_array_equal(r['gradient']['condition'][0],0)
  np.testing.assert_array_equal(r['gradient']['condition'][1],r['gradient']['bias'])
 def test_07_training_result(self):
  r=self.output['training'];self.assertLess(r['last'],r['first']);self.assertAlmostEqual(r['first'],2.157082199278487);self.assertAlmostEqual(r['last'],.9719227476165504)
 def test_08_reproducible_sampling(self):
  p=self.output['parameters'];a=m.sample(p,0,[0],12,seed=3);self.assertEqual(a,m.sample(p,0,[0],12,seed=3));self.assertEqual(a[0],0)
  self.assertNotEqual(a,m.sample(p,1,[0],12,seed=3))
 def test_09_temperature_and_prefix(self):
  p=m.initialize();self.assertEqual(m.sample(p,prefix=[0,1],length=2),[0,1]);self.assertEqual(len(m.sample(p,length=3,temperature=.1)),3)
  with self.assertRaises(ValueError):m.sample(p,temperature=0)
 def test_10_fixed_grid_events(self):
  r=m.note_events([0,8,3]);self.assertEqual([e['pitch'] for e in r],[60,64]);self.assertEqual(r[1]['start'],.5);self.assertEqual(r[1]['end'],.75);self.assertEqual(r[0]['velocity'],80)
  self.assertEqual(m.note_events([8,8]),[])
 def test_11_delay_roundtrip(self):
  for t,k in itertools.product([1,2,4,16],[1,2,4]):
   codes=np.arange(t*k).reshape(t,k)%8;layout=m.delay_pack(codes);self.assertEqual(layout.shape,(t+k-1,k));np.testing.assert_array_equal(m.delay_unpack(layout,t),codes)
 def test_12_delay_known_layout(self):
  np.testing.assert_array_equal(m.delay_pack([[0,1],[2,3]]),[[0,-1],[2,1],[-1,3]])
 def test_13_delay_missing_extra_tail(self):
  layout=m.delay_pack([[0,1],[2,3]])
  for bad in [layout[:-1],np.array([[0,7],[2,1],[-1,3]]),np.array([[0,-1],[2,1],[-1,-1]])]:
   with self.assertRaises(ValueError):m.delay_unpack(bad,2)
 def test_14_parallel_independence_counterexample(self):
  p=np.array(self.output['parallel_counterexample']['true_joint']);q=np.outer(p.sum(axis=1),p.sum(axis=0));np.testing.assert_array_equal(q,self.output['parallel_counterexample']['independent_joint']);self.assertEqual(q[p==0].sum(),.5)
 def test_15_input_boundaries(self):
  for x in [[],[9],[-1],[True],[1.2],list(range(65))]:
   with self.assertRaises(ValueError):m.tokens(x)
  for c in [-1,2,True]:
   with self.assertRaises(ValueError):m.objective([0],m.initialize(),c)
  with self.assertRaises(ValueError):m.parameters(dict(m.initialize(),extra=1))
  bad=m.initialize();bad['q']=np.full((4,4),np.iinfo(np.int64).min,dtype=np.int64)
  with self.assertRaises(ValueError):m.parameters(bad)
 def test_16_conditional_distributions_and_json(self):
  p=self.output['condition_probabilities'];self.assertGreater(p['0'][3],p['1'][3]);self.assertGreater(p['1'][2],p['0'][2]);self.assertEqual(self.output['causal_prefix_error'],0);json.dumps(self.output,allow_nan=False)

class ArticleExamples(unittest.TestCase):
    def test_displayed_numbers(self):
        d=m.demo()
        if name=='mir':
            self.assertEqual(d['aligned']['shift'],10);self.assertEqual((d['aligned']['start'],d['aligned']['end']),(3,8));self.assertAlmostEqual(d['aligned']['cost'],2.9494273623420497e-7,places=11)
            self.assertAlmostEqual(d['aligned']['cost_per_query_frame'],7.373568405855124e-8,places=11);self.assertAlmostEqual(d['octave_chroma_distance'],.0010573602637704807,places=10)
            self.assertEqual(d['evaluation']['ap'],1);self.assertEqual(d['ranking'][0],'transposed_stretched')
        else:
            self.assertEqual(d['parameter_count'],143);self.assertAlmostEqual(d['training']['first'],2.157082199278487);self.assertAlmostEqual(d['training']['last'],.9719227476165504)
            self.assertEqual(d['samples']['0'][:8],[0,3,0,8,0,3,3,3]);self.assertEqual(d['samples']['1'][:8],[0,2,0,8,0,2,4,4]);self.assertEqual(len(d['delay_layout']),6)
    def test_exercise_answers(self):
        if name=='mir':
            np.testing.assert_array_equal(m.pool_power([[1,0],[0,1]],[440,880])[:,9],[1,1])
            r=m.subsequence(np.zeros((3,4)));self.assertEqual(r['path'],[(0,0),(1,0),(2,0)])
            pulses=np.zeros(64);pulses[::8]=1;t=m.periodicity(pulses,16);self.assertEqual(t['bpm'][7],120);self.assertEqual(t['bpm'][15],60);self.assertEqual(t['overlap_normalized'][7],t['overlap_normalized'][15])
            self.assertAlmostEqual(m.average_precision(['a','b','c','d'],{'a','c'})['ap'],5/6);self.assertIsNone(m.average_precision(['a'],set())['ap'])
        else:
            r=m.note_events([0,8,3]);self.assertEqual([(x['pitch'],x['start'],x['end']) for x in r],[(60,0,.25),(64,.5,.75)])
            self.assertEqual(m.demo()['causal_prefix_error'],0);layout=m.delay_pack(np.zeros((4,3),int));self.assertEqual(layout.shape,(6,3))
            with self.assertRaises(ValueError):m.delay_unpack(layout[:4],4)
            joint=np.array([[.5,0],[0,.5]]);q=np.outer(joint.sum(axis=1),joint.sum(axis=0));self.assertEqual(q[joint==0].sum(),.5)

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
        folder=ROOT/'public/examples/audio'/TOPIC;data=json.loads((folder/'data.json').read_text())
        self.assertEqual(data['programSHA256'],hashlib.sha256(program(read('en')).encode()).hexdigest())
        equivalent(self,data['result'],m.demo())
        for locale in ('en','zh'):
            text=read(locale);self.assertEqual(text.count('<figure data-music-figure='),1)
            for suffix in ('','-mobile'):
                name=f'/examples/audio/{TOPIC}/{locale}{suffix}.svg';self.assertIn(name,text)
                svg=ET.parse(ROOT/'public'/name.lstrip('/')).getroot();self.assertEqual(svg.attrib['role'],'img')
                for tag in ('title','desc'):self.assertTrue(svg.find('{http://www.w3.org/2000/svg}'+tag).text)

if __name__=='__main__':unittest.main()
