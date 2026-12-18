"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='speaker-recognition';FORMULAS=8;CODE_LINES=130;name='speaker';KIND="concept"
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


class SpeakerChecks(unittest.TestCase):
    def test_uniform_statistics_by_hand(self):
        r=m.pooling([[1,0],[1,2],[3,0],[3,2]])
        np.testing.assert_allclose(r['mean'],[2,1]);np.testing.assert_allclose(r['variance'],[1,1]);np.testing.assert_allclose(r['std'],np.sqrt(1+1e-8))
    def test_channel_attention_normalizes_over_time(self):
        r=m.pooling([[0,0],[2,4]],[[0,np.log(3)],[np.log(3),0]])
        np.testing.assert_allclose(r['weights'],[[.25,.75],[.75,.25]]);np.testing.assert_allclose(r['mean'],[1.5,1])
    def test_pooling_is_permutation_invariant_for_supplied_frames(self):
        x=np.array([[1.,2],[3,1],[0,4]]);a=np.array([[0.,1],[2,0],[-1,2]]);order=[2,0,1]
        np.testing.assert_allclose(m.pooling(x,a)['pooled'],m.pooling(x[order],a[order])['pooled'])
    def test_pooling_frame_gradient_by_finite_difference(self):
        x=np.array([[1.,2],[3,1],[0,4]]);a=np.array([[0.,1],[2,0],[-1,2]]);u=np.array([.2,-.4,.3,.7]);g=m.pooling_vjp(x,a,u)['frames'];eps=1e-5
        for i in np.ndindex(x.shape):
            plus=x.copy();minus=x.copy();plus[i]+=eps;minus[i]-=eps
            fd=(u@m.pooling(plus,a)['pooled']-u@m.pooling(minus,a)['pooled'])/(2*eps)
            self.assertAlmostEqual(g[i],fd,delta=2e-10)
    def test_pooling_attention_gradient_by_finite_difference(self):
        x=np.array([[1.,2],[3,1],[0,4]]);a=np.array([[0.,1],[2,0],[-1,2]]);u=np.array([.2,-.4,.3,.7]);g=m.pooling_vjp(x,a,u)['attention'];eps=1e-5
        for i in np.ndindex(a.shape):
            plus=a.copy();minus=a.copy();plus[i]+=eps;minus[i]-=eps
            self.assertAlmostEqual(g[i],(u@m.pooling(x,plus)['pooled']-u@m.pooling(x,minus)['pooled'])/(2*eps),delta=2e-10)
        np.testing.assert_allclose(g.sum(axis=0),0,atol=1e-14)
    def test_constant_channel_has_explicit_stabilized_std(self):
        r=m.pooling([[2],[2]]);self.assertEqual(r['variance'][0],0);self.assertEqual(r['std'][0],1e-4)
        np.testing.assert_allclose(m.pooling_vjp([[2],[2]],[[0],[0]],[0,1])['frames'],0)
    def test_enrollment_is_mean_of_unit_embeddings(self):
        np.testing.assert_allclose(m.enroll([[2,0],[0,1]]),[1/np.sqrt(2)]*2)
        np.testing.assert_allclose(m.enroll([[20,0],[0,.1]]),m.enroll([[2,0],[0,1]]))
    def test_cancelled_or_zero_enrollment_is_rejected(self):
        for x in [[[1,0],[-1,0]],[[0,0]]]:
            with self.assertRaises(ValueError):m.enroll(x)
    def test_open_set_rejects_while_closed_set_must_choose(self):
        r=m.identify([[1,.2],[-1,-1]],[[1,0],[0,1]],threshold=.7)
        self.assertEqual(r['open_set'],[0,None]);self.assertEqual(r['closed_set'].tolist(),[0,0])
    def test_equal_threshold_accepts_and_ties_are_not_split(self):
        r=m.operating_curve([.5,.5],[True,False]);self.assertEqual(len(r['points']),2)
        self.assertEqual((r['points'][1]['miss'],r['points'][1]['false_alarm']),(0,1))
        self.assertEqual(r['eer']['rate'],.5);self.assertFalse(r['eer']['attainable']);self.assertEqual(r['eer']['mix'],.5)
    def test_eer_and_cost_choose_different_points(self):
        r=m.demo()['curve'];self.assertEqual(r['eer']['rate'],.25);self.assertTrue(r['eer']['attainable'])
        self.assertEqual(r['points'][r['min_dcf_index']]['threshold'],.9);self.assertAlmostEqual(r['min_dcf'],.75)
    def test_prior_is_not_empirical_target_fraction(self):
        a=m.demo()['curve'];b=m.demo()['balanced_curve'];self.assertNotEqual(a['min_dcf_index'],b['min_dcf_index'])
        self.assertEqual([(x['miss'],x['false_alarm']) for x in a['points']],[(x['miss'],x['false_alarm']) for x in b['points']])
    def test_perfect_and_inverted_ranking(self):
        self.assertEqual(m.operating_curve([1,0],[True,False])['eer']['rate'],0)
        self.assertEqual(m.operating_curve([0,1],[True,False])['eer']['rate'],1)
    def test_gaussian_shared_identity_score_by_hand(self):
        self.assertAlmostEqual(m.gaussian_llr([1],[1],[[1]],[[1]]),.5*np.log(4/3)+1/6)
        self.assertAlmostEqual(m.gaussian_llr([1],[-1],[[1]],[[1]]),.5*np.log(4/3)-.5)
    def test_gaussian_score_coordinate_transform(self):
        a=m.gaussian_llr([.2,-.4],[.1,.7],[[1,.2],[.2,2]],[[2,.1],[.1,1]])
        b=m.gaussian_llr([.4,-.8],[.2,1.4],[[4,.8],[.8,8]],[[8,.4],[.4,4]])
        self.assertAlmostEqual(a,b,places=13)
    def test_invalid_input_and_empty_class(self):
        for x in [[],[[1j]],[[float('nan')]],[[True]]]:
            with self.assertRaises(ValueError):m.pooling(x)
        for y in [[True,True],[0,1]]:
            with self.assertRaises(ValueError):m.operating_curve([0,1],y)
        with self.assertRaises(ValueError):m.operating_curve([1,0],[True,False],prior=1e-320,miss_cost=1e-320)
        with self.assertRaises(ValueError):m.gaussian_llr([1],[1],[[0]],[[1]])
        with self.assertRaises(ValueError):m.gaussian_llr([20],[20],[[1e-320]],[[1e-320]])
        with self.assertRaises(ValueError):m.identify([[1]],[[1]],threshold=True)



class ArticleExamples(unittest.TestCase):
 def test_displayed_computations(self):
  r=m.demo()
  if name=='speaker':
   np.testing.assert_allclose(r['uniform']['mean'],[2,1]);np.testing.assert_allclose(r['uniform']['variance'],[1,1])
   self.assertEqual(r['curve']['eer']['rate'],.25);self.assertEqual(r['curve']['points'][r['curve']['min_dcf_index']]['threshold'],.9);self.assertAlmostEqual(r['curve']['min_dcf'],.75)
   self.assertAlmostEqual(r['gaussian']['same'],.5*math.log(4/3)+1/6);self.assertAlmostEqual(r['gaussian']['opposite'],.5*math.log(4/3)-.5)
   self.assertEqual(r['identification']['open_set'],[0,1,None])
  elif name=='diarization':
   self.assertAlmostEqual(r['strict']['reference'],6);self.assertAlmostEqual(r['strict']['miss'],1.2);self.assertAlmostEqual(r['strict']['false_alarm'],.2);self.assertEqual(r['strict']['confusion'],0)
   self.assertAlmostEqual(r['strict']['der'],1.4/6);self.assertAlmostEqual(r['collar']['der'],.6/4.4);self.assertAlmostEqual(r['without_overlap']['der'],.1);self.assertEqual(r['clustering']['labels'],[0,0,1,1,2])
  else:
   self.assertEqual(r['segmentation']['spans'],[[1,6]]);self.assertEqual(r['segmentation']['events'][0]['detected_at'],8);self.assertFalse(r['segmentation']['events'][1]['kept']);self.assertEqual(r['padded'],[[0,7]])
   self.assertEqual(r['segmentation'],r['chunked']);self.assertAlmostEqual(r['energy_metrics']['miss_rate'],.5);self.assertAlmostEqual(r['energy_metrics']['false_alarm_rate'],.4)
 def test_exercise_arithmetic_and_edge_cases(self):
  if name=='speaker':
   np.testing.assert_allclose(m.enroll([[2,0],[0,1]]),np.array([1,1])/math.sqrt(2));self.assertFalse(np.allclose(m.enroll([[2,0],[0,1]]),np.array([2,1])/math.sqrt(5)))
   r=m.operating_curve([.5,.5],[True,False]);self.assertFalse(r['eer']['attainable']);self.assertEqual(r['eer']['rate'],.5);self.assertEqual(len(r['points']),2)
   self.assertEqual(m.identify([[-1,-1]],[[1,0],[0,1]])['open_set'],[None])
  elif name=='diarization':
   r=m.score([(0,2,'A'),(0,2,'B')],[(0,2,'x')],(0,2));self.assertEqual(r['reference'],4);self.assertEqual(r['miss'],2);self.assertEqual(r['der'],.5)
   r=m.score([(1,2,'A')],[(1.1,2,'x')],(0,3),collar=.2);self.assertAlmostEqual(r['reference'],.8);self.assertAlmostEqual(r['der'],0)
   r=m.score([],[(1,2,'x')],(0,6));self.assertIsNone(r['der']);self.assertEqual(r['false_alarm'],1)
  else:
   h=m.Hysteresis(min_speech=1,min_silence=1);h.feed([.6,.4,.3]);self.assertEqual(h.finish()['spans'],[[0,2]])
   self.assertAlmostEqual(6*.02,.12);self.assertAlmostEqual(8*.02,.16);self.assertAlmostEqual((8-6)*.02,.04)
   h=m.Hysteresis(min_speech=1,min_silence=2);h.feed([.7,.1]);self.assertEqual(h.finish()['spans'],[[0,2]])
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
            text=read(locale);self.assertEqual(text.count('<figure data-speaker-vad-figure='),1)
            for suffix in ('','-mobile'):
                name=f'/examples/audio/{TOPIC}/{locale}{suffix}.svg';self.assertIn(name,text)
                svg=ET.parse(ROOT/'public'/name.lstrip('/')).getroot();self.assertEqual(svg.attrib['role'],'img')
                for tag in ('title','desc'):self.assertTrue(svg.find('{http://www.w3.org/2000/svg}'+tag).text)



if __name__=='__main__':unittest.main()
