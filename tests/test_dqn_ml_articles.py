"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='dqn';FORMULAS=7;CODE_LINES=159;name='dqn';KIND="concept"
FOLDER=ROOT/'editorial/pending-014'/TOPIC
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
from dataclasses import FrozenInstanceError
article_module=m


class DQN(unittest.TestCase):

    def test_all_parameter_gradients(self):
        p = article_module.network(19)
        x = np.array([[-0.7], [0.2], [0.9]])
        a, y = ([0, 1, 0], [0.4, -0.3, 0.8])
        _, g = article_module.loss_gradient(p, x, a, y)
        for k, values in p.items():
            for index in np.ndindex(values.shape):
                old, eps = (values[index], 1e-06)
                values[index] = old + eps
                plus = article_module.loss_gradient(p, x, a, y)[0]
                values[index] = old - eps
                minus = article_module.loss_gradient(p, x, a, y)[0]
                values[index] = old
                self.assertAlmostEqual(g[k][index], (plus - minus) / (2 * eps), delta=2e-09)

    def test_hand_loss_and_selected_output(self):
        p = {k: np.zeros_like(v) for k, v in article_module.network().items()}
        p['b3'][:] = [0.2, 0.8]
        loss, g = article_module.loss_gradient(p, [[0.0], [1.0]], [0, 0], [0.6, 0.2])
        self.assertAlmostEqual(loss, 0.04)
        np.testing.assert_allclose(g['b3'], [-0.2, 0.0], atol=1e-15)
        self.assertEqual(g['w3'][:, 1].tolist(), [0.0] * 8)

    def test_tanh_network_is_nonlinear(self):
        p = article_module.network(3)
        q = article_module.forward(p, [[0.0], [0.5], [1.0]])[0]
        self.assertGreater(float(np.max(np.abs(q[1] - (q[0] + q[2]) / 2))), 0.0001)

    def test_terminal_nan_and_live_bootstrap(self):
        p = article_module.network()
        for value in p.values():
            value[...] = 0.0
        p['b3'][:] = [2.0, 3.0]
        y = article_module.targets(p, [1.0, 1.0], [[np.nan], [0.0]], [True, False], 0.9)
        np.testing.assert_allclose(y, [1.0, 3.7])
        np.testing.assert_allclose(article_module.targets(p, [1.0], [[0.0]], [False], 0), [1.0])

    def test_exact_model_and_optimal_returns(self):
        v = [Fraction(0)] * 5
        for state in reversed(range(4)):
            right = Fraction(1) if state == 3 else Fraction(9, 10) * v[state + 1]
            v[state] = max(Fraction(1, 5), right)
            self.assertEqual(article_module.transition(state, 0), (0.2, 0, True))
            self.assertEqual(article_module.transition(state, 1), (1.0, 0, True) if state == 3 else (0.0, state + 1, False))
        self.assertEqual(v[0], Fraction(729, 1000))

    def test_descent_with_fixed_targets(self):
        p = article_module.network(2)
        x, a, y = ([[-0.5], [0.5]], [0, 1], [0.4, 0.8])
        old, g = article_module.loss_gradient(p, x, a, y)
        for k in p:
            p[k] -= 0.01 * g[k]
        self.assertLess(article_module.loss_gradient(p, x, a, y)[0], old)

    def test_copy_timing_and_reproducibility(self):
        one = article_module.train(5, steps=95, period=7)
        self.assertEqual(one, article_module.train(5, steps=95, period=7))
        self.assertEqual(one['updates'], 80)
        self.assertEqual(one['target_copies'], 11)

    def test_training_seed_zero_evaluation(self):
        run = article_module.train(0)
        self.assertEqual(run['policy'], [1, 1, 1, 1])
        self.assertAlmostEqual(run['greedy_return'], 0.729)
        self.assertLess(run['max_q_error'], 0.06)

    def test_batch_validation(self):
        p = article_module.network()
        for a in [[True], [0.0], [2], [-1], []]:
            with self.assertRaises(ValueError):
                article_module.loss_gradient(p, [[0.0]], a, [1.0])
        with self.assertRaises(ValueError):
            article_module.loss_gradient(p, [[0.0]], [0], [float('nan')])
        with self.assertRaises(ValueError):
            article_module.targets(p, [0.0], [[0.0]], [0])

    def test_model_input_validation(self):
        for s, a in [(4, 0), (0, 2), (True, 0), (0, 0.0), (-1, 1)]:
            with self.assertRaises(ValueError):
                article_module.transition(s, a)
        for n in [0, -1, True, 1.2]:
            with self.assertRaises(ValueError):
                article_module.train(steps=n)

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
