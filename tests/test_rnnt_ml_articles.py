"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='rnnt';FORMULAS=6;CODE_LINES=67;name='rnnt';KIND="concept"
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
import unittest,math
import numpy as np

class RNNTChecks(unittest.TestCase):
 def test_uniform_target_probability_and_terminal_blank(self):
  r=m.infer(np.zeros((2,3,3)),[1,1]);self.assertAlmostEqual(r['probability'],3/81);self.assertEqual(m.enumerate_alignments(np.zeros((2,3,3)),[1,1])['count'],3)
 def test_multiple_repeated_labels_can_share_one_frame(self):
  e=m.enumerate_alignments(np.zeros((1,4,2)),[1,1,1]);self.assertEqual(e['count'],1);self.assertEqual([s[2] for s in e['alignments'][0]['steps']],[1,1,1,0]);self.assertAlmostEqual(e['probability'],1/16)
 def test_empty_target_is_all_blanks(self):self.assertAlmostEqual(m.infer(np.zeros((2,1,2)),[])['probability'],.25)
 def test_alignment_count_is_stars_and_bars(self):
  for T in range(1,5):
   for U in range(4):self.assertEqual(m.enumerate_alignments(np.zeros((T,U+1,2)),[1]*U)['count'],math.comb(T+U-1,U))
 def test_dynamic_program_matches_enumeration(self):
  d=m.demo();self.assertAlmostEqual(d['inference']['log_probability'],d['enumeration']['log_probability']);self.assertAlmostEqual(d['inference']['log_probability'],d['inference']['backward_start'])
 def test_edge_posteriors_count_labels_and_consumed_frames(self):
  r=m.demo()['inference'];self.assertAlmostEqual(np.sum(r['blank_posterior']),2);self.assertAlmostEqual(np.sum(r['label_posterior']),2);self.assertAlmostEqual(np.sum(r['state_visits']),4);self.assertLessEqual(np.max(r['state_visits']),1+1e-14);np.testing.assert_allclose(np.array(r['blank_posterior'])[-1,:-1],0,atol=1e-14)
 def test_posteriors_match_enumerated_edge_counts(self):
  d=m.demo();b=np.zeros((2,3));y=b.copy();z=d['enumeration']['log_probability']
  for path in d['enumeration']['alignments']:
   for t,u,k in path['steps']:(b if k==0 else y)[t,u]+=np.exp(path['log_probability']-z)
  np.testing.assert_allclose(b,d['inference']['blank_posterior'],atol=1e-14);np.testing.assert_allclose(y,d['inference']['label_posterior'],atol=1e-14)
 def test_gradient_by_central_difference(self):
  x=np.array(m.demo()['logits']);g=np.array(m.infer(x,[1,1])['gradient']);eps=1e-5
  for i in np.ndindex(x.shape):
   a=x.copy();b=x.copy();a[i]+=eps;b[i]-=eps;self.assertAlmostEqual(g[i],(m.infer(a,[1,1])['loss']-m.infer(b,[1,1])['loss'])/(2*eps),delta=6e-10)
  np.testing.assert_allclose(g.sum(axis=2),0,atol=2e-14)
 def test_additive_joiner_gradient_sums_over_other_axis(self):
  a=np.array([[.2,.1],[-.1,.3]]);p=np.array([[.1,-.1],[.3,.1]]);g=np.array(m.infer(m.additive_joiner(a,p),[1])['gradient']);eps=1e-5
  plus=a.copy();minus=a.copy();plus[0,0]+=eps;minus[0,0]-=eps;estimate=(m.infer(m.additive_joiner(plus,p),[1])['loss']-m.infer(m.additive_joiner(minus,p),[1])['loss'])/(2*eps);self.assertAlmostEqual(g.sum(axis=1)[0,0],estimate,delta=5e-10)
 def test_output_prefix_changes_joiner_distribution(self):
  x=m.additive_joiner([[0,0]],[[0,0],[-1,1]]);lp,_=m.inputs(x,[1]);self.assertNotEqual(lp[0,0,1],lp[0,1,1]);self.assertTrue((np.diff(m.demo()['training_losses'])<0).all())
 def test_extreme_logits_stay_finite_in_log_space(self):
  x=np.full((6,6,4),-50.);x[:,:,3]=50;r=m.infer(x,[1]*5);self.assertGreater(r['loss'],1000);self.assertTrue(np.isfinite(r['gradient']).all());self.assertAlmostEqual(np.sum(r['state_visits']),11,places=10)
 def test_reject_blank_targets_and_wrong_lattice(self):
  for x,target in [(np.zeros((0,2,2)),[1]),(np.zeros((2,2,2)),[]),(np.zeros((2,2,2)),[0]),(np.full((2,2,2),np.inf),[1]),(np.zeros((2,2,2),complex),[1])]:
   with self.assertRaises(ValueError):m.infer(x,target)

class ArticleExamples(unittest.TestCase):

    def test_displayed_computations(self):
        r = m.demo()
        self.assertEqual(r['enumeration']['count'], 3)
        self.assertAlmostEqual(r['inference']['probability'], 0.0457723522, delta=5e-11)
        self.assertAlmostEqual(r['training_losses'][0], 3.0840750335, delta=5e-11)
        self.assertAlmostEqual(r['training_losses'][-1], 1.4990869166, delta=5e-11)
        self.assertAlmostEqual(r['uniform']['inference']['probability'], 1 / 27)
        self.assertAlmostEqual(r['longer_than_input']['inference']['probability'], 1 / 16)

    def test_exercise_arithmetic_and_edge_cases(self):
        a = m.enumerate_alignments(np.zeros((2, 3, 3)), [1, 1])
        self.assertEqual(a['count'], math.comb(3, 2))
        self.assertAlmostEqual(a['probability'], 3 * (1 / 3) ** 4)
        b = m.enumerate_alignments(np.zeros((1, 4, 2)), [1, 1, 1])
        self.assertEqual([x[2] for x in b['alignments'][0]['steps']], [1, 1, 1, 0])
        self.assertAlmostEqual(b['probability'], 1 / 16)
        c = m.infer(np.zeros((2, 1, 2)), [])
        self.assertAlmostEqual(c['probability'], 0.25)
        self.assertAlmostEqual(np.sum(c['state_visits']), 2)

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
