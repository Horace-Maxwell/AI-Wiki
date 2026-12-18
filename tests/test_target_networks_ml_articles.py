"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='target-networks';FORMULAS=6;CODE_LINES=153;name='target';KIND="concept"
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


class Target(unittest.TestCase):

    def test_deep_copy_is_independent(self):
        p = article_module.network(0)
        q = article_module.copy_network(p)
        for k in p:
            self.assertFalse(np.shares_memory(p[k], q[k]))
            before = q[k].copy()
            p[k] += 1
            np.testing.assert_array_equal(q[k], before)

    def test_hard_copy_exact(self):
        p, q = (article_module.network(1), article_module.network(2))
        article_module.update_target(q, p)
        for k in p:
            np.testing.assert_array_equal(q[k], p[k])
            self.assertFalse(np.shares_memory(q[k], p[k]))

    def test_polyak_with_fraction_oracle(self):
        trace = article_module.scalar_trace([1.0, 2.0, 3.0, 4.0, 5.0, 6.0])
        v = Fraction(0)
        for i, r in enumerate(trace, 1):
            self.assertEqual(r['soft_used'], float(v))
            v = Fraction(3, 4) * v + Fraction(i, 4)
            self.assertEqual(r['soft_next'], float(v))

    def test_update_order(self):
        rows = article_module.scalar_trace([1.0, 2.0, 3.0, 4.0, 5.0, 6.0])
        self.assertEqual([r['hard_used'] for r in rows], [0.0, 0.0, 0.0, 3.0, 3.0, 3.0])
        self.assertEqual([r['hard_next'] for r in rows], [0.0, 0.0, 3.0, 3.0, 3.0, 6.0])

    def test_tau_zero_and_one(self):
        p, q = (article_module.network(1), article_module.network(2))
        old = article_module.copy_network(q)
        article_module.update_target(q, p, 0)
        for k in q:
            np.testing.assert_array_equal(q[k], old[k])
        article_module.update_target(q, p, 1)
        for k in q:
            np.testing.assert_array_equal(q[k], p[k])

    def test_alias_rejected(self):
        p = article_module.network()
        with self.assertRaises(ValueError):
            article_module.update_target(dict(p), p)

    def test_invalid_update_is_atomic(self):
        p, q = (article_module.network(1), article_module.network(2))
        q['b3'] = np.zeros(3)
        old = article_module.copy_network(q)
        with self.assertRaises(ValueError):
            article_module.update_target(q, p)
        for k in q:
            np.testing.assert_array_equal(q[k], old[k])
        for tau in [-0.1, 1.1, math.nan]:
            with self.assertRaises(ValueError):
                article_module.update_target(q, p, tau)

    def test_target_fixed_during_online_step(self):
        result = article_module.demo()
        self.assertEqual(result['targets_before'], result['targets_after_online_step'])
        self.assertNotEqual(result['targets_before'][:-1], result['targets_after_copy'][:-1])
        self.assertEqual(result['terminal_target'], 1.0)

    def test_target_evaluation_does_not_mutate(self):
        p = article_module.network(5)
        old = article_module.copy_network(p)
        y = article_module.targets(p, [0.0, 1.0], [[0.4], [math.nan]], [False, True])
        self.assertEqual(y[1], 1.0)
        for k in p:
            np.testing.assert_array_equal(p[k], old[k])

    def test_variance_identity_and_gradient_sign(self):
        ys, q = ([Fraction(1), Fraction(3)], Fraction(1))
        mean = sum(ys) / 2
        sampled = sum(((y - q) ** 2 for y in ys)) / 2
        variance = sum(((y - mean) ** 2 for y in ys)) / 2
        self.assertEqual(sampled, (mean - q) ** 2 + variance)
        result = article_module.demo()
        self.assertLess(result['half_squared_loss_after'], result['half_squared_loss_before'])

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
