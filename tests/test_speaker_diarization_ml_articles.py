"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='speaker-diarization';FORMULAS=6;CODE_LINES=108;name='diarization';KIND="concept"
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


class DiarizationChecks(unittest.TestCase):
    def test_hand_computed_error_components(self):
        r=m.demo()['strict'];self.assertAlmostEqual(r['reference'],6);self.assertAlmostEqual(r['miss'],1.2)
        self.assertAlmostEqual(r['false_alarm'],.2);self.assertEqual(r['confusion'],0);self.assertAlmostEqual(r['der'],1.4/6)
    def test_overlap_uses_speaker_time_not_clock_time(self):
        r=m.score([(0,2,'A'),(0,2,'B')],[(0,2,'x')],(0,2))
        self.assertEqual(r['reference'],4);self.assertEqual(r['evaluated_time'],2);self.assertEqual(r['miss'],2);self.assertEqual(r['der'],.5)
    def test_global_permutation_preserves_error(self):
        r=m.demo()
        for key in ['der','reference','correct','miss','false_alarm','confusion']:self.assertAlmostEqual(r['strict'][key],r['renamed'][key])
    def test_perfect_arbitrary_labels_are_not_confusion(self):
        r=m.score([(0,1,'A'),(1,2,'B')],[(0,1,'z'),(1,2,'x')],(0,2))
        self.assertEqual(r['der'],0);self.assertEqual(r['mapping'],dict(x='B',z='A'))
    def test_mapping_cannot_change_at_each_frame(self):
        r=m.score([(0,1,'A'),(1,2,'B')],[(0,2,'x')],(0,2))
        self.assertEqual(r['confusion'],1);self.assertEqual(r['der'],.5)
    def test_uem_is_applied_before_mapping(self):
        r=[(0,1,'A'),(1,4,'B')];h=[(0,4,'x')]
        self.assertEqual(m.score(r,h,(0,1))['mapping']['x'],'A');self.assertEqual(m.score(r,h,(0,4))['mapping']['x'],'B')
    def test_collar_is_full_width_not_radius(self):
        r=m.score([(1,2,'A')],[(1.1,2,'x')],(0,3),collar=.2)
        self.assertAlmostEqual(r['reference'],.8);self.assertAlmostEqual(r['miss'],0);self.assertAlmostEqual(r['der'],0)
    def test_collar_and_overlap_demo_results(self):
        r=m.demo();self.assertAlmostEqual(r['collar']['reference'],4.4);self.assertAlmostEqual(r['collar']['miss'],.6)
        self.assertAlmostEqual(r['collar']['der'],.6/4.4);self.assertAlmostEqual(r['without_overlap']['der'],.1)
    def test_zero_reference_retains_errors_but_rate_undefined(self):
        a=m.score([],[(1,2,'x')],(0,3));self.assertIsNone(a['der']);self.assertEqual(a['false_alarm'],1)
        b=m.score([],[],(0,3));self.assertIsNone(b['der']);self.assertEqual(b['error_time'],0)
    def test_false_alarm_can_make_der_exceed_one(self):
        r=m.score([(0,1,'A')],[(0,3,'x'),(0,3,'y')],(0,3));self.assertEqual(r['false_alarm'],5);self.assertEqual(r['der'],5)
    def test_adjacent_half_open_segments_have_no_overlap(self):
        r=m.score([(0,1,'A'),(1,2,'B')],[(0,1,'x'),(1,2,'y')],(0,2),skip_overlap=True)
        self.assertEqual(r['reference'],2);self.assertEqual(r['der'],0)
    def test_duplicate_same_speaker_tracks_are_rejected(self):
        with self.assertRaises(ValueError):m.score([(0,2,'A'),(1,3,'A')],[],(0,3))
    def test_average_linkage_groups_known_directions(self):
        r=m.demo()['clustering'];self.assertEqual(r['labels'],[0,0,1,1,2]);self.assertEqual(len(r['merges']),2)
        self.assertAlmostEqual(r['merges'][0]['distance'],1-.99/1.01)
    def test_cluster_threshold_and_positive_scaling(self):
        x=np.array([[1.,0],[1.,.1],[0,1]])
        self.assertEqual(m.agglomerate(x)['labels'],m.agglomerate(x*np.array([2,3,4])[:,None])['labels'])
        self.assertEqual(m.agglomerate(x,threshold=2)['labels'],[0,0,0]);self.assertEqual(m.agglomerate([[1,0],[1,0]],threshold=0)['labels'],[0,0])
    def test_scoring_is_invariant_to_joint_time_translation(self):
        r=m.demo();a=r['strict'];b=m.score([(s+1,e+1,l) for s,e,l in r['reference']],[(s+1,e+1,l) for s,e,l in r['hypothesis']],(1,7))
        for key in ['der','correct','reference','miss','false_alarm']:self.assertAlmostEqual(a[key],b[key])
    def test_invalid_boundaries_shapes_and_flags(self):
        for rows in [[(1,1,'A')],[(True,2,'A')],[(0,float('inf'),'A')]]:
            with self.assertRaises(ValueError):m.score(rows,[])
        with self.assertRaises(ValueError):m.score([],[],skip_overlap=1)
        with self.assertRaises(ValueError):m.agglomerate([[0,0]])
        with self.assertRaises(ValueError):m.agglomerate([[True,False]])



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
