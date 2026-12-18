"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='gan-training';FORMULAS=7;CODE_LINES=82;name='gan_training';KIND="concept"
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

class Training(unittest.TestCase):
    def test_mode_quality_is_not_coverage(self):
        a = m.mode_diagnostics([.5, .5, 0], [1, 0, 0], [.9, .6, .1])
        self.assertEqual(a['valid_mass'], 1.)
        self.assertEqual(a['population_coverage'], .5)
        self.assertEqual(a['expected_sample_coverage'], .5)

    def test_frozen_discriminator_best_response(self):
        a = m.mode_diagnostics([.5, .5], [.5, .5], [.9, .6])
        close(a['best_response'], [1, 0])
        self.assertAlmostEqual(a['best_response_loss'], -np.log(.9))
        self.assertLess(a['best_response_loss'], a['non_saturating_loss'])

    def test_finite_sample_misses_rare_mode(self):
        a = m.mode_diagnostics([.5, .5], [.99, .01], [.9, .6])
        self.assertEqual(a['population_coverage'], 1.)
        self.assertAlmostEqual(a['miss_probability'][1], .99**16)
        self.assertGreater(a['miss_probability'][1], .85)
        self.assertLess(a['expected_sample_coverage'], .58)

    def test_mode_diagnostic_boundaries(self):
        for p, q, d, n in [([1], [1], [1], 16), ([1], [1], [.5], True),
                            ([1], [.5], [.5], 16), ([1], [1], [np.nan], 16)]:
            with self.assertRaises(ValueError): m.mode_diagnostics(p, q, d, n)

    def test_game_gradient(self):
        p = np.array([.7, -.3])
        close(finite_difference(lambda x: x[0]*x[1], p), [p[1], p[0]], atol=1e-10)

    def test_simultaneous_hand(self):
        close(m.trajectory('simultaneous', 1)[-1], [1., .1])

    def test_alternating_hand(self):
        close(m.trajectory('alternating', 1, initial=(1., 1.))[-1], [.9, 1.09])

    def test_damped_hand(self):
        close(m.trajectory('damped', 1, initial=(1., 1.))[-1], [.9, 1.])

    def test_simultaneous_growth(self):
        a = m.trajectory('simultaneous', 50)
        close(np.sum(a*a, axis=1), 1.01**np.arange(51), atol=1e-13)

    def test_alternating_invariant(self):
        for rate in [.1, .7, 1.5]:
            a = m.trajectory('alternating', 100, rate=rate, initial=(1., .3))
            energy = a[:, 0]**2+a[:, 1]**2-rate*a[:, 0]*a[:, 1]
            close(energy, energy[0], atol=1e-13)

    def test_alternating_no_contraction(self):
        matrix = m.update_matrix('alternating', .1)
        self.assertAlmostEqual(np.linalg.det(matrix), 1.)
        close(abs(np.linalg.eigvals(matrix)), [1, 1])

    def test_large_step_unstable(self):
        for method in ['alternating', 'damped']:
            self.assertGreater(max(abs(np.linalg.eigvals(m.update_matrix(method, 2.5)))), 1.)

    def test_damped_eigenvalues(self):
        matrix = m.update_matrix('damped')
        close(sorted(abs(np.linalg.eigvals(matrix))), [np.sqrt(.91)]*2)
        self.assertLess(np.linalg.norm(m.trajectory('damped')[-1]), .02)

    def test_damping_zero(self):
        close(m.trajectory('damped', damping=0), m.trajectory('simultaneous'))

    def test_matrix_power(self):
        for method in ['simultaneous', 'alternating', 'damped']:
            close(m.trajectory(method, 30)[-1], np.linalg.matrix_power(m.update_matrix(method), 30)@np.array([1, 0]), atol=1e-14)

    def test_zero_equilibrium(self):
        for method in ['simultaneous', 'alternating', 'damped']:
            close(m.trajectory(method, initial=(0., 0.)), 0.)

    def test_logit_gradients(self):
        for x in [-12., 0., 12.]:
            out = m.logit_losses(x)
            for loss, derivative in [(0, 2), (1, 3)]:
                actual = (m.logit_losses(x+1e-5)[loss]-m.logit_losses(x-1e-5)[loss])/2e-5
                close(actual, out[derivative], atol=1e-10)

    def test_extreme_logit_stability(self):
        out = m.logit_losses(100.)
        close(out[3], -np.exp(-100), atol=0., rtol=1e-12)
        out = m.logit_losses(-12.)
        self.assertGreater(abs(out[3]/out[2]), 100000)

    def test_invalid_parameters(self):
        for method, rate, damping in [('bad', .1, 1), ('damped', 0, 1), ('damped', .1, -1)]:
            with self.assertRaises(ValueError): m.update_matrix(method, rate, damping)
        for x in [np.nan, 101.]:
            with self.assertRaises(ValueError): m.logit_losses(x)

    def test_invalid_states_and_steps(self):
        for steps in [True, -1, 1001, .1]:
            with self.assertRaises(ValueError): m.trajectory('damped', steps)
        for initial in [(1,), (np.inf, 0), (11, 0)]:
            with self.assertRaises(ValueError): m.trajectory('damped', initial=initial)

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
        equivalent(self,data['result'],m.demo())
        for locale in ('en','zh'):
            text=read(locale);self.assertEqual(text.count('<figure data-generative-figure='),1)
            for suffix in ('','-mobile'):
                name=f'/examples/generative/{TOPIC}/{locale}{suffix}.svg';self.assertIn(name,text)
                svg=ET.parse(ROOT/'public'/name.lstrip('/')).getroot();self.assertEqual(svg.attrib['role'],'img')
                for tag in ('title','desc'):self.assertTrue(svg.find('{http://www.w3.org/2000/svg}'+tag).text)

if __name__=='__main__':unittest.main()
