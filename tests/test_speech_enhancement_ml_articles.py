"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='speech-enhancement';FORMULAS=8;CODE_LINES=110;name='enhancement';KIND="concept"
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


import unittest
import numpy as np


class EnhancementChecks(unittest.TestCase):
    def test_transform_round_trip_including_short_and_odd_signals(self):
        rng=np.random.default_rng(7)
        for n in [1,3,31,64,65,511,4096]:
            for frame in [8,32,64,256]:
                x=rng.normal(size=n);a=m.analyze(x,frame)
                np.testing.assert_allclose(m.synthesize(a,a['z']),x,atol=2e-15)
    def test_sine_window_complementarity(self):
        a=m.analyze(np.ones(64));w=a['window'];np.testing.assert_allclose(w[:32]**2+w[32:]**2,1,atol=4e-16)
    def test_unchanged_noise_free_signal(self):
        x=np.sin(np.arange(129));r=m.enhance(x,np.zeros(256),'magnitude');np.testing.assert_allclose(r['values'],x,atol=1e-15)
    def test_calibration_excludes_padded_frames(self):
        p=m.noise_profile(np.ones(256),64);self.assertEqual(p['frames'],7)
        w=np.sin(np.pi*(np.arange(64)+.5)/64);np.testing.assert_allclose(p['magnitude'],abs(np.fft.rfft(w)),atol=1e-14)
        with self.assertRaises(ValueError):m.noise_profile(np.zeros(63))
    def test_three_gains_by_hand(self):
        p={'magnitude':np.full(5,2.),'power':np.full(5,4.)};x=np.full((1,5),3.)
        for mode,value in [('magnitude',1/3),('power',np.sqrt(5)/3),('wiener',5/9)]:np.testing.assert_allclose(m.gains(x,p,mode),value,atol=1e-15)
    def test_power_subtraction_and_wiener_gains_differ(self):
        p={'power':np.ones(5)};x=np.full((1,5),2.)
        np.testing.assert_allclose(m.gains(x,p,'power')**2,m.gains(x,p,'wiener'),atol=2e-16)
    def test_gain_floor_and_zero_bins(self):
        p={'power':np.ones(5)*100};g=m.gains(np.zeros((2,5)),p,'power',floor=.03);np.testing.assert_array_equal(g,np.full((2,5),.03))
        self.assertEqual(m.enhance(np.zeros(64),np.ones(64))['values'].tolist(),[0.]*64)
    def test_gain_decay_recurrence_and_reset(self):
        p={'magnitude':np.ones(5)};a=np.tile([2.,1.,1.,2.],(5,1)).T
        np.testing.assert_allclose(m.gains(a,p,decay=.5)[:,0],[.5,.25,.125,.5])
        self.assertEqual(m.gains(a[1:2],p,decay=.5)[0,0],0)
    def test_integer_magnitudes_do_not_overflow(self):
        x=np.full((1,5),20,dtype=np.uint8);p={'power':np.full(5,200,dtype=np.uint8)}
        np.testing.assert_allclose(m.gains(x,p,'wiener'),.5)
    def test_wiener_minimum_from_independent_enumeration(self):
        s=np.array([-1,-1,1,1]);n=np.array([-2,2,-2,2]);optimum=1/5
        for g in [0,.1,.2,.3,.8,1]:self.assertAlmostEqual(np.mean((g*(s+n)-s)**2),m.wiener_risk(g,1,4))
        self.assertLess(m.wiener_risk(optimum,1,4),m.wiener_risk(.19,1,4));self.assertAlmostEqual(m.wiener_risk(optimum,1,4),.8)
    def test_correlated_noise_breaks_independent_risk_assumption(self):
        s=np.array([-1.,1]);n=-.5*s
        self.assertEqual(np.mean((2*(s+n)-s)**2),0);self.assertGreater(m.wiener_risk(2,1,.25),0)
    def test_band_targets_show_cancellation_and_silence(self):
        r=m.band_target([1],[-.5],[[1]]);self.assertEqual(r['raw'][0],2);self.assertEqual(r['clipped'][0],1)
        r=m.band_target([1,0],[0,0],[[1,1]]);self.assertFalse(r['defined'][0]);self.assertEqual(r['raw'][0],0)
    def test_band_partition_reproduces_total_energy(self):
        s=np.array([1+1j,2.,-1j]);w=np.array([[1,.5,0],[0,.5,1]])
        r=m.band_target(s,2*s,w);np.testing.assert_allclose(r['raw'],.5);self.assertTrue(r['defined'].all())
    def test_synthetic_improvement_and_noise_profile_mismatch(self):
        r=m.demo();self.assertAlmostEqual(r['before']['mse'],.08)
        for v in r['methods'].values():self.assertLess(v['score']['mse'],.001)
        self.assertGreater(r['stale_calibration']['mse'],.07)
    def test_metric_degeneracy_and_formula(self):
        self.assertEqual(m.mse_score([0,0],[1,1])['status'],'silent-reference');self.assertEqual(m.mse_score([1,1],[1,1])['status'],'exact')
        r=m.mse_score([1,-1],[.5,-.5]);self.assertAlmostEqual(r['snr_db'],10*np.log10(4));self.assertEqual(r['mse'],.25)
    def test_invalid_inputs_and_parameters(self):
        for x in [[],[True],[1j],[float('nan')],[9],['1']]:
            with self.assertRaises(ValueError):m.analyze(x)
        for n in [7,9,300,True]:
            with self.assertRaises(ValueError):m.analyze([1],n)
        for kwargs in [dict(mode='unknown'),dict(factor=-1),dict(floor=2),dict(decay=1),dict(factor=True)]:
            with self.assertRaises(ValueError):m.gains(np.ones((1,5)),{'magnitude':np.ones(5)},**kwargs)
        with self.assertRaises(ValueError):m.band_target([1],[1],[[.5]])
        with self.assertRaises(ValueError):m.wiener_risk(.5,0,0)
        with self.assertRaises(ValueError):m.mse_score([1],[1,2])



class ArticleExamples(unittest.TestCase):
 def test_displayed_computations(self):
  r=m.demo()
  if name=='enhancement':
   self.assertEqual(r['calibration_frames'],7);self.assertAlmostEqual(r['before']['mse'],.08);self.assertAlmostEqual(r['before']['snr_db'],3.5218251811,delta=5e-11)
   values={'magnitude':.0002449868510111392,'power':.0007291918602135405,'wiener':.0003821854148469517}
   for key,value in values.items():self.assertAlmostEqual(r['methods'][key]['score']['mse'],value,delta=1e-15)
   self.assertAlmostEqual(r['stale_calibration']['mse'],.07997579201210184,delta=1e-14)
  else:
   self.assertAlmostEqual(r['training']['first'],.065);self.assertAlmostEqual(r['training']['last'],.0014196147351307033,delta=1e-14)
   np.testing.assert_allclose([v['db'] for v in r['scores']],[22.925613499017725,20.28785141464999],atol=1e-10)
   self.assertEqual(r['temporal_swap']['whole_clip_mse'],1);self.assertEqual(r['temporal_swap']['independent_block_mse'],[0,0]);self.assertLess(r['mixture_residual'],1e-15)
 def test_exercise_answers_and_independent_checks(self):
  if name=='enhancement':
   r=m.demo();self.assertAlmostEqual(r['three_gains']['power'],math.sqrt(5)/3);self.assertAlmostEqual(r['three_gains']['wiener'],5/9)
   self.assertAlmostEqual(m.wiener_risk(.2,1,4),.8);b=m.band_target([1],[-.5],[[1]])
   self.assertEqual(b['raw'][0],2);self.assertEqual(float(b['clipped'][0]*(-.5)),-.5)
   x=np.sin(np.arange(37));a=m.analyze(x);np.testing.assert_allclose(m.synthesize(a,a['z']),x,atol=1e-15)
  else:
   a=np.array([1.,-1,1,-1]);b=np.array([1.,1,-1,-1]);self.assertAlmostEqual(m.sisdr(a,a+b)['db'],0);self.assertAlmostEqual(m.sisdr(a,(a+b)/2)['db'],0)
   self.assertEqual(m.sisdr(a,2*a)['status'],'exact-up-to-scale');self.assertIsNone(m.sisdr(a,2*a)['db'])
   z=m.oracle_masks([[1],[-1.5]]);np.testing.assert_allclose(z['phase'][:,0],[-2,3]);np.testing.assert_allclose(z['wiener'][:,0],[4/13,9/13])
   delta=np.array([.3,-.7,.2,-.1]);np.testing.assert_allclose((a+delta)+(b-delta),a+b)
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
            text=read(locale);self.assertEqual(text.count('<figure data-enhancement-separation-figure='),1)
            for suffix in ('','-mobile'):
                name=f'/examples/audio/{TOPIC}/{locale}{suffix}.svg';self.assertIn(name,text)
                svg=ET.parse(ROOT/'public'/name.lstrip('/')).getroot();self.assertEqual(svg.attrib['role'],'img')
                for tag in ('title','desc'):self.assertTrue(svg.find('{http://www.w3.org/2000/svg}'+tag).text)



if __name__=='__main__':unittest.main()
