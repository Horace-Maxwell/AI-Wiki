"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='stylegan';FORMULAS=8;CODE_LINES=156;name='stylegan';KIND="concept"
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

def fd(fn, p, h=1e-6):
    answer = np.zeros_like(p, dtype=float)
    for index in np.ndindex(p.shape):
        step = np.zeros_like(p, dtype=float)
        step[index] = h
        answer[index] = (fn(p+step)-fn(p-step))/(2*h)
    return answer

class StyledGenerator(unittest.TestCase):
    def setUp(self):
        self.p = m.initial()
        self.za = np.array([[-.6, .4], [.3, -.8], [.7, .5]])
        self.zb = np.flip(self.za, axis=0).copy()
        self.noises = m.noise(21, 3)

    def test_all_sixty_one_parameter_gradients(self):
        target = m.forward(m.initial(11), self.za, self.zb, self.noises)[0]
        close(m.objective(self.p, self.za, self.zb, self.noises, target)[1],
              fd(lambda q: m.objective(q, self.za, self.zb, self.noises, target)[0], self.p), atol=3e-8, rtol=3e-6)

    def test_adain_means_and_variance_with_epsilon(self):
        x = np.array([[[1., 2., 3., 5.], [1., 1., 1., 1.]]])
        style = np.array([[2., -3., .4, -.2]])
        y, _ = m.adain(x, style)
        close(y.mean(axis=2), style[:, 2:])
        close(y.var(axis=2), style[:, :2]**2*x.var(axis=2)/(x.var(axis=2)+m.EPS))

    def test_adain_input_gradient(self):
        x = np.array([[[1., 2., 4.], [-1., .2, .4]]])
        style = np.array([[1.2, -.7, .3, .5]])
        dy = np.array([[[.4, .5, -.2], [1., .3, -.6]]])
        _, cache = m.adain(x, style)
        close(m.adain_backward(dy, cache)[0], fd(lambda q: np.sum(m.adain(q, style)[0]*dy), x), atol=1e-9)

    def test_constant_feature_style_scale_gradient_zero(self):
        y, cache = m.adain(np.ones((1, 2, 4)), np.array([[2, 3, .1, .2]]))
        close(y, np.tile(np.array([[[.1], [.2]]]), (1, 1, 4)))
        close(m.adain_backward(np.ones_like(y), cache)[1][:, :2], 0)

    def test_mixing_preserves_first_stage(self):
        pure, a = m.forward(self.p, self.za, self.za, self.noises)
        mixed, b = m.forward(self.p, self.za, self.zb, self.noises)
        close(a['first'], b['first'])
        self.assertGreater(np.linalg.norm(pure-mixed), 1e-4)

    def test_zero_truncation_removes_latent_not_noise(self):
        one = m.forward(self.p, self.za, self.za, self.noises, psi=0)[0]
        two = m.forward(self.p, self.zb, self.zb, self.noises, psi=0)[0]
        close(one, two)
        other_noise = m.forward(self.p, self.za, self.za, m.noise(22, 3), psi=0)[0]
        self.assertGreater(np.linalg.norm(one-other_noise), .01)

    def test_unit_truncation_ignores_anchor(self):
        close(m.forward(self.p, self.za, self.zb, self.noises)[0], m.forward(self.p, self.za, self.zb, self.noises, anchor=[2, -1])[0])

    def test_zero_gains_remove_noise(self):
        self.p[50:54] = 0
        close(m.forward(self.p, self.za, self.zb, self.noises)[0], m.forward(self.p, self.za, self.zb, m.noise(22, 3))[0])

    def test_learned_constant_gradient_nonzero(self):
        target = np.zeros((3, 8))
        self.assertGreater(np.linalg.norm(m.objective(self.p, self.za, self.zb, self.noises, target)[1][6:14]), .01)

    def test_deterministic_supervised_fit(self):
        result = m.demo()
        self.assertLess(result['supervised_mse_half'][-1], result['supervised_mse_half'][0]/10)

    def test_demodulation_iid_variance(self):
        weights = np.arange(1, 13).reshape(2, 2, 3)/10
        style = np.array([2., -.5])
        mod = weights*style[None, :, None]
        result = m.demodulated_weights(weights, style)
        variance = np.sum(mod**2, axis=(1, 2))
        close(np.sum(result**2, axis=(1, 2)), variance/(variance+m.EPS))

    def test_demodulation_correlated_counterexample(self):
        result = m.demodulated_weights(np.ones((2, 2, 3)), [1, 1])
        # Six perfectly correlated unit-variance inputs: Var(sum w_i X)=(sum w_i)^2.
        close(np.sum(result, axis=(1, 2))**2, [36/(6+m.EPS)]*2)
        self.assertGreater(float(np.sum(result[0])**2), 5.9)

    def test_zero_style_demodulation(self):
        close(m.demodulated_weights(np.ones((2, 2, 3)), [0, 0]), 0)

    def test_invalid_shapes_noise_and_truncation(self):
        with self.assertRaises(ValueError): m.unpack(np.zeros(60))
        with self.assertRaises(ValueError): m.unpack(np.full(61, np.nan))
        for psi in (-1, 2, np.nan):
            with self.subTest(psi=psi), self.assertRaises(ValueError): m.forward(self.p, self.za, self.zb, self.noises, psi=psi)
        with self.assertRaises(ValueError): m.forward(self.p, self.za, self.zb, (np.zeros((3, 4)), self.noises[1]))
        with self.assertRaises(ValueError): m.forward(self.p, self.za, self.zb, self.noises, anchor=[np.nan, 0])
        with self.assertRaises(ValueError): m.objective(self.p, self.za, self.zb, self.noises, np.zeros((3, 7)))

class ArticleCalculations(unittest.TestCase):
    def test_displayed_calculations(self):
        out=m.demo()
        if name=='normalizing_flows':
            np.testing.assert_allclose([out['initial_nll'],out['final_nll']], [1.57343794055,1.46442513250],atol=1e-10,rtol=0)
            np.testing.assert_allclose(out['fit'],[.342378217896,-.242637329241],atol=1e-11,rtol=0)
        elif name=='realnvp':
            np.testing.assert_allclose([out['training_nll'][0],out['training_nll'][-1],out['heldout_nll_initial'],out['heldout_nll_final']], [3.20210885926,2.81218893715,3.04091174072,3.11503133382],atol=1e-10,rtol=0)
        else:
            np.testing.assert_allclose([out['supervised_mse_half'][0],out['supervised_mse_half'][-1]], [.155377924918,.009645992213],atol=1e-11,rtol=0)
    def test_exercise_answers(self):
        if name=='normalizing_flows':
            self.assertAlmostEqual(np.exp(m.log_density([0],[0,0])[0]),1/np.sqrt(2*np.pi))
            self.assertAlmostEqual(m.square_density([1])[0],.241970724519,places=11)
            nodes,weights=np.polynomial.legendre.leggauss(300)
            wrong=24*np.dot(weights,3*np.exp(-.5*(24*nodes/3)**2)/np.sqrt(2*np.pi))
            self.assertAlmostEqual(wrong,9,places=10)
        elif name=='realnvp':
            self.assertEqual((10-2**2)/2,3)
            self.assertEqual(np.linalg.det([[1,0],[4,2]]),2)
            p=np.zeros((4,5));p[:,4]=.1
            self.assertGreater(np.linalg.norm(m.transform([[0,0]],p)[0]),0)
            np.testing.assert_allclose(m.transform([[0,0]],p)[1],0)
        else:
            self.assertEqual(4*3/(3+1),3)
            p=m.initial();z=np.array([[.2,-.4],[.3,.5]])
            one=m.forward(p,z,z,m.noise(1,2),psi=0)[0]
            two=m.forward(p,z,z,m.noise(2,2),psi=0)[0]
            self.assertGreater(np.linalg.norm(one-two),.001)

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
