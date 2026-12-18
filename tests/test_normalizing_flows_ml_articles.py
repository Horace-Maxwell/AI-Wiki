"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='normalizing-flows';FORMULAS=8;CODE_LINES=87;name='normalizing_flows';KIND="concept"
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

class NormalizingFlows(unittest.TestCase):
    def test_roundtrip(self):
        z = np.linspace(-2, 2, 19)
        close((np.arcsinh(m.generate(z, [.2, -.3]))-.2)*np.exp(.3), z, atol=1e-14)

    def test_density_at_origin(self):
        self.assertAlmostEqual(m.log_density([0], [0, 0])[0], -.5*np.log(2*np.pi))

    def test_density_as_cdf_derivative(self):
        x = np.array([-3., -.4, 0, .8, 4])
        numerical = (m.cdf(x+1e-5, [.3, -.4])-m.cdf(x-1e-5, [.3, -.4]))/2e-5
        close(numerical, np.exp(m.log_density(x, [.3, -.4])), rtol=1e-7, atol=1e-11)

    def test_mass_by_independent_quadrature(self):
        nodes, weights = np.polynomial.legendre.leggauss(300)
        # Integrate in data space, and compare against an independent Gaussian CDF.
        mass = 12*np.dot(weights, np.exp(m.log_density(12*nodes, [.3, -.4])))
        target = np.diff(m.cdf([-12, 12], [.3, -.4]))[0]
        self.assertAlmostEqual(mass, target, places=11)

    def test_all_parameter_gradients(self):
        x, p = np.array([-2., -.1, .3, 1.2]), np.array([.2, -.3])
        close(m.objective(x, p)[1], fd(lambda q: m.objective(x, q)[0], p), atol=1e-9)

    def test_analytic_mle_stationary(self):
        x = np.array([-2., -.1, .3, 1.2])
        close(m.objective(x, m.maximum_likelihood(x))[1], [0, 0], atol=1e-14)

    def test_fitting_matches_mle(self):
        result = m.demo()
        close(result['fit'], result['analytic_mle'], atol=1e-12)
        self.assertLess(result['final_nll'], result['initial_nll'])

    def test_affine_negative_determinant(self):
        value = m.affine_log_density([1, 2], [[-2, 0], [0, .5]], [0, 0])
        self.assertAlmostEqual(value, -.5*(.25+16)-np.log(2*np.pi))

    def test_affine_volume_expansion(self):
        self.assertAlmostEqual(m.affine_log_density([0, 0], [[2, 0], [0, 3]], [0, 0]), -np.log(2*np.pi)-np.log(6))

    def test_square_requires_both_preimages(self):
        x = np.array([.2, 1., 4.])
        single = np.exp(-x/2)/np.sqrt(2*np.pi)/(2*np.sqrt(x))
        close(m.square_density(x), 2*single)

    def test_square_density_cdf(self):
        x, h = 1.3, 1e-5
        derivative = (math.erf(np.sqrt((x+h)/2))-math.erf(np.sqrt((x-h)/2)))/(2*h)
        self.assertAlmostEqual(m.square_density([x])[0], derivative, places=10)

    def test_invalid_and_degenerate_inputs(self):
        for x in ([], [[1]], [np.nan], [1e5]):
            with self.subTest(x=x), self.assertRaises(ValueError):
                m.log_density(x, [0, 0])
        for p in ([0], [0, np.inf], [3, 0], [0, -3]):
            with self.subTest(p=p), self.assertRaises(ValueError):
                m.log_density([0], p)
        with self.assertRaises(ValueError): m.maximum_likelihood([1, 1])
        with self.assertRaises(ValueError): m.generate([10], [0, 1])
        with self.assertRaises(ValueError): m.square_density([0])
        with self.assertRaises(ValueError): m.affine_log_density([0, 0], [[1, 2], [2, 4]], [0, 0])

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
