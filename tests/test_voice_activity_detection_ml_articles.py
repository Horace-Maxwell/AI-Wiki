"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='voice-activity-detection';FORMULAS=8;CODE_LINES=117;name='vad';KIND="concept"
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


class VADChecks(unittest.TestCase):
    def test_energy_and_partial_frame_by_hand(self):
        r=m.frame_features(np.r_[np.ones(160)*.5,np.ones(40)*.25],frame_ms=10)
        self.assertEqual(r['valid_samples'],[160,40]);np.testing.assert_allclose(r['energy'],[.25,.0625])
        self.assertAlmostEqual(r['db'][0],10*np.log10(.25))
    def test_gain_changes_power_in_db(self):
        a=m.frame_features(np.ones(160)*.1,frame_ms=10);b=m.frame_features(np.ones(160)*.2,frame_ms=10)
        self.assertAlmostEqual(b['db'][0]-a['db'][0],20*np.log10(2))
    def test_silence_floor_and_one_sample_crossing(self):
        r=m.frame_features([0]);self.assertEqual(r['db'],[-120]);self.assertEqual(r['zero_crossing'],[0])
    def test_zero_crossing_uses_sign_change_not_semantic_speech(self):
        r=m.frame_features([1,-1,1,-1]);self.assertEqual(r['zero_crossing'],[1]);self.assertEqual(r['energy'],[1])
        self.assertEqual(m.frame_features([1,1,1,1])['energy'],[1])
    def test_energy_equality_is_accepted(self):
        self.assertEqual(m.energy_mask(dict(db=[-30.,-30.1]),-30),[True,False])
    def test_hysteresis_on_and_off_equalities(self):
        s=m.Hysteresis(min_speech=1,min_silence=1);s.feed([.6,.4,.3]);r=s.finish()
        self.assertEqual(r['spans'],[[0,2]]);self.assertEqual(r['events'][0]['detected_at'],3)
    def test_intermediate_probability_resets_consecutive_low_run(self):
        s=m.Hysteresis(min_speech=1,min_silence=2);s.feed([.7,.2,.5,.2,.2]);r=s.finish()
        self.assertEqual(r['spans'],[[0,3]]);self.assertEqual(r['events'][0]['detected_at'],5)
    def test_short_speech_is_discarded_at_confirmed_end(self):
        s=m.Hysteresis(min_speech=2,min_silence=1);s.feed([.7,.1]);r=s.finish()
        self.assertEqual(r['spans'],[]);self.assertFalse(r['events'][0]['kept'])
    def test_minimum_duration_equality_is_kept(self):
        s=m.Hysteresis(min_speech=2,min_silence=1);s.feed([.7,.8,.1]);self.assertEqual(s.finish()['spans'],[[0,2]])
    def test_eof_flush_keeps_unconfirmed_short_low_run(self):
        s=m.Hysteresis(min_speech=1,min_silence=2);s.feed([.7,.1]);self.assertEqual(s.finish()['spans'],[[0,2]])
    def test_stream_chunking_does_not_change_result(self):
        p=m.demo()['probabilities'];whole=m.Hysteresis();whole.feed(p);expected=whole.finish()
        for split in range(len(p)+1):
            s=m.Hysteresis();s.feed(p[:split]);s.feed(p[split:]);self.assertEqual(s.finish(),expected)
    def test_finish_is_idempotent_and_reset_is_required(self):
        s=m.Hysteresis();s.feed([.7,.8]);a=s.finish();self.assertEqual(s.finish(),a)
        with self.assertRaises(ValueError):s.feed([.7])
        s.reset();s.feed([.1]);self.assertEqual(s.finish()['spans'],[])
    def test_padding_clips_and_merges(self):
        self.assertEqual(m.padding([[0,2],[4,6]],7,pad=1),[[0,7]])
        self.assertEqual(m.padding([],0),[])
    def test_duration_weighted_errors_by_hand(self):
        r=m.frame_metrics([True,False],[False,True],[.1,.2])
        self.assertEqual(r['miss'],.1);self.assertEqual(r['false_alarm'],.2);self.assertEqual(r['miss_rate'],1);self.assertEqual(r['false_alarm_rate'],1)
        a=m.demo()['energy_metrics'];self.assertAlmostEqual(a['miss_rate'],.5);self.assertAlmostEqual(a['false_alarm_rate'],.4)
    def test_absent_classes_have_undefined_rates(self):
        r=m.frame_metrics([False],[False],[.02]);self.assertIsNone(r['miss_rate']);self.assertIsNone(r['precision']);self.assertEqual(r['false_alarm_rate'],0)
    def test_invalid_input_and_probability_transaction(self):
        for x in [[],[1.1],[True],[float('nan')]]:
            with self.assertRaises(ValueError):m.frame_features(x)
        with self.assertRaises(ValueError):m.Hysteresis(on=.3,off=.4)
        s=m.Hysteresis()
        with self.assertRaises(ValueError):s.feed([.7,2.])
        self.assertEqual(s.index,0)
        with self.assertRaises(ValueError):m.frame_metrics([0,1],[True,False],[.1,.1])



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
