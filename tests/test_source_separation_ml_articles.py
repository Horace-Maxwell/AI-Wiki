"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='source-separation';FORMULAS=9;CODE_LINES=107;name='separation';KIND="concept"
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


class SeparationChecks(unittest.TestCase):
    def test_oracle_ratio_masks_and_psm_by_hand(self):
        r=m.oracle_masks([[1],[-1.5]])
        np.testing.assert_allclose(r['amplitude'][:,0],[.4,.6]);np.testing.assert_allclose(r['wiener'][:,0],[4/13,9/13]);np.testing.assert_allclose(r['phase'][:,0],[-2,3])
        np.testing.assert_allclose(r['phase']*r['mixture'],[[1],[-1.5]])
    def test_phase_mask_is_real_least_squares_projection(self):
        r=m.oracle_masks([[1+1j],[2-1j]]);g=r['phase'][0,0];y=r['mixture'][0];s=1+1j
        self.assertAlmostEqual(g,1/3);self.assertAlmostEqual(abs(g*y-s)**2,1)
        for other in [g-.1,g+.1]:self.assertGreater(abs(other*y-s)**2,abs(g*y-s)**2)
    def test_exact_cancellation_cannot_be_recovered_by_any_finite_mask(self):
        r=m.oracle_masks([[1],[-1]]);self.assertFalse(r['phase_defined'][0]);self.assertEqual(r['mixture'][0],0);np.testing.assert_array_equal(r['phase']*r['mixture'],[[0],[0]])
    def test_silent_oracle_bins_have_explicit_equal_shares(self):
        r=m.oracle_masks(np.zeros((3,2)));np.testing.assert_allclose(r['amplitude'],1/3);np.testing.assert_allclose(r['wiener'],1/3);self.assertFalse(r['phase_defined'].any())
    def test_assignment_global_minimum_and_tie_policy(self):
        r=m.best_assignment([[4,0,3],[0,5,4],[7,2,0]]);self.assertEqual(r['assignment'],[1,0,2]);self.assertEqual(r['loss'],0)
        self.assertEqual(m.best_assignment(np.ones((3,3)))['assignment'],[0,1,2])
    def test_output_and_reference_permutations_preserve_pit(self):
        rng=np.random.default_rng(1);s=rng.normal(size=(3,15));e=s+.2*rng.normal(size=s.shape);base=m.pit_mse(e,s)['loss']
        for order in [[2,0,1],[1,0,2]]:self.assertAlmostEqual(m.pit_mse(e[order],s)['loss'],base);self.assertAlmostEqual(m.pit_mse(e,s[order])['loss'],base)
    def test_time_swapping_is_hidden_by_independent_block_matching(self):
        r=m.demo()['temporal_swap'];self.assertEqual(r['whole_clip_mse'],1);self.assertEqual(r['independent_block_mse'],[0,0])
    def test_sisdr_scale_and_polarity_invariance(self):
        s=np.array([1.,-1,1,-1]);noise=np.array([1.,1,-1,-1]);a=m.sisdr(s,s+.5*noise)
        self.assertAlmostEqual(a['db'],10*np.log10(4));self.assertAlmostEqual(a['orthogonality'],0)
        for scale in [.2,2,-2]:self.assertAlmostEqual(m.sisdr(s,scale*(s+.5*noise))['db'],a['db'])
    def test_centering_policy_is_explicit(self):
        s=np.array([1.,-1,1,-1]);e=s+2
        self.assertEqual(m.sisdr(s,e)['status'],'exact-up-to-scale');self.assertAlmostEqual(m.sisdr(s,e,False)['db'],10*np.log10(1/4))
    def test_sisdr_degenerate_states_are_not_invented_finite_scores(self):
        s=[1,-1,1,-1]
        for reference,estimate,status in [([0]*4,s,'silent-reference'),(s,[0]*4,'silent-estimate'),(s,[1,1,-1,-1],'orthogonal'),(s,[2,-2,2,-2],'exact-up-to-scale')]:
            r=m.sisdr(reference,estimate);self.assertEqual(r['status'],status);self.assertIsNone(r['db'])
    def test_mask_sum_and_waveform_mixture_consistency(self):
        x=np.sin(np.arange(65));w=np.arange(12.).reshape(3,4)/10;r=m.mask_model(x,w)
        np.testing.assert_allclose(r['masks'].sum(axis=0),1,atol=2e-16);np.testing.assert_allclose(r['waves'].sum(axis=0),x,atol=1e-15)
    def test_parseval_loss_matches_actual_time_mse_even_and_odd(self):
        rng=np.random.default_rng(9)
        for length in [15,16,127,128]:
            s=rng.normal(size=(2,length))*.2;x=s.sum(axis=0);w=rng.normal(size=(2,4))*.1;r=m.objective(x,s,w)
            self.assertAlmostEqual(r['loss'],m.pit_mse(r['model']['waves'],s)['loss'],places=14)
    def test_pit_weight_gradient_by_finite_differences_away_from_ties(self):
        t=np.arange(31);s=np.array([np.sin(2*np.pi*3*t/31),.5*np.sin(2*np.pi*10*t/31)]);x=s.sum(axis=0);w=np.array([[.2,.5,-.1,.3],[-.2,-.3,.2,-.1]]);r=m.objective(x,s,w)
        for index in np.ndindex(w.shape):
            plus=w.copy();minus=w.copy();plus[index]+=1e-6;minus[index]-=1e-6
            rp=m.objective(x,s,plus);rm=m.objective(x,s,minus);self.assertEqual(rp['assignment'],rm['assignment'])
            self.assertAlmostEqual((rp['loss']-rm['loss'])/2e-6,r['gradient'][index],delta=2e-10)
    def test_actual_training_reduces_fixed_mixture_loss(self):
        r=m.demo();self.assertAlmostEqual(r['training']['first'],.065);self.assertLess(r['training']['last'],.002)
        self.assertTrue(np.all(np.diff(r['training']['history'])<0));self.assertAlmostEqual(r['swapped_output_mse'],r['training']['last']);self.assertLess(r['mixture_residual'],1e-15)
    def test_zero_step_training_and_finite_large_weights(self):
        s=np.array([[1,-1,1,-1],[1,1,-1,-1]])*.1;r=m.fit(s.sum(axis=0),s,steps=0);self.assertEqual(len(r['history']),1);self.assertTrue(np.isfinite(r['waves']).all())
        a=m.mask_model(s.sum(axis=0),[[64,64,64,64],[-64,-64,-64,-64]]);self.assertTrue(np.isfinite(a['masks']).all())
    def test_invalid_shapes_and_nonfinite_inputs(self):
        for x in [[],[1,2,3],[1j]*4,[True]*4,[float('nan')]*4,[9]*4]:
            with self.assertRaises(ValueError):m.real(x,1)
        for c in [[[1]],[[1,2,3],[4,5,6]],[[0,float('inf')],[0,1]]]:
            with self.assertRaises(ValueError):m.best_assignment(c)
        with self.assertRaises(ValueError):m.oracle_masks([[1],[float('nan')]])
        with self.assertRaises(ValueError):m.sisdr([1]*4,[1]*5)
        with self.assertRaises(ValueError):m.fit([1]*4,[[1]*4,[0]*4],rate=float('nan'))
        with self.assertRaises(ValueError):m.mask_model([1]*4,np.ones((2,3)))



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
