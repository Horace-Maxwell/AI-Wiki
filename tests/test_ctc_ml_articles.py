"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='ctc';FORMULAS=6;CODE_LINES=75;name='ctc';KIND="concept"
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

class CTCChecks(unittest.TestCase):
 def test_merge_before_removing_blank(self):self.assertEqual(m.collapse([1,1]),(1,));self.assertEqual(m.collapse([1,0,1]),(1,1));self.assertEqual(m.collapse([0,0,1,1,0,2,2]),(1,2))
 def test_two_frame_probability_by_hand(self):self.assertAlmostEqual(np.exp(m.infer(np.log([[.4,.6],[.4,.6]]),[1])['log_probability']),.84)
 def test_distinct_two_labels_have_five_three_frame_paths(self):self.assertAlmostEqual(np.exp(m.infer(np.zeros((3,3)),[1,2])['log_probability']),5/27)
 def test_repeated_labels_need_extra_blank_frames(self):
  r=m.infer(np.zeros((2,2)),[1,1]);self.assertFalse(r['possible']);self.assertIsNone(r['loss']);self.assertIsNone(r['gradient']);self.assertEqual(r['minimum_frames'],3);self.assertAlmostEqual(np.exp(m.infer(np.zeros((3,2)),[1,1])['log_probability']),1/8)
 def test_empty_and_zero_frame_boundaries(self):
  self.assertAlmostEqual(m.infer(np.zeros((2,2)),[])['loss'],np.log(4));self.assertEqual(m.infer(np.zeros((0,2)),[])['loss'],0);self.assertIsNone(m.infer(np.zeros((0,2)),[1])['gradient'])
 def test_dynamic_program_matches_every_enumerated_output(self):
  x=np.array([[.2,-.3,.1],[-.1,.4,0],[.1,-.2,.5]]);e=m.enumerate_outputs(x);self.assertAlmostEqual(e['total'],1)
  for row in e['distribution']:self.assertAlmostEqual(np.exp(m.infer(x,row['labels'])['log_probability']),row['probability'])
 def test_greedy_path_is_not_label_mode(self):
  r=m.demo()['enumeration'];self.assertEqual(r['best_path_labels'],[]);self.assertEqual(r['mode']['labels'],[1]);self.assertAlmostEqual(r['mode']['probability'],.4025);self.assertAlmostEqual(r['best_path_probability'],.16)
 def test_posterior_and_gradient_normalization(self):
  r=m.infer(np.zeros((4,3)),[1,2]);np.testing.assert_allclose(np.sum(r['posterior'],axis=1),1,atol=1e-14);np.testing.assert_allclose(np.sum(r['gradient'],axis=1),0,atol=1e-14)
 def test_gradient_by_central_difference(self):
  x=np.array([[.1,-.2,.3],[.2,.3,-.1],[-.3,.2,.1]]);g=np.array(m.infer(x,[1,2])['gradient']);eps=1e-5
  for index in np.ndindex(x.shape):
   plus=x.copy();minus=x.copy();plus[index]+=eps;minus[index]-=eps;self.assertAlmostEqual(g[index],(m.infer(plus,[1,2])['loss']-m.infer(minus,[1,2])['loss'])/(2*eps),delta=5e-10)
 def test_direct_logit_training_decreases_loss(self):self.assertTrue((np.diff(m.demo()['training_losses'])<0).all())
 def test_log_space_retains_very_small_target_mass(self):
  x=np.full((8,4),-50.);x[:,3]=50.;r=m.infer(x,[1,2,1,2,1,2]);self.assertTrue(r['possible']);self.assertGreater(r['loss'],745);self.assertTrue(np.isfinite(r['gradient']).all());np.testing.assert_allclose(np.sum(r['posterior'],axis=1),1,atol=1e-11)
 def test_invalid_logits_and_blank_targets(self):
  for x,y in [(np.zeros((9,2)),[]),(np.zeros((2,1)),[]),(np.zeros((2,2)),[0]),(np.zeros((2,2)),[True]),(np.full((2,2),np.nan),[]),(np.zeros((2,2),complex),[])]:
   with self.assertRaises(ValueError):m.infer(x,y)

class ArticleExamples(unittest.TestCase):

    def test_displayed_computations(self):
        r = m.demo()
        self.assertEqual(r['enumeration']['best_path_labels'], [])
        self.assertAlmostEqual(r['enumeration']['best_path_probability'], 0.16)
        self.assertAlmostEqual(math.exp(r['inference']['log_probability']), 0.4025)
        self.assertAlmostEqual(r['training_losses'][0], 0.9100601821, delta=5e-11)
        self.assertAlmostEqual(r['training_losses'][-1], 0.5118689252, delta=5e-11)
        self.assertFalse(r['repeated']['too_short']['possible'])
        self.assertAlmostEqual(math.exp(r['repeated']['minimal']['log_probability']), 1 / 8)

    def test_exercise_arithmetic_and_edge_cases(self):
        self.assertEqual(m.collapse([1, 1]), (1,))
        self.assertEqual(m.collapse([1, 0, 1]), (1, 1))
        self.assertAlmostEqual(math.exp(m.infer(np.log([[0.4, 0.6], [0.4, 0.6]]), [1])['log_probability']), 0.84)
        bad = m.infer(np.zeros((2, 2)), [1, 1])
        self.assertFalse(bad['possible'])
        self.assertIsNone(bad['loss'])
        self.assertEqual(bad['minimum_frames'], 3)
        self.assertEqual(m.infer(np.zeros((0, 2)), [])['loss'], 0)

def citation_spacing(text):
    prefix=re.match(r'^---\n.*?\n---\n',text,re.S)
    parts=re.split(r'(```.*?```)',text[prefix.end():],flags=re.S)
    return prefix[0]+''.join(p if i%2 else re.sub(r'(?<=[.!?])(?=\[[^\]\n]+\]\[[^\]\n]+\])',' ',p) for i,p in enumerate(parts))
CORRECTION=ROOT/'editorial/corrections/011h-citation-spacing'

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
        self.assertEqual((FOLDER/Path(__file__).name).read_bytes(),(CORRECTION/'before/tests'/Path(__file__).name).read_bytes())
        correction=json.loads((CORRECTION/'record.json').read_text())
        for file in [ROOT/f'src/content/articles/en/{TOPIC}.mdx',Path(__file__)]:
            self.assertEqual(hashlib.sha256(later_animation.frozen_bytes(file,TOPIC)).hexdigest(),correction['files'][str(file.relative_to(ROOT))]['after'])
        review=json.loads((ROOT/'src/data/reviews.json').read_text())[TOPIC]
        self.assertEqual(review['kind'],'ai-technical-check')
        self.assertEqual({s['source'] for s in review['sourceChecks']},set(front(read('en'))['sources']))
        for locale in ('en','zh'):
            self.assertEqual(citation_spacing((FOLDER/f'{locale}.mdx').read_text()) if locale=='en' else (FOLDER/f'{locale}.mdx').read_text(),read(locale))
            self.assertEqual(review['files'][locale],hashlib.sha256(full(locale).encode()).hexdigest())
        self.assertEqual(len(review['dependencies']),5)
        for name,digest in review['dependencies'].items():self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),digest,name)
    def test_responsive_figures_use_the_actual_program(self):
        import xml.etree.ElementTree as ET
        folder=ROOT/'public/examples/audio'/TOPIC;data=json.loads((folder/'data.json').read_text())
        self.assertEqual(data['programSHA256'],hashlib.sha256(program(read('en')).encode()).hexdigest())
        equivalent(self,data['result'],m.demo())
        for locale in ('en','zh'):
            text=read(locale);self.assertEqual(text.count('<figure data-speech-recognition-figure='),1)
            for suffix in ('','-mobile'):
                name=f'/examples/audio/{TOPIC}/{locale}{suffix}.svg';self.assertIn(name,text)
                svg=ET.parse(ROOT/'public'/name.lstrip('/')).getroot();self.assertEqual(svg.attrib['role'],'img')
                for tag in ('title','desc'):self.assertTrue(svg.find('{http://www.w3.org/2000/svg}'+tag).text)



if __name__=='__main__':unittest.main()
