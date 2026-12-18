"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='distributional-rl';FORMULAS=7;CODE_LINES=85;name='categorical';KIND="concept"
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
article_module=m


class Categorical(unittest.TestCase):

    def test_identity_at_exact_atoms(self):
        z, p = ([-2.0, -1.0, 0.0, 1.0, 2.0], [0.1, 0.2, 0.3, 0.15, 0.25])
        np.testing.assert_allclose(article_module.project(z, p, 0.0, 1.0), p, atol=1e-15)

    def test_terminal_collapses_with_unit_mass(self):
        z, p = ([-2.0, -1.0, 0.0, 1.0, 2.0], [0.1, 0.2, 0.3, 0.15, 0.25])
        np.testing.assert_allclose(article_module.project(z, p, 0.0, 0.9, True), [0, 0, 1, 0, 0], atol=1e-15)
        np.testing.assert_allclose(article_module.project(z, p, 0.5, 0.9, True), [0, 0, 0.5, 0.5, 0], atol=1e-15)

    def test_split_mass_and_variance(self):
        out = article_module.project([-2, -1, 0, 1, 2], [0.5, 0, 0, 0, 0.5], 0.5, 0.5)
        np.testing.assert_array_equal(out, [0.0, 0.25, 0.25, 0.25, 0.25])
        self.assertEqual(article_module.statistics([-2, -1, 0, 1, 2], out), dict(mean=0.5, variance=1.25))

    def test_clipping_can_change_mean(self):
        z, p = ([-2, -1, 0, 1, 2], [0.5, 0, 0, 0, 0.5])
        np.testing.assert_array_equal(article_module.project(z, p, 3.0, 0.5), [0.0, 0.0, 0.0, 0.0, 1.0])
        np.testing.assert_array_equal(article_module.project(z, p, -3.0, 0.5), [1.0, 0.0, 0.0, 0.0, 0.0])

    def test_projection_against_triangular_basis_oracle(self):
        rng = np.random.default_rng(6)
        z = np.linspace(-3, 3, 13)
        for _ in range(40):
            p = rng.dirichlet(np.ones(len(z)))
            reward, gamma = (rng.uniform(-4, 4), rng.uniform(0, 1))
            shifted = np.clip(reward + gamma * z, z[0], z[-1])
            hats = np.maximum(1 - np.abs(z[:, None] - shifted[None, :]) / 0.5, 0.0)
            expected = hats @ p
            actual = article_module.project(z, p, reward, gamma)
            np.testing.assert_allclose(actual, expected, atol=1e-14, rtol=0)
            self.assertAlmostEqual(float(actual.sum()), 1.0)
            self.assertAlmostEqual(float(actual @ z), float(shifted @ p))

    def test_cross_entropy_gradient(self):
        logits, target = (np.array([-2.0, 0.5, 1.0]), np.array([0.2, 0.3, 0.5]))
        _, grad, _ = article_module.loss_gradient(logits, target)
        for i in range(3):
            h, old = (1e-06, logits[i])
            logits[i] = old + h
            plus = article_module.loss_gradient(logits, target)[0]
            logits[i] = old - h
            minus = article_module.loss_gradient(logits, target)[0]
            logits[i] = old
            self.assertAlmostEqual(grad[i], (plus - minus) / (2 * h), delta=2e-09)

    def test_equal_means_distinct_variances(self):
        r = article_module.demo()
        self.assertEqual(r['spread_stats'], dict(mean=0.0, variance=4.0))
        self.assertEqual(r['point_stats'], dict(mean=0.0, variance=0.0))
        self.assertLess(r['final_cross_entropy'], r['initial_cross_entropy'])
        self.assertGreaterEqual(r['final_cross_entropy'], math.log(4))

    def test_large_logits_without_probability_clipping(self):
        loss, gradient, p = article_module.loss_gradient([1000.0, -1000.0], [0.0, 1.0])
        self.assertEqual(loss, 2000.0)
        np.testing.assert_array_equal(gradient, [1.0, -1.0])
        self.assertEqual(float(p.sum()), 1.0)
        with self.assertRaises(ValueError):
            article_module.loss_gradient([1e+308, -1e+308], [0.5, 0.5])

    def test_nonuniform_tiny_support_rejected(self):
        with self.assertRaises(ValueError):
            article_module.project([0.0, 1e-14, 3e-14], [0.2, 0.3, 0.5], 0.0, 1.0)

    def test_invalid_distributions(self):
        for z, p in [([0], [1]), ([0, 0], [0.5, 0.5]), ([0, 1], [0.2, 0.3]), ([0, 1], [-0.1, 1.1]), ([0, 1], [math.nan, 1.0])]:
            with self.assertRaises(ValueError):
                article_module.project(z, p, 0.0, 0.9)
        with self.assertRaises(ValueError):
            article_module.project([0, 1], [0.5, 0.5], 0.0, 0.9, 1)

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
        equivalent(self,json.loads(json.dumps(m.demo(),allow_nan=False)),json.loads((FOLDER/'example.stdout.txt').read_text()))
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
        equivalent(self,data['result'],json.loads(json.dumps(m.demo(),allow_nan=False)))
        for locale in ('en','zh'):
            text=read(locale);self.assertEqual(text.count('<figure data-generative-figure='),1)
            for suffix in ('','-mobile'):
                name=f'/examples/generative/{TOPIC}/{locale}{suffix}.svg';self.assertIn(name,text)
                svg=ET.parse(ROOT/'public'/name.lstrip('/')).getroot();self.assertEqual(svg.attrib['role'],'img')
                for tag in ('title','desc'):self.assertTrue(svg.find('{http://www.w3.org/2000/svg}'+tag).text)

if __name__=='__main__':unittest.main()
