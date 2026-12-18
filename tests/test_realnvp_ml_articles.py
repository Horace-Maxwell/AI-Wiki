"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='realnvp';FORMULAS=7;CODE_LINES=83;name='realnvp';KIND="concept"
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

class RealNVP(unittest.TestCase):
    def setUp(self):
        self.x = np.array([[-.7, .2], [.4, -.3], [1.1, .8]])
        self.p = np.random.default_rng(81).normal(0, .12, (4, 5))

    def test_identity(self):
        y, ld, _ = m.transform(self.x, np.zeros((4, 5)))
        close(y, self.x)
        close(ld, 0)

    def test_single_layer_hand_calculation(self):
        p = np.zeros((4, 5)); p[0] = [0, np.arctanh(.5), .2, .3, -.1]
        y, ld, _ = m.transform([[2, 3]], p)
        close(y, [[2, 3*np.exp(.4)+1.3]])
        close(ld, [.4])

    def test_roundtrip_and_inverse_logdet(self):
        z, ld, _ = m.transform(self.x, self.p)
        restored, inverse_ld, _ = m.transform(z, self.p, inverse=True)
        close(restored, self.x, atol=1e-14)
        close(ld+inverse_ld, 0, atol=1e-14)

    def test_jacobian_determinant_by_differences(self):
        x = self.x[0]
        jac = np.column_stack([(m.transform([x+1e-6*d], self.p)[0][0]-m.transform([x-1e-6*d], self.p)[0][0])/2e-6 for d in np.eye(2)])
        self.assertAlmostEqual(np.linalg.slogdet(jac)[1], m.transform([x], self.p)[1][0], places=8)

    def test_all_twenty_parameter_gradients(self):
        close(m.objective(self.x, self.p)[1], fd(lambda q: m.objective(self.x, q)[0], self.p), atol=2e-9, rtol=1e-7)

    def test_duplicate_batch_mean(self):
        loss, grad = m.objective(self.x, self.p)
        repeated_loss, repeated_grad = m.objective(np.tile(self.x, (2, 1)), self.p)
        self.assertAlmostEqual(loss, repeated_loss)
        close(grad, repeated_grad, atol=1e-14)

    def test_additive_layers_preserve_volume(self):
        self.p[:, :2] = 0
        y, ld, _ = m.transform(self.x, self.p)
        close(ld, 0)
        self.assertGreater(np.linalg.norm(y-self.x), .01)

    def test_alternating_masks_modify_both_coordinates(self):
        p = np.zeros((4, 5)); p[:, 4] = [.1, .2, .3, .4]
        close(m.transform([[0, 0]], p)[0], [[.6, .4]])

    def test_identity_nll(self):
        expected = .5*np.mean(np.sum(self.x**2, axis=1))+np.log(2*np.pi)
        self.assertAlmostEqual(m.objective(self.x, np.zeros((4, 5)))[0], expected)

    def test_training_and_heldout_are_distinct(self):
        result = m.demo()
        self.assertLess(result['training_nll'][-1], result['training_nll'][0]-.3)
        # Preserve the observed generalization failure instead of selecting away bad seeds.
        self.assertGreater(result['heldout_nll_final'], result['heldout_nll_initial'])
        self.assertLess(result['roundtrip_error'], 1e-12)

    def test_finite_limits_and_shapes(self):
        for x in ([], [1, 2], [[np.nan, 0]], [[17, 0]]):
            with self.subTest(x=x), self.assertRaises(ValueError): m.transform(x, self.p)
        for p in (np.zeros(20), np.full((4, 5), np.inf), np.full((4, 5), 4)):
            with self.subTest(shape=np.shape(p)), self.assertRaises(ValueError): m.transform(self.x, p)
        for steps in (-1, 3000, 2.5):
            with self.subTest(steps=steps), self.assertRaises(ValueError): m.fit(self.x, steps)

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
