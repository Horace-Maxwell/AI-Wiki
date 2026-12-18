"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='experience-replay';FORMULAS=5;CODE_LINES=78;name='replay';KIND="concept"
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

def row(i):
    return article_module.Transition(i, i, 0, float(i), i + 1, False)
class Replay(unittest.TestCase):

    def test_wraparound_against_list_oracle(self):
        for capacity in [1, 2, 7]:
            b = article_module.Replay(capacity)
            expected = []
            for i in range(31):
                b.add(row(i))
                expected = (expected + [i])[-capacity:]
                self.assertEqual([r.identity for r in b.chronological()], expected)
                self.assertEqual(b.size, len(expected))

    def test_partial_buffer_only_valid_entries(self):
        b = article_module.Replay(50)
        b.add(row(8))
        self.assertEqual([r.identity for r in b.sample(30, random.Random(1))], [8] * 30)

    def test_uniform_index_contract_exhaustive(self):
        b = article_module.Replay(3)
        for i in range(5):
            b.add(row(i))

        class Enumerated:

            def __init__(self, values):
                self.values = iter(values)

            def randrange(self, stop):
                self.stop = stop
                return next(self.values)
        outcomes = []
        for indices in itertools.product(range(3), repeat=3):
            rng = Enumerated(indices)
            outcomes.append(tuple((r.identity for r in b.sample(3, rng))))
            self.assertEqual(rng.stop, 3)
        self.assertEqual(len(set(outcomes)), 27)
        self.assertEqual(sum((len(set(r)) < 3 for r in outcomes)), 21)

    def test_without_replacement(self):
        b = article_module.Replay(3)
        for i in range(3):
            b.add(row(i))
        self.assertEqual(sorted((r.identity for r in b.sample(3, random.Random(2), False))), [0, 1, 2])
        with self.assertRaises(ValueError):
            b.sample(4, random.Random(), False)

    def test_seed_reproducibility(self):
        b = article_module.Replay(5)
        for i in range(5):
            b.add(row(i))
        self.assertEqual(b.sample(20, random.Random(9)), b.sample(20, random.Random(9)))

    def test_immutable_feedback(self):
        r = row(2)
        with self.assertRaises(FrozenInstanceError):
            r.reward = 900

    def test_terminal_and_truncation_distinct(self):
        r = article_module.Transition(0, 0, 1, 1.0, 2, False, True)
        b = article_module.Replay(1)
        b.add(r)
        kept = b.sample(1, random.Random())[0]
        self.assertFalse(kept.terminated)
        self.assertTrue(kept.truncated)

    def test_capacity_and_batch_bounds(self):
        for c in [0, -2, True, 2.2]:
            with self.assertRaises(ValueError):
                article_module.Replay(c)
        b = article_module.Replay(3)
        with self.assertRaises(ValueError):
            b.sample(1, random.Random())
        b.add(row(0))
        for n in [0, -1, True, 0.1]:
            with self.assertRaises(ValueError):
                b.sample(n, random.Random())

    def test_transition_validation(self):
        with self.assertRaises(ValueError):
            article_module.Transition(0, 0, 0, math.inf, 1, False)
        with self.assertRaises(ValueError):
            article_module.Transition(0, 0, 0, 0.0, 1, 0)
        with self.assertRaises(ValueError):
            article_module.Replay(3).add([1, 2, 3])

    def test_finite_cache_changes_distribution(self):
        result = article_module.demo()
        self.assertEqual(result['kept_reward_mean'], 3.0)
        self.assertEqual(result['all_five_reward_mean'], 2.0)
        self.assertEqual(sum(result['counts'].values()), 12000)
        self.assertAlmostEqual(result['duplicate_probability'], float(Fraction(7, 9)))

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
