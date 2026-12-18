"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='reinforce';FORMULAS=5;CODE_LINES=79;name='rf';KIND="concept"
FOLDER=ROOT/'editorial/pending-015'/TOPIC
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

from fractions import Fraction


import random
from policy_optimization_article_support import pg,rf,ac,ga,tr,pp,close_vector,episodes,article_output

class ReinforceTests(unittest.TestCase):
    def test_expected_sample_gradient(self):
        theta = [0.2, -0.4, 0.7]
        for baseline in ([0., 0., 0.], [0.3, -2., 4.]):
            got = [0., 0., 0.]
            for weight, episode in episodes(theta):
                g, _ = rf.episode_gradient(theta, episode, baseline)
                got = [x+weight*y for x, y in zip(got, g)]
            close_vector(self, got, pg.finite_difference(theta))

    def test_episode_returns_and_input_immutability(self):
        theta, baseline = [0., 0., 0.], [0.2, 0.3, 0.4]
        before = (list(theta), list(baseline))
        g, returns = rf.episode_gradient(theta, [(0, 1, -0.1), (2, 1, 1.)], baseline)
        close_vector(self, returns, [0.8, 1.])
        close_vector(self, g, [0.3, 0., 0.27])
        self.assertEqual((theta, baseline), before)

    def test_exact_objective(self):
        for theta in ([0., 0., 0.], [0.2, -0.4, 0.7]):
            self.assertAlmostEqual(rf.expected_return(theta), pg.evaluate(theta)[0])

    def test_value_baseline_can_increase_variance(self):
        zero = rf.bernoulli_gradient_moments(0.8, 0.)
        value = rf.bernoulli_gradient_moments(0.8, 0.8)
        optimum = rf.bernoulli_gradient_moments(0.8, 0.2)
        for row in (zero, value, optimum):
            self.assertAlmostEqual(row['mean'], 4/25)
        self.assertAlmostEqual(zero['variance'], 4/625)
        self.assertAlmostEqual(value['variance'], 36/625)
        self.assertAlmostEqual(optimum['variance'], 0.)

    def test_reproducibility(self):
        self.assertEqual(rf.train(3, iterations=40), rf.train(3, iterations=40))

    def test_all_demo_seeds_and_both_baselines(self):
        for use in (False, True):
            for seed in range(8):
                row = rf.train(seed, use_baseline=use)
                with self.subTest(seed=seed, baseline=use):
                    self.assertGreater(row['return'], 0.7)
                    self.assertLessEqual(row['return'], 0.8)

    def test_zero_training(self):
        self.assertAlmostEqual(rf.train(iterations=0)['return'], 0.265)

    def test_invalid_settings(self):
        for kwargs in ({'batch_size': 0}, {'iterations': -1}, {'lr': math.nan}):
            with self.assertRaises(ValueError):
                rf.train(**kwargs)
        with self.assertRaises(ValueError):
            rf.bernoulli_gradient_moments(1., 0.)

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
            self.assertEqual(text.count('<strong>Answer:</strong>' if locale=='en' else '<strong>答案：</strong>'),4)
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
        equivalent(self,article_output(m),json.loads((FOLDER/'example.stdout.txt').read_text()))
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
        folder=ROOT/'public/examples/generative'/TOPIC;data=json.loads((folder/'data.json').read_text())
        self.assertEqual(data['programSHA256'],hashlib.sha256(program(read('en')).encode()).hexdigest())
        equivalent(self,data['result'],article_output(m))
        for locale in ('en','zh'):
            text=read(locale);self.assertEqual(text.count('<figure data-generative-figure='),1)
            for suffix in ('','-mobile'):
                name=f'/examples/generative/{TOPIC}/{locale}{suffix}.svg';self.assertIn(name,text)
                svg=ET.parse(ROOT/'public'/name.lstrip('/')).getroot();self.assertEqual(svg.attrib['role'],'img')
                for tag in ('title','desc'):self.assertTrue(svg.find('{http://www.w3.org/2000/svg}'+tag).text)

if __name__=='__main__':unittest.main()
