"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='computational-pragmatics';FORMULAS=6;CODE_LINES=50;name='pragmatics';KIND="concept"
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
import numpy as np
import unittest
import numpy as np

class PragmaticTests(unittest.TestCase):
    def test_literal_bayes_by_hand(self):
        d=m.demo()['base'];np.testing.assert_allclose(d['literal'][0],[.5,.5,0]);self.assertAlmostEqual(d['evidence'][0],5/18)
    def test_speaker_specificity_by_hand(self):
        s=np.array(m.demo()['base']['speaker']);np.testing.assert_allclose(s[:,0],[1/3,2/3,0,0]);np.testing.assert_allclose(s[:,1],[.5,0,.5,0])
    def test_pragmatic_listener_by_hand(self):np.testing.assert_allclose(m.demo()['base']['listener'][0],[2/5,3/5,0])
    def test_probability_axes_and_false_meanings(self):
        d=m.demo();r=d['base'];truth=np.array(d['meaning'],bool)
        for key,axis in [('literal',1),('speaker',0),('listener',1)]:
            a=np.array(r[key]);np.testing.assert_allclose(a.sum(axis=axis),1);self.assertTrue((a[~truth]==0).all())
        self.assertAlmostEqual(sum(r['evidence']),1)
    def test_zero_alpha_is_truth_preserving_limit(self):
        r=m.infer([[1,1],[1,0]],alpha=0);np.testing.assert_allclose(r['speaker'],[[.5,1],[.5,0]])
    def test_strong_speaker_changes_implicature(self):self.assertAlmostEqual(m.demo()['strong']['listener'][0][1],33/35)
    def test_cost_can_reverse_the_preference(self):
        d=m.demo();self.assertGreater(d['base']['listener'][0][1],.5);self.assertLess(d['costly_square']['listener'][0][1],.5)
        self.assertAlmostEqual(m.infer(d['meaning'],costs=[0,np.log(2),0,0])['listener'][0][1],.5)
    def test_common_cost_shift_cancels(self):
        d=m.demo();a=m.infer(d['meaning'],costs=[1,2,3,4]);b=m.infer(d['meaning'],costs=[2,3,4,5]);np.testing.assert_allclose(a['speaker'],b['speaker'])
    def test_prior_and_alternatives_matter(self):
        d=m.demo();np.testing.assert_allclose(d['only_red']['listener'],[[.5,.5]]);self.assertGreater(d['biased']['listener'][0][0],.5)
    def test_empty_meaning_reports_impossible(self):
        d=m.infer([[1,1],[0,0]]);self.assertEqual(d['status'][1],'impossible_utterance');self.assertEqual(d['listener'][1],[0,0])
    def test_extreme_admitted_parameters_remain_finite(self):
        d=m.infer([[1,1],[1,0]],prior=[1e-9,1-1e-9],costs=[20,0],alpha=10)
        self.assertTrue(np.isfinite(d['listener']).all());self.assertTrue(all(x=='ok' for x in d['status']))
    def test_invalid_inputs(self):
        cases=[dict(meaning=[[1,0]]),dict(meaning=[[2]]),dict(meaning=[1,1]),dict(meaning=[[1]],prior=[0]),dict(meaning=[[1]],prior=[.5]),dict(meaning=[[1]],costs=[-1]),dict(meaning=[[1]],costs=[21]),dict(meaning=[[1]],alpha=True),dict(meaning=[[1]],alpha=11),dict(meaning=[[1]],alpha=float('nan'))]
        for case in cases:
            with self.assertRaises(ValueError):m.infer(**case)

class ArticleExamples(unittest.TestCase):
 def test_displayed_computations(self):
  r=m.demo()
  if name=='chinese':
   self.assertAlmostEqual(r['scores']['word']['f1'],2/5);self.assertAlmostEqual(r['scores']['boundary']['f1'],2/3)
   self.assertAlmostEqual(r['coarse']['expected_selected'],1.05);self.assertAlmostEqual(r['coarse']['expected_expanded'],3.0696);self.assertAlmostEqual(r['fine']['expected_expanded'],2.267625)
   self.assertEqual(r['single_seed']['coarse'],[3,4,5,6]);self.assertEqual(r['single_seed']['fine'],[3,4]);self.assertEqual(r['code_points']['python_length'],3);self.assertEqual(r['code_points']['utf16_units'],4)
  elif name=='language_evaluation':
   self.assertAlmostEqual(r['negation']['score']['score'],.775790,delta=5e-7)
   self.assertAlmostEqual(r['paired']['mean'],1/15);self.assertEqual(r['paired']['resamples'],4);np.testing.assert_allclose(r['paired']['interval95'],[-1,.6])
   self.assertEqual(r['settings'][0]['score'],0);self.assertEqual(r['settings'][1]['score'],1);self.assertAlmostEqual(r['settings'][2]['score'],5/11)
  else:
   np.testing.assert_allclose(r['base']['literal'][0],[.5,.5,0]);np.testing.assert_allclose(r['base']['listener'][0],[.4,.6,0]);self.assertAlmostEqual(r['costly_square']['listener'][0][1],.388505,delta=5e-7)
   self.assertAlmostEqual(r['biased']['listener'][0][0],.953930,delta=5e-7);np.testing.assert_allclose(r['only_red']['listener'],[[.5,.5]]);self.assertAlmostEqual(r['strong']['listener'][0][1],33/35)
 def test_exercise_arithmetic_and_edge_cases(self):
  if name=='chinese':
   from itertools import product
   p=.15;mean=second=0.
   for a,b in product((0,1),repeat=2):
    w=p**(a+b)*(1-p)**(2-a-b);k=3*a+4*b;mean+=w*k;second+=w*k*k
   self.assertAlmostEqual(mean,1.05);self.assertAlmostEqual(second-mean*mean,3.1875);self.assertAlmostEqual(7*p*(1-p),.8925)
   self.assertEqual(m.masking('甲乙',['甲乙'],0)['expected_partial_words'],0);self.assertEqual(m.masking('甲乙',['甲乙'],1)['expected_partial_words'],0)
  elif name=='language_evaluation':
   r=m.demo();a=r['aggregation'];self.assertEqual(a['A']['macro'],.5);self.assertAlmostEqual(a['B']['macro'],.7);self.assertAlmostEqual(a['A']['score'],10/12);self.assertAlmostEqual(a['B']['score'],6/12)
   self.assertEqual(r['identical']['interval95'],[0,0]);self.assertEqual(r['identical']['positive_fraction'],0)
  else:
   d=m.demo();self.assertAlmostEqual((1/3)*(1/3)+(1/2)*(1/3),5/18);self.assertAlmostEqual((1/6)/(5/18),3/5)
   a=m.infer(d['meaning']);b=m.infer(d['meaning'],costs=[1,1,1,1]);np.testing.assert_allclose(a['speaker'],b['speaker'])
   self.assertAlmostEqual(m.infer(d['meaning'],costs=[0,math.log(2),0,0])['listener'][0][1],.5)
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
            text=read(locale);self.assertEqual(text.count('<figure data-language-finale-figure='),1)
            for suffix in ('','-mobile'):
                name=f'/examples/nlp/{TOPIC}/{locale}{suffix}.svg';self.assertIn(name,text)
                svg=ET.parse(ROOT/'public'/name.lstrip('/')).getroot();self.assertEqual(svg.attrib['role'],'img')
                for tag in ('title','desc'):self.assertTrue(svg.find('{http://www.w3.org/2000/svg}'+tag).text)



if __name__=='__main__':unittest.main()
