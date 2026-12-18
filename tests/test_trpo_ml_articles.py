"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='trpo';FORMULAS=6;CODE_LINES=142;name='tr';KIND="concept"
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

class TrustRegionTests(unittest.TestCase):
    def test_surrogate_gradient_finite_difference(self):
        theta = [.2, -.4]
        rows, h = tr.batch(theta), 1e-5
        want = []
        for j in range(2):
            a, b = list(theta), list(theta)
            a[j] += h
            b[j] -= h
            want.append((tr.surrogate(a, rows)-tr.surrogate(b, rows))/(2*h))
        close_vector(self, tr.gradient(rows), want)

    def test_fisher_is_kl_hessian(self):
        theta, vec, h = [.2, -.4], [.7, -.3], 1e-4
        rows = tr.batch(theta)
        plus = [x+h*v for x, v in zip(theta, vec)]
        minus = [x-h*v for x, v in zip(theta, vec)]
        curvature = (tr.mean_kl(plus, rows)+tr.mean_kl(minus, rows))/h**2
        self.assertAlmostEqual(curvature, tr.dot(vec, tr.fisher_product(vec, rows, 0.)), places=7)

    def test_cg_known_system(self):
        product = lambda x: [4*x[0]+x[1], x[0]+3*x[1]]
        close_vector(self, tr.conjugate_gradient(product, [1., 2.]), [1/11, 7/11])

    def test_cg_zero_residual(self):
        self.assertEqual(tr.conjugate_gradient(lambda x: x, [0., 0.]), [0., 0.])

    def test_cg_nonpositive_curvature(self):
        for product in (lambda x: [-v for v in x], lambda x: [0.]*len(x)):
            with self.assertRaises(ValueError):
                tr.conjugate_gradient(product, [1., 2.])

    def test_backtracking_reject_restores_original(self):
        old = [.2, -.4]
        new, info = tr.trust_step(old, tr.batch(old), backtracks=0)
        self.assertEqual(new, old)
        self.assertIsNot(new, old)
        self.assertFalse(info['accepted'])
        self.assertEqual(info['reason'], 'line_search_failed')

    def test_actual_full_step_rejected_then_half_step_accepted(self):
        old = [-5.718394353194116, -7.826232910558913]
        limit = 0.013312618180956411
        new, info = tr.trust_step(old, tr.batch(old), limit=limit, damping=0.)
        self.assertTrue(info['accepted'])
        self.assertEqual(info['fraction'], .5)
        self.assertLessEqual(tr.mean_kl(new, tr.batch(old)), limit)
        full = [2*n-o for n, o in zip(new, old)]
        self.assertGreater(tr.mean_kl(full, tr.batch(old)), limit)

    def test_rejected_trial_restores_without_mutating_old(self):
        old = [-5.718394353194116, -7.826232910558913]
        before = list(old)
        new, info = tr.trust_step(old, tr.batch(old), limit=.013312618180956411,
                                  damping=0., backtracks=1)
        self.assertFalse(info['accepted'])
        self.assertEqual(new, before)
        self.assertEqual(old, before)

    def test_zero_advantage_is_noop(self):
        theta = [0., 0.]
        rows = tuple((x, w, old, 0., 0.) for x, w, old, _, _ in tr.batch(theta))
        new, info = tr.trust_step(theta, rows)
        self.assertEqual(new, theta)
        self.assertEqual(info['reason'], 'zero_gradient')

    def test_actual_kl_and_gain_on_all_demo_steps(self):
        theta = [0., 0.]
        for _ in range(12):
            old_return, rows = tr.expected_return(theta), tr.batch(theta)
            new, info = tr.trust_step(theta, rows)
            self.assertTrue(info['accepted'])
            self.assertLessEqual(tr.mean_kl(new, rows), .01)
            self.assertGreater(tr.expected_return(new), old_return)
            self.assertAlmostEqual(info['gain'], tr.expected_return(new)-old_return)
            theta = new
        self.assertGreater(tr.expected_return(theta), .98)

    def test_direction_and_local_curvature(self):
        old, h = math.log(4.), 1e-4
        self.assertNotAlmostEqual(tr.old_new_kl(old, 0.), tr.old_new_kl(0., old))
        for f in (lambda x: tr.old_new_kl(old, x), lambda x: tr.old_new_kl(x, old)):
            self.assertAlmostEqual((f(old+h)+f(old-h))/h**2, .16, places=7)

    def test_mean_kl_does_not_bound_each_state(self):
        rare = tr.old_new_kl(0., math.log(99.))
        self.assertLess(.001*rare, .01)
        self.assertGreater(rare, .01)

    def test_input_guards(self):
        with self.assertRaises(ValueError):
            tr.trust_step([0., 0.], tr.batch([1., 0.]))
        with self.assertRaises(ValueError):
            tr.fisher_product([1., 1.], tr.batch([0., 0.]), damping=-1.)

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
