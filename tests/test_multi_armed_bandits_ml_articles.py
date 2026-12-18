"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='multi-armed-bandits';FORMULAS=6;CODE_LINES=93;name='bandits';KIND="concept"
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


import random,statistics
article_module=m

class Bandits(unittest.TestCase):

    def test_incremental_means_match_grouped_values(self):
        a = article_module.RunningMeans(3)
        seq = [(0, 1), (1, 0), (0, 0), (2, 0.4), (0, 0.2)]
        for arm, r in seq:
            a.observe(arm, r)
        np.testing.assert_allclose(a.values, [0.4, 0, 0.4])
        self.assertEqual(a.counts, [3, 1, 1])

    def test_unseen_zero_is_not_observation(self):
        a = article_module.RunningMeans(2)
        a.observe(0, 1)
        self.assertEqual(a.counts, [1, 0])
        self.assertEqual(a.values, [1, 0])

    def test_feedback_rejection_is_atomic(self):
        a = article_module.RunningMeans(2)
        for arm, r in [(2, 1), (-1, 1), (True, 1), (0, math.nan), (0, 1.1), (0, -0.1)]:
            with self.assertRaises(ValueError):
                a.observe(arm, r)
        self.assertEqual(a.counts, [0, 0])

    def test_exact_gap_decomposition(self):
        r = article_module.audit([0, 1, 2, 2, 0, 2], [1, 0, 1, 1, 0, 1], [0.25, 0.45, 0.7])
        self.assertEqual(r['counts'], [2, 1, 3])
        self.assertAlmostEqual(r['pseudoregret'], float(Fraction(23, 20)))
        self.assertAlmostEqual(r['observed_shortfall'], 0.2)
        self.assertAlmostEqual(r['reward_noise'], 0.95)

    def test_reward_noise_identity(self):
        for seed in range(8):
            rng = random.Random(seed)
            actions = [rng.randrange(3) for _ in range(20)]
            rewards = [rng.randrange(2) for _ in actions]
            r = article_module.audit(actions, rewards, [0.1, 0.4, 0.8])
            self.assertAlmostEqual(r['observed_shortfall'], r['pseudoregret'] - r['reward_noise'])

    def test_lucky_observed_shortfall_can_be_negative(self):
        r = article_module.audit([1] * 3, [1] * 3, [0.3, 0.7])
        self.assertAlmostEqual(r['observed_shortfall'], -0.9)
        self.assertEqual(r['pseudoregret'], 0)

    def test_audit_empty_and_invalid(self):
        self.assertEqual(article_module.audit([], [], [0.5])['reward'], 0)
        for args in [([0], [], [0.2]), ([1], [1], [0.2]), ([0], [2], [0.2]), ([], [], [])]:
            with self.assertRaises(ValueError):
                article_module.audit(*args)

    def test_environment_endpoints(self):
        a = article_module.Bernoulli([0, 1], 3)
        self.assertEqual([a.pull(0) for _ in range(20)], [0] * 20)
        self.assertEqual([a.pull(1) for _ in range(20)], [1] * 20)

    def test_summary_rejects_single_run(self):
        with self.assertRaises(ValueError):
            article_module.summary([1])
        np.testing.assert_allclose(list(article_module.summary([1, 3]).values()), [2, 1])

    def test_fixed_allocation_pseudoregret_has_zero_run_variance(self):
        r = article_module.demo()
        self.assertAlmostEqual(r['pseudoregret']['mean'], 140)
        self.assertEqual(r['pseudoregret']['se'], 0)
        self.assertGreater(r['observed_shortfall']['se'], 0)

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
