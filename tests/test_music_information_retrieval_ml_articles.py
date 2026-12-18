"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='music-information-retrieval';FORMULAS=8;CODE_LINES=96;name='mir';KIND="concept"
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

class MIRTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.output=m.demo()
 def test_01_tone_and_features(self):
  x=m.synth([69]);self.assertEqual(len(x),1024);self.assertLessEqual(abs(x).max(),.8)
  f=m.features(x);self.assertEqual(f['chroma'].shape,(1,12));self.assertEqual(f['chroma'].argmax(),9);self.assertAlmostEqual(np.linalg.norm(f['chroma']),1)
 def test_02_octave_information_loss(self):
  f=m.pool_power([[1,0],[0,1]],[440,880]);np.testing.assert_array_equal(f[0],f[1]);self.assertEqual(f[0,9],1)
  self.assertGreater(self.output['octave_chroma_distance'],0);self.assertLess(self.output['octave_chroma_distance'],.002)
 def test_03_semitone_boundary(self):
  boundary=440*2**(.5/12);r=m.pool_power([[1,2,4]],[boundary*.999,boundary*1.001,0]);self.assertEqual(r[0,9],1);self.assertEqual(r[0,10],2);self.assertEqual(r.sum(),3)
 def test_04_silence_policy(self):
  r=m.features(np.zeros(2048));np.testing.assert_array_equal(r['chroma'],0);self.assertFalse(r['non_silent'].any())
  with self.assertRaises(ValueError):m.cost_matrix(r['chroma'],np.ones((2,12)))
 def test_05_flux_increase_only(self):
  f=m.features(m.synth([60,60,67]));self.assertEqual(f['flux'][0],0);self.assertAlmostEqual(f['flux'][1],0);self.assertGreater(f['flux'][2],0)
 def test_06_cosine_cost(self):
  x=np.eye(12)[:2];np.testing.assert_allclose(m.cost_matrix(x,x),[[0,1],[1,0]])
  np.testing.assert_allclose(m.cost_matrix(.3*x,.5*x),[[0,1],[1,0]])
 def test_07_subsequence_hand(self):
  c=np.array([[1,0,1,1],[1,1,0,1]],float);r=m.subsequence(c)
  self.assertEqual((r['start'],r['end'],r['cost']),(1,2,0));self.assertEqual(r['path'],[(0,1),(1,2)])
 def test_08_independent_path_enumeration(self):
  def paths(c,i,j):
   if i==len(c)-1:best=c[i,j]
   else:best=float('inf')
   for di,dj in [(1,0),(0,1),(1,1)]:
    if i+di<len(c) and j+dj<c.shape[1]:best=min(best,c[i,j]+paths(c,i+di,j+dj))
   return best
  rng=np.random.default_rng(7)
  for _ in range(12):
   c=rng.integers(0,3,(3,4)).astype(float);expected=min(paths(c,0,j) for j in range(4));self.assertEqual(m.subsequence(c)['cost'],expected)
 def test_09_ties_and_degenerate_path(self):
  r=m.subsequence(np.zeros((3,4)));self.assertEqual(r['start'],0);self.assertEqual(r['end'],0);self.assertEqual(r['path'],[(0,0),(1,0),(2,0)])
  r=m.subsequence([[1,.5,0]]);self.assertEqual(r['start'],2);self.assertEqual(r['end'],2)
 def test_10_audio_match_and_shift(self):
  r=self.output['aligned'];self.assertEqual(r['shift'],10);self.assertEqual((r['start'],r['end']),(3,8));self.assertLess(r['cost'],1e-6);self.assertGreater(self.output['without_transposition'],.1)
 def test_11_path_cost_and_monotonicity(self):
  r=self.output['aligned'];p=r['path'];c=np.array(r['local']);self.assertAlmostEqual(sum(c[i,j] for i,j in p),r['cost'])
  self.assertTrue(all(tuple(np.array(b)-a) in [(1,0),(0,1),(1,1)] for a,b in zip(p,p[1:])))
 def test_12_ranking_and_ap(self):
  self.assertEqual(self.output['ranking'][0],'transposed_stretched');self.assertEqual(self.output['evaluation']['ap'],1)
  r=m.average_precision(['a','b','c','d'],{'a','c'});self.assertAlmostEqual(r['ap'],(1+2/3)/2)
 def test_13_ap_empty_and_invalid(self):
  self.assertIsNone(m.average_precision(['a'],set())['ap'])
  for ranked,relevant in [(['a','a'],{'a'}),(['a'],{'b'}),([],set())]:
   with self.assertRaises(ValueError):m.average_precision(ranked,relevant)
 def test_14_periodicity_arithmetic(self):
  x=np.zeros(64);x[::8]=1;r=m.periodicity(x,16)
  self.assertEqual(r['raw'][7],7);self.assertEqual(r['raw'][15],6);self.assertEqual(r['bpm'][7],120);self.assertEqual(r['bpm'][15],60)
  self.assertEqual(r['overlap_normalized'][7],.125);self.assertEqual(r['overlap_normalized'][15],.125)
 def test_15_input_validation(self):
  np.testing.assert_array_equal(m.synth(np.array([60],dtype=np.uint64)),m.synth([60]))
  for p in [[],[30],[85],[True],[60.5]]:
   with self.assertRaises(ValueError):m.synth(p)
  for x in [[0],np.zeros(1025),np.full(1024,np.nan),np.full(1024,2)]:
   with self.assertRaises(ValueError):m.features(x)
  for x in [[],np.ones((2,2)),[float('inf')]*8]:
   with self.assertRaises(ValueError):m.periodicity(x,16)
 def test_16_preserved_output(self):
  old=json.loads((FOLDER/'example.stdout.txt').read_text());self.assertEqual(old['ranking'],self.output['ranking']);self.assertAlmostEqual(old['aligned']['cost'],self.output['aligned']['cost'],places=11)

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
