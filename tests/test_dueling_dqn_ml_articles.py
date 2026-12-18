"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='dueling-dqn';FORMULAS=6;CODE_LINES=66;name='dueling';KIND="concept"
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


class Dueling(unittest.TestCase):

    def test_all_parameter_gradients(self):
        p = article_module.network(8)
        x, a, y = ([[-1.0, 0.2], [0.3, 0.7], [0.6, -0.2]], [0, 1, 2], [0.5, -0.3, 0.9])
        _, g = article_module.loss_gradient(p, x, a, y)
        for k in p:
            for idx in np.ndindex(p[k].shape):
                old, h = (p[k][idx], 1e-06)
                p[k][idx] = old + h
                plus = article_module.loss_gradient(p, x, a, y)[0]
                p[k][idx] = old - h
                minus = article_module.loss_gradient(p, x, a, y)[0]
                p[k][idx] = old
                self.assertAlmostEqual(g[k][idx], (plus - minus) / (2 * h), delta=1e-09)

    def test_hand_aggregation(self):
        p = {k: np.zeros_like(v) for k, v in article_module.network().items()}
        p['bv'][:] = 2.0
        p['ba'][:] = [1.0, 2.0, 3.0]
        q, cache = article_module.forward(p, [[0.0, 0.0]])
        np.testing.assert_array_equal(q, [[1.0, 2.0, 3.0]])
        np.testing.assert_array_equal(cache[-1], [[-1.0, 0.0, 1.0]])

    def test_value_is_mean_not_max(self):
        p = article_module.network(7)
        q, (_, _, v, _, centered) = article_module.forward(p, [[0.3, -0.7]])
        np.testing.assert_allclose(v.ravel(), q.mean(1), atol=1e-14)
        self.assertGreater(float(q.max() - v[0, 0]), 0.001)
        np.testing.assert_allclose(centered.mean(1), 0, atol=1e-14)

    def test_raw_advantage_shift_invariance(self):
        p = article_module.network(4)
        x = [[0.3, 0.7], [-0.3, -0.7]]
        before = article_module.forward(p, x)[0]
        p['ba'] += 7.0
        np.testing.assert_allclose(article_module.forward(p, x)[0], before, atol=2e-15, rtol=0)

    def test_advantage_gradient_sums_to_zero(self):
        p = article_module.network(3)
        _, g = article_module.loss_gradient(p, [[0.3, 0.7]], [1], [2.0])
        self.assertAlmostEqual(float(g['ba'].sum()), 0.0, delta=1e-14)
        np.testing.assert_allclose(g['wa'].sum(axis=1), 0, atol=1e-14)

    def test_single_action_cancels_advantage_branch(self):
        p = article_module.network(2, actions=1)
        q, (_, _, v, _, centered) = article_module.forward(p, [[0.1, 0.8]])
        np.testing.assert_array_equal(q, v)
        np.testing.assert_array_equal(centered, [[0.0]])
        _, g = article_module.loss_gradient(p, [[0.1, 0.8]], [0], [1.0])
        np.testing.assert_array_equal(g['wa'], np.zeros((6, 1)))
        np.testing.assert_array_equal(g['ba'], [0.0])

    def test_shared_encoder_receives_gradient(self):
        p = article_module.network(0)
        _, g = article_module.loss_gradient(p, [[0.2, -0.8]], [2], [3.0])
        self.assertGreater(float(np.linalg.norm(g['w'])), 0.01)
        self.assertGreater(float(np.linalg.norm(g['wv'])), 0.01)
        self.assertGreater(float(np.linalg.norm(g['wa'])), 0.01)

    def test_supervised_fit_reports_actual_scope(self):
        r = article_module.demo()
        self.assertLess(r['final_loss'], 1e-07)
        self.assertEqual(r['parameter_count'], 46)
        np.testing.assert_allclose(r['predictions'], r['fixed_targets'], atol=0.0003, rtol=0)
        self.assertIn('no environment interaction', r['scope'])

    def test_action_and_shape_domains(self):
        p = article_module.network()
        for actions in [[True], [1.0], [-1], [3]]:
            with self.assertRaises(ValueError):
                article_module.loss_gradient(p, [[0.0, 0.0]], actions, [1.0])
        with self.assertRaises(ValueError):
            article_module.forward(p, [[0.0]])

    def test_invalid_action_count(self):
        for n in [0, -1, True, 2.5]:
            with self.assertRaises(ValueError):
                article_module.network(actions=n)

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
