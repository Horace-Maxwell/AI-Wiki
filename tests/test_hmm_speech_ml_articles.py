"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='hmm-speech';FORMULAS=6;CODE_LINES=71;name='speech_hmm';KIND="concept"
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

class SpeechHMMChecks(unittest.TestCase):
 def test_transition_and_exit_normalize_together(self):
  p=m.model([0,1,2],[1]*3,[.2,.5,.8]);np.testing.assert_allclose(p['transition'].sum(axis=1)+p['exit'],1);self.assertEqual(p['exit'][-1],1-.8)
 def test_continuous_density_can_exceed_one(self):
  r=m.infer([0],m.model([0],[.01],[.5]));self.assertAlmostEqual(r['emission_density'][0][0],1/math.sqrt(.02*np.pi));self.assertGreater(r['emission_density'][0][0],1)
 def test_one_state_includes_stay_and_exit(self):
  p=m.model([0],[1],[.6]);r=m.infer([0,0],p);self.assertAlmostEqual(r['log_likelihood'],math.log(.6*.4/(2*np.pi)));self.assertEqual(r['path'],[0,0])
 def test_minimum_duration_has_one_path(self):
  p=m.model([0,1,2],[1]*3,[.5]*3);r=m.infer([0,1,2],p);self.assertEqual(r['path'],[0,1,2]);self.assertAlmostEqual(r['log_likelihood'],3*math.log(.5)-1.5*math.log(2*np.pi))
 def test_enumeration_matches_forward_and_viterbi(self):
  d=m.demo();r=d['inference'];e=d['enumeration'];self.assertEqual(len(e['paths']),math.comb(5,2));self.assertAlmostEqual(r['log_likelihood'],e['log_likelihood']);self.assertAlmostEqual(r['viterbi_log_joint'],max(p['log_joint'] for p in e['paths']));self.assertLess(r['viterbi_log_joint'],r['log_likelihood'])
 def test_occupancy_matches_weighted_path_enumeration(self):
  d=m.demo();e=d['enumeration'];g=np.zeros((6,3))
  for row in e['paths']:
   for t,s in enumerate(row['states']):g[t,s]+=math.exp(row['log_joint']-e['log_likelihood'])
  np.testing.assert_allclose(g,d['inference']['posterior'],atol=2e-14)
 def test_posterior_flow_is_conserved(self):
  r=m.demo()['inference'];g=np.array(r['posterior']);xi=np.array(r['transition_posterior']);np.testing.assert_allclose(g.sum(axis=1),1,atol=2e-14);np.testing.assert_allclose(xi.sum(axis=2),g[:-1],atol=2e-14);np.testing.assert_allclose(xi.sum(axis=1),g[1:],atol=2e-14)
 def test_em_updates_do_not_reduce_observed_likelihood(self):self.assertTrue((np.diff(m.demo()['training_log_likelihood'])>=-1e-12).all())
 def test_one_state_em_mean_and_population_variance(self):
  p,r=m.em_step([0,1,2],m.model([1],[2],[.6]));self.assertAlmostEqual(p['means'][0],1);self.assertAlmostEqual(p['variances'][0],2/3);self.assertAlmostEqual(p['stay'][0],2/3)
 def test_geometric_duration_and_tail(self):
  r=m.demo()['duration'];self.assertEqual(r['mean'],2.5);self.assertAlmostEqual(sum(r['probabilities'])+r['tail_after_six'],1);self.assertAlmostEqual(r['probabilities'][0],.4)
 def test_scale_of_continuous_features_changes_density_not_paths(self):
  x=np.array([0,.1,1,1.1]);p=m.model([0,1],[.2,.2],[.5,.5]);a=m.infer(x,p);b=m.infer(2*x,m.model([0,2],[.8,.8],[.5,.5]));np.testing.assert_allclose(a['posterior'],b['posterior'],atol=1e-14);self.assertAlmostEqual(b['log_likelihood'],a['log_likelihood']-len(x)*math.log(2))
 def test_invalid_parameters_and_short_sequences(self):
  for args in [([0],[0],[.5]),([0],[1],[1]),([0,1],[1],[.5,.5])]:
   with self.assertRaises(ValueError):m.model(*args)
  with self.assertRaises(ValueError):m.infer([0],m.model([0,1],[1,1],[.5,.5]))
  with self.assertRaises(ValueError):m.infer([np.nan],m.model([0],[1],[.5]))

class ArticleExamples(unittest.TestCase):

    def test_displayed_computations(self):
        r = m.demo()
        self.assertAlmostEqual(r['inference']['log_likelihood'], -5.6090145623, delta=5e-11)
        self.assertAlmostEqual(r['inference']['viterbi_log_joint'], -6.3891122128, delta=5e-11)
        self.assertEqual(r['inference']['path'], [0, 0, 1, 1, 2, 2])
        self.assertEqual(len(r['enumeration']['paths']), 10)
        self.assertAlmostEqual(r['training_log_likelihood'][-1], 0.3320660592, delta=5e-11)
        self.assertAlmostEqual(r['density_peak'], 1 / math.sqrt(2 * math.pi * 0.01))
        self.assertAlmostEqual(r['duration']['mean'], 2.5)

    def test_exercise_arithmetic_and_edge_cases(self):
        r = m.infer([0, 0], m.model([0], [1], [0.6]))
        self.assertAlmostEqual(math.exp(r['log_likelihood']), 0.6 * 0.4 / (2 * math.pi))
        with self.assertRaises(ValueError):
            m.infer([0, 1], m.model([0, 1, 2], [1] * 3, [0.6] * 3))
        d = m.demo()
        original = m.infer(d['observations'], m.model(d['means'], d['variances'], d['stay']))
        scaled = m.infer(2 * np.array(d['observations']), m.model(2 * np.array(d['means']), 4 * np.array(d['variances']), d['stay']))
        np.testing.assert_allclose(original['posterior'], scaled['posterior'], atol=1e-14)
        self.assertAlmostEqual(scaled['log_likelihood'] - original['log_likelihood'], -6 * math.log(2))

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
