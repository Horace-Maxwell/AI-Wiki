"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='wgan';FORMULAS=7;CODE_LINES=90;name='wgan';KIND="concept"
FOLDER=ROOT/'editorial/pending-012'/TOPIC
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

from numpy.testing import assert_allclose as close

def finite_difference(fn, p, h=1e-6):
    p = np.asarray(p, float)
    answer = np.zeros_like(p)
    for i in range(p.size):
        delta = np.zeros_like(p)
        delta[i] = h
        answer[i] = (fn(p+delta)-fn(p-delta))/(2*h)
    return answer

class Wasserstein(unittest.TestCase):
    def test_point_masses(self):
        close(m.transport([0], [1], [2], [1])[0], 2.)
        close(m.dual_certificate([0], [1], [2], [1])['dual'], 2.)

    def test_independent_coupling(self):
        cost, coupling = m.transport([0, 2], [.25, .75], [1, 3], [.5, .5])
        close(coupling, [[.25, 0.], [.25, .5]])
        self.assertAlmostEqual(cost, 1.)

    def test_marginals(self):
        _, c = m.transport([-2, 0, 3], [.2, .5, .3], [-1, 4], [.6, .4])
        close(c.sum(1), [.2, .5, .3]); close(c.sum(0), [.6, .4])

    def test_random_primal_dual(self):
        rng = np.random.default_rng(92)
        for _ in range(20):
            x, y = rng.uniform(-3, 3, (2, 6)); p, q = rng.dirichlet(np.ones(6), size=2)
            primal, _ = m.transport(x, p, y, q); d = m.dual_certificate(x, p, y, q)
            close([d['cdf_cost'], d['dual']], primal, atol=2e-14)

    def test_lipschitz_certificate(self):
        d = m.dual_certificate([-3, 1], [.2, .8], [0, 2], [.7, .3])
        distances = abs(d['grid'][:, None]-d['grid'])
        self.assertTrue(np.all(abs(d['potential'][:, None]-d['potential']) <= distances+1e-14))

    def test_weak_linear_critic(self):
        x, p, y, q = np.array([-1, 1]), np.array([.5, .5]), np.array([0]), np.array([1])
        self.assertEqual(x@p-y@q, 0)
        self.assertAlmostEqual(m.transport(x, p, y, q)[0], 1.)

    def test_duplicate_and_zero_mass(self):
        close(m.measure([1, -1, 1, 4], [.2, .5, .3, 0])[1], [.5, .5, 0])
        self.assertAlmostEqual(m.transport([1, -1, 1], [.2, .5, .3], [0], [1])[0], 1.)

    def test_equal_distributions(self):
        cost, _ = m.transport([1, 0], [.7, .3], [0, 1], [.3, .7])
        self.assertEqual(cost, 0.)

    def test_symmetry_scaling_shift(self):
        x, y, p = np.array([-2., 1.]), np.array([-1., 3.]), [.4, .6]
        cost = m.transport(x, p, y, p)[0]
        close(m.transport(y, p, x, p)[0], cost)
        close(m.transport(2*x+1, p, 2*y+1, p)[0], 2*cost)

    def test_triangle(self):
        a, b, c = [-2, 1], [-1, 3], [0, 2]
        p = [.3, .7]
        self.assertLessEqual(m.transport(a, p, c, p)[0], m.transport(a, p, b, p)[0]+m.transport(b, p, c, p)[0]+1e-14)

    def test_soft_counterexample(self):
        result = m.soft_linear_critic()
        close([result['weight'], result['gap'], result['penalized'], result['true_w1']], [-1.1, 2.2, 2.1, 2.])

    def test_soft_optimum_stationary(self):
        theta, penalty = 1.3, 4.
        optimum = m.soft_linear_critic(theta, penalty)['weight']
        objective = lambda x: -x[0]*theta-penalty*(abs(x[0])-1)**2
        close(finite_difference(objective, [optimum]), 0., atol=1e-9)
        self.assertGreater(objective([optimum]), objective([-1.]))

    def test_soft_large_lambda_limit(self):
        low, high = m.soft_linear_critic(2., 1.), m.soft_linear_critic(2., 100.)
        self.assertLess(high['gap']-2, low['gap']-2)
        self.assertGreater(abs(high['weight']), 1.)

    def test_linear_training_constraints_and_lag(self):
        h = np.asarray(m.train_linear())
        self.assertTrue(np.all(abs(h[:, 2]) <= 1))
        close(h[:, 4], abs(h[:, 1]))
        self.assertLess(h[:, 3].min(), 0.)
        close(m.train_linear(1)[-1][1:3], [1.975, -.5])

    def test_measure_boundaries(self):
        for x, p in [([], []), ([0], [.9]), ([np.nan], [1]), ([11], [1]), ([0, 1], [-1, 2])]:
            with self.assertRaises(ValueError): m.measure(x, p)

    def test_control_boundaries(self):
        for theta, penalty in [(0, 10), (1, 0), (np.nan, 1)]:
            with self.assertRaises(ValueError): m.soft_linear_critic(theta, penalty)
        for steps in [True, -1, 1001, .1]:
            with self.assertRaises(ValueError): m.train_linear(steps)

class ArticleCalculations(unittest.TestCase):
    def test_displayed_calculations(self):
        out=m.demo()
        if name=='vqvae':
            np.testing.assert_allclose([out['initial_reconstruction'],out['final_reconstruction']],[.018333,.013352],atol=5e-7,rtol=0)
            np.testing.assert_allclose(out['decoded_codebook'],[-1.106195,-.060017,.906013],atol=5e-7,rtol=0)
        elif name=='gan':
            np.testing.assert_allclose([out['final_mean'],out['final_variance']],[.5,.48],atol=1e-7,rtol=0)
            np.testing.assert_allclose(out['generator'],[1.2,.5],atol=1e-7,rtol=0)
        elif name=='gan_training':
            np.testing.assert_allclose(out['runs']['damped']['spectral_radius'],np.sqrt(.91),atol=1e-12)
            a=out['modes']['matched']
            np.testing.assert_allclose([a['non_saturating_loss'],a['best_response_loss']],[.308093,.105361],atol=5e-7,rtol=0)
        else:
            np.testing.assert_allclose(out['minimum_lagging_gap'],-.236000,atol=5e-7,rtol=0)
            self.assertEqual(out['same_mean_example']['w1'],1.)
    def test_exercise_answers(self):
        if name=='vqvae':
            self.assertAlmostEqual(m.code_prior([0,0,2,2])[1],2.)
            self.assertAlmostEqual(np.log(3),1.0986122886681098)
            p=m.INITIAL.copy();p[:2]=[0.,.82]
            self.assertEqual(m.forward(p)['quantized'][0],1.)
            p[1]=.83;self.assertEqual(m.forward(p)['quantized'][0],1.)
        elif name=='gan':
            self.assertAlmostEqual(m.optimal_discriminator([.75,.25],[.25,.75])[0],.75)
            self.assertAlmostEqual(m.finite_game([1,0],[0,1])[0],0.)
            self.assertAlmostEqual(m.finite_game([.5,.5],[.5,.5])[0],-np.log(4))
            z,w=m.quadrature();self.assertAlmostEqual(w@((1.2*z)**2),.48)
        elif name=='gan_training':
            np.testing.assert_allclose(m.trajectory('simultaneous',1)[-1],[1,.1])
            self.assertAlmostEqual(np.sum(m.trajectory('simultaneous',1)[-1]**2),1.01)
            a=m.mode_diagnostics([.5,.5],[1,0],[.9,.6]);self.assertEqual(a['population_coverage'],.5)
            np.testing.assert_allclose(.99**16,.851458,atol=5e-7,rtol=0)
        else:
            self.assertEqual(m.transport([0],[1],[2],[1])[0],2.)
            a=m.soft_linear_critic();np.testing.assert_allclose([a['weight'],a['gap'],a['penalized']],[-1.1,2.2,2.1])
            self.assertAlmostEqual(10*(abs(a['weight'])-1)**2,.1)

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
        equivalent(self,m.demo(),json.loads((FOLDER/'example.stdout.txt').read_text()))
    def test_frozen_files_and_final_review_bindings(self):
        hashes=json.loads((FOLDER/'sha256.json').read_text());self.assertEqual(len(hashes),6)
        for name,digest in hashes.items():self.assertEqual(hashlib.sha256((FOLDER/name).read_bytes()).hexdigest(),digest,name)
        correction=json.loads((ROOT/'editorial/corrections/012b-wgan-slope-magnitude/manifest.json').read_text())
        name=str(Path(__file__).relative_to(ROOT));item=correction['files'][name]
        self.assertEqual((FOLDER/Path(__file__).name).read_bytes(),(ROOT/item['original']).read_bytes())
        self.assertEqual(hashlib.sha256(later_animation.frozen_form(__file__).encode()).hexdigest(),item['after'])
        review=json.loads((ROOT/'src/data/reviews.json').read_text())[TOPIC]
        self.assertEqual(review['kind'],'ai-technical-check')
        self.assertEqual({s['source'] for s in review['sourceChecks']},set(front(read('en'))['sources']))
        for locale in ('en','zh'):
            item=correction['files'][f'src/content/articles/{locale}/wgan.mdx'];before,after=item['replacement']
            frozen=(FOLDER/f'{locale}.mdx').read_text();self.assertEqual(frozen.count(before),1)
            self.assertEqual(frozen.replace(before,after,1),read(locale))
            self.assertEqual(hashlib.sha256(read(locale).encode()).hexdigest(),item['after'])
            self.assertEqual(review['files'][locale],hashlib.sha256(full(locale).encode()).hexdigest())
        self.assertEqual(len(review['dependencies']),5)
        for name,digest in review['dependencies'].items():self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),digest,name)
    def test_responsive_figures_use_the_actual_program(self):
        import xml.etree.ElementTree as ET
        folder=ROOT/'public/examples/generative'/TOPIC;data=json.loads((folder/'data.json').read_text())
        self.assertEqual(data['programSHA256'],hashlib.sha256(program(read('en')).encode()).hexdigest())
        equivalent(self,data['result'],m.demo())
        for locale in ('en','zh'):
            text=read(locale);self.assertEqual(text.count('<figure data-generative-figure='),1)
            for suffix in ('','-mobile'):
                name=f'/examples/generative/{TOPIC}/{locale}{suffix}.svg';self.assertIn(name,text)
                svg=ET.parse(ROOT/'public'/name.lstrip('/')).getroot();self.assertEqual(svg.attrib['role'],'img')
                for tag in ('title','desc'):self.assertTrue(svg.find('{http://www.w3.org/2000/svg}'+tag).text)

if __name__=='__main__':unittest.main()
