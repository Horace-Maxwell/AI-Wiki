"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='prioritized-replay';FORMULAS=6;CODE_LINES=151;name='prioritized';KIND="concept"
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


class Prioritized(unittest.TestCase):

    def test_raw_priority_overflow_rejected_before_alpha_zero(self):
        replay = article_module.PrioritizedReplay(2, alpha=0.0, epsilon=1e+308)
        replay.add('old', 0.0)
        snapshot = (replay.rows.copy(), replay.raw.copy(), replay.tree.nodes.copy(), replay.size, replay.cursor)
        with self.assertRaises(ValueError):
            replay.add('new', 1e+308)
        self.assertEqual((replay.rows, replay.raw, replay.tree.nodes, replay.size, replay.cursor), snapshot)

    def test_raw_priority_update_overflow_is_atomic(self):
        replay = article_module.PrioritizedReplay(2, alpha=0.0, epsilon=1e+308)
        replay.add('old', 0.0)
        snapshot = (replay.raw.copy(), replay.tree.nodes.copy())
        with self.assertRaises(ValueError):
            replay.update_errors([0], [1e+308])
        self.assertEqual((replay.raw, replay.tree.nodes), snapshot)

    def test_prefix_boundaries_and_padding(self):
        t = article_module.SumTree(3)
        t.set_many([0, 1, 2], [1.0, 2.0, 4.0])
        self.assertEqual(t.total, 7.0)
        self.assertEqual([t.find(x) for x in [0.0, 0.999, 1.0, 2.999, 3.0, 6.999]], [0, 0, 1, 1, 2, 2])
        for x in [-1.0, 7.0, math.nan]:
            with self.assertRaises(ValueError):
                t.find(x)

    def test_zero_leaves_are_skipped(self):
        t = article_module.SumTree(5)
        t.set_many([0, 1, 2, 3, 4], [0.0, 2.0, 0.0, 0.0, 3.0])
        self.assertEqual([t.find(x) for x in [0.0, 1.999, 2.0, 4.999]], [1, 1, 4, 4])

    def test_duplicate_updates_last_wins(self):
        t = article_module.SumTree(3)
        t.set_many([0, 1, 2], [1.0, 2.0, 4.0])
        t.set_many([1, 1], [3.0, 7.0])
        self.assertEqual(t.total, 12.0)
        self.assertEqual(t.nodes[t.base:t.base + 3], [1.0, 7.0, 4.0])

    def test_random_tree_against_flat_prefix_oracle(self):
        rng = random.Random(5)
        t = article_module.SumTree(7)
        flat = [1.0] * 7
        t.set_many(range(7), flat)
        for _ in range(50):
            i, value = (rng.randrange(7), rng.randrange(1, 20))
            flat[i] = value
            t.set_many([i], [value])
            self.assertEqual(t.total, sum(flat))
            value = rng.random() * sum(flat)
            total = 0.0
            for expected, weight in enumerate(flat):
                total += weight
                if value < total:
                    break
            self.assertEqual(t.find(value), expected)

    def test_alpha_zero_and_epsilon_keep_support(self):
        r = article_module.PrioritizedReplay(3, alpha=0, epsilon=0.1)
        for i, e in enumerate([0.0, 2.0, -100.0]):
            r.add(i, e)
        self.assertEqual(r.probabilities(), [1 / 3] * 3)
        self.assertEqual(r.weights(), [1.0] * 3)

    def test_importance_expectation_exact(self):
        r = article_module.demo()['initial']
        ps = [Fraction(1, 7), Fraction(2, 7), Fraction(4, 7)]
        g = [-2, 1, 4]
        self.assertEqual(sum((p * (1 / (3 * p)) * v for p, v in zip(ps, g))), 1)
        self.assertAlmostEqual(r['corrected_gradient'], 1.0)
        self.assertAlmostEqual(r['prioritized_gradient'], 16 / 7)
        self.assertAlmostEqual(r['max_normalized_gradient'], 3 / 7)

    def test_ring_overwrite_and_new_current_max(self):
        r = article_module.PrioritizedReplay(2)
        r.add('old', 0.9)
        r.add('new', 3.9)
        r.add('latest')
        self.assertEqual(r.rows, ['latest', 'new'])
        self.assertEqual(r.raw, [4.0, 4.0])
        self.assertEqual(r.probabilities(), [0.5, 0.5])

    def test_sampling_reproducible_and_valid_size(self):
        r = article_module.PrioritizedReplay(100)
        r.add('only', 0.0)
        a = r.sample(10, random.Random(7))
        self.assertEqual(a, r.sample(10, random.Random(7)))
        self.assertTrue(all((row[:2] == (0, 'only') for row in a)))

    def test_invalid_updates_atomic_including_overflow(self):
        t = article_module.SumTree(2)
        t.set_many([0, 1], [1.0, 2.0])
        before = t.nodes.copy()
        for ids, values in [([0, 2], [2.0, 3.0]), ([0, 1], [math.nan, 2.0]), ([0, 1], [1e+308, 1e+308])]:
            with self.assertRaises(ValueError):
                t.set_many(ids, values)
            self.assertEqual(t.nodes, before)

    def test_underflowed_probability_rejected(self):
        r = article_module.PrioritizedReplay(2, epsilon=1e-300)
        r.add(0, 0.0)
        r.add(1, 1e+300)
        with self.assertRaises(ValueError):
            r.probabilities()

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
