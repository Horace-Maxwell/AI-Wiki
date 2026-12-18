"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='contextual-bandits';FORMULAS=7;CODE_LINES=143;name='contextual';KIND="concept"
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

class Contextual(unittest.TestCase):

    def test_ridge_update_against_hand_inverse(self):
        a = article_module.LinUCB(2, 2)
        x = [[1, 2], [1, 2]]
        a.observe(0, x, 1)
        np.testing.assert_allclose(a.A[0], [[2, 2], [2, 5]])
        np.testing.assert_allclose(a.b[0], [1, 2])
        self.assertAlmostEqual(a.scores(x, False)[0], 5 / 6)
        self.assertAlmostEqual(a.scores(x)[0], 5 / 6 + math.sqrt(5 / 6))

    def test_unchosen_arm_unchanged(self):
        a = article_module.LinUCB(2, 2)
        a.observe(0, article_module.features(1), 1)
        np.testing.assert_equal(a.A[1], np.eye(2))
        np.testing.assert_equal(a.b[1], [0, 0])

    def test_sequential_statistics_match_batch_ridge(self):
        a = article_module.LinUCB(1, 2)
        X = np.array([[1, 2], [2, -1], [0.5, 0.2]])
        y = np.array([1, 0, 0.4])
        for x, r in zip(X, y):
            a.observe(0, [x], float(r))
        theta = np.linalg.solve(np.eye(2) + X.T @ X, X.T @ y)
        self.assertAlmostEqual(a.scores([[0.2, 1]], False)[0], float(np.array([0.2, 1]) @ theta))

    def test_feature_and_parameter_domains(self):
        for args in [(0, 2), (2, 0), (2, 2, -1), (2, 2, 1, 0)]:
            with self.assertRaises(ValueError):
                article_module.LinUCB(*args)
        a = article_module.LinUCB(2, 2)
        for x in [[[1, 2]], [[1, 2], [3, math.nan]], [[1], [2]]]:
            with self.assertRaises(ValueError):
                a.scores(x)

    def test_zero_features_and_exact_ties(self):
        a = article_module.LinUCB(2, 2)
        self.assertEqual(a.scores([[0, 0], [0, 0]]), [0, 0])
        self.assertEqual(a.select([[0, 0], [0, 0]]), 0)

    def test_replay_stops_at_fixed_match_count(self):
        events = [(0, 1, 0), (0, 0, 1), (1, 0, 0), (1, 1, 0), (0, 0, 1)]
        self.assertEqual(article_module.replay([0, 1], events, 2), dict(accepted=2, scanned=4, mean=0.5))

    def test_replay_exhaustion_and_invalid_policy(self):
        with self.assertRaises(RuntimeError):
            article_module.replay([0, 1], [(0, 1, 0)], 1)
        for p in [[0], [-1, 1], [0.0, 1], [True, 1]]:
            with self.assertRaises(ValueError):
                article_module.replay(p, [(0, 0, 1)], 1)

    def test_context_oracle_and_constant_baseline(self):
        table = np.array([[0.8, 0.3], [0.2, 0.9]])
        self.assertAlmostEqual(table.max(axis=1).mean(), 0.85)
        self.assertAlmostEqual(table.mean(axis=0).max(), 0.6)
        r = article_module.demo()
        self.assertAlmostEqual(r['best_context_free_value'], table.mean(axis=0).max())
        self.assertAlmostEqual(r['context_oracle_value'], table.max(axis=1).mean())

    def test_nonuniform_match_selection_bias_exact(self):
        context = [Fraction(1, 2)] * 2
        accept = [Fraction(9, 10), Fraction(1, 10)]
        rewards = [Fraction(4, 5), Fraction(9, 10)]
        weighted = sum((p * a * r for p, a, r in zip(context, accept, rewards))) / sum((p * a for p, a in zip(context, accept)))
        self.assertEqual(weighted, Fraction(81, 100))
        self.assertEqual(sum((p * r for p, r in zip(context, rewards))), Fraction(17, 20))

    def test_counts_and_independent_uniform_log(self):
        r = article_module.train(200, 5)
        self.assertEqual(sum(map(sum, r['counts'])), 200)
        self.assertTrue(set(r['policy']) <= {0, 1})
        rows = list(article_module.logged_events(100, 33))
        self.assertEqual(rows, list(article_module.logged_events(100, 33)))
        self.assertEqual(len(rows), 100)
        self.assertTrue(all((len(row) == 3 for row in rows)))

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
