"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='double-dqn';FORMULAS=6;CODE_LINES=199;name='double';KIND="concept"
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

def constant_network(values):
    p = article_module.network(0)
    for value in p.values():
        value[...] = 0.0
    p['b3'][:] = values
    return p
class Double(unittest.TestCase):

    def test_selection_and_evaluation_are_separate(self):
        a, b = (constant_network([5, 4]), constant_network([1, 3]))
        y = article_module.double_targets(a, b, [2.0], [[0.0]], [False])
        self.assertAlmostEqual(y[0], 2.9)
        self.assertAlmostEqual(article_module.targets(b, [2.0], [[0.0]], [False])[0], 4.7)

    def test_equal_true_means_exact_bias(self):
        d = article_module.noise_example([0, 0])
        self.assertEqual(d['exact_averages'], ['1/2', '0', '1/2'])
        self.assertEqual(d['single_mean'], sum([-1, 1, 1, 1]) / 4)

    def test_unequal_means_can_underestimate(self):
        d = article_module.noise_example([0, Fraction(1, 2)])
        self.assertEqual(d['exact_averages'], ['7/8', '3/8', '7/8'])
        self.assertLess(d['independent_double_mean'], d['true_max'])
        self.assertEqual(d['independent_double_mean'], 0.75 * 0.5)

    def test_terminal_nan_does_not_evaluate_next_state(self):
        a, b = (article_module.network(1), article_module.network(2))
        np.testing.assert_array_equal(article_module.double_targets(a, b, [2.0], [[np.nan]], [True]), [2.0])

    def test_ties_choose_lowest_online_index(self):
        a, b = (constant_network([4, 4]), constant_network([1, 9]))
        self.assertAlmostEqual(article_module.double_targets(a, b, [0.0], [[0.0]], [False], 1.0)[0], 1.0)

    def test_same_network_reduces_to_dqn(self):
        p = article_module.network(6)
        xs = article_module.encode(range(4))
        np.testing.assert_array_equal(article_module.double_targets(p, p, [0.0] * 4, xs, [False] * 4), article_module.targets(p, [0.0] * 4, xs, [False] * 4))

    def test_bootstrap_does_not_modify_parameters(self):
        a, b = (article_module.network(1), article_module.network(2))
        old = [article_module.copy_network(x) for x in [a, b]]
        article_module.double_targets(a, b, [0.0, 1.0], [[0.0], [1.0]], [False, False])
        for p, before in zip([a, b], old):
            for k in p:
                np.testing.assert_array_equal(p[k], before[k])

    def test_neural_step_fixed_target_gradient(self):
        p, q = (article_module.network(1), article_module.network(2))
        x, actions = (article_module.encode([0, 1]), [0, 1])
        y = article_module.double_targets(p, q, [0.0, 1.0], article_module.encode([1, 2]), [False, False])
        _, g = article_module.loss_gradient(p, x, actions, y)
        for k in p:
            for idx in np.ndindex(p[k].shape):
                old, h = (p[k][idx], 1e-06)
                p[k][idx] = old + h
                plus = article_module.loss_gradient(p, x, actions, y)[0]
                p[k][idx] = old - h
                minus = article_module.loss_gradient(p, x, actions, y)[0]
                p[k][idx] = old
                self.assertAlmostEqual(g[k][idx], (plus - minus) / (2 * h), delta=2e-09)

    def test_train_reproducibility_and_clock(self):
        r = article_module.train(0, steps=75)
        self.assertEqual(r, article_module.train(0, steps=75))
        self.assertEqual(r['updates'], 60)
        self.assertEqual(r['mode'], 'double')

    def test_input_domains(self):
        p = article_module.network()
        for gamma in [-0.1, 1.1, math.nan]:
            with self.assertRaises(ValueError):
                article_module.double_targets(p, p, [0.0], [[0.0]], [False], gamma)
        with self.assertRaises(ValueError):
            article_module.double_targets(p, p, [0.0], [[0.0]], [0])
        with self.assertRaises(ValueError):
            article_module.train(mode='unknown')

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
