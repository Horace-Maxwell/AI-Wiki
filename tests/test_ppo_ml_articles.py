"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='ppo';FORMULAS=6;CODE_LINES=111;name='pp';KIND="concept"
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

class PPOTests(unittest.TestCase):
    def test_sign_cases(self):
        for a, expected in ((2., [1.4, 2., 2.4]), (-2., [-1.6, -2., -2.6]), (0., [0., 0., 0.])):
            close_vector(self, [pp.clipped_term(r, a) for r in (.7, 1., 1.3)], expected)

    def test_lower_bound_is_on_unclipped_surrogate(self):
        for r in (0., .7, 1., 1.3, 100.):
            for a in (-3., 0., 2.):
                self.assertLessEqual(pp.clipped_term(r, a), r*a+1e-12)

    def test_gradient_finite_difference_in_all_regions(self):
        old, h = -.2, 1e-6
        for theta in (-2., -.2, .7, 2.):
            for action in (0, 1):
                for advantage in (-2., 0., 3.):
                    rows = ((action, pp.log_probability(old, action), advantage),)
                    numeric = (pp.objective_gradient(theta+h, rows)[0]-pp.objective_gradient(theta-h, rows)[0])/(2*h)
                    self.assertAlmostEqual(pp.objective_gradient(theta, rows)[1], numeric, places=7)

    def test_good_direction_flat_bad_direction_still_penalized(self):
        rows_good = ((1, -math.log(2), 1.),)
        rows_bad = ((1, -math.log(2), -1.),)
        self.assertEqual(pp.objective_gradient(2., rows_good)[1], 0.)
        self.assertLess(pp.objective_gradient(2., rows_bad)[1], 0.)

    def test_old_data_is_immutable(self):
        rows = pp.collect(.2, random.Random(3))
        before = tuple(rows)
        pp.update(.2, rows)
        self.assertEqual(rows, before)
        for action, logp, advantage in rows:
            self.assertAlmostEqual(logp, pp.log_probability(.2, action))
            self.assertAlmostEqual(advantage, action-pp.sigmoid(.2))

    def test_old_policy_mismatch_rejected(self):
        with self.assertRaises(ValueError):
            pp.update(1., pp.collect(0., random.Random(2)))

    def test_one_large_step_overshoots_and_is_not_rolled_back(self):
        theta, info = pp.update(0., ((1, -math.log(2.), 1.),), lr=10.)
        self.assertEqual(info['steps'], 1)
        self.assertAlmostEqual(theta, 5.)
        self.assertGreater(info['max_ratio'], 1.2)
        self.assertGreater(info['kl'], .02)

    def test_exact_kl_can_differ_from_negative_sample_estimate(self):
        old, new = 0., 1.
        approximate = pp.log_probability(old, 1)-pp.log_probability(new, 1)
        self.assertLess(approximate, 0.)
        self.assertGreater(pp.old_new_kl(old, new), 0.)

    def test_log_probability_extremes(self):
        for theta in (-1000., 0., 1000.):
            logs = [pp.log_probability(theta, action) for action in (0, 1)]
            self.assertTrue(all(math.isfinite(x) for x in logs))
            self.assertAlmostEqual(sum(math.exp(x) for x in logs), 1.)

    def test_all_demo_seeds(self):
        for seed in range(8):
            row = pp.train(seed)
            self.assertGreater(row['return'], .9)
            self.assertLess(row['return'], 1.)

    def test_zero_epochs_and_zero_cycles(self):
        theta, info = pp.update(.2, pp.collect(.2, random.Random(2)), epochs=0)
        self.assertEqual(theta, .2)
        self.assertEqual(info['steps'], 0)
        self.assertEqual(info['kl'], 0.)
        self.assertEqual(pp.train(cycles=0)['return'], .5)

    def test_input_guards(self):
        for args in ((-1., 1.), (1., math.nan), (1., 1., 0.)):
            with self.assertRaises(ValueError):
                pp.clipped_term(*args)
        with self.assertRaises(ValueError):
            pp.objective_gradient(0., [])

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
