"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='vqvae';FORMULAS=7;CODE_LINES=95;name='vqvae';KIND="concept"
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

class VQVAE(unittest.TestCase):
    def test_hand_forward(self):
        o = m.forward(m.INITIAL)
        close(o['ze'], [-.94, -.78, -.62, .66, .82, .98])
        close(o['quantized'], [-1, -1, -1, 1, 1, 1])
        self.assertAlmostEqual(o['reconstruction'], .018333333333333333)
        self.assertAlmostEqual(o['codebook'], .057466666666666667)

    def test_surrogate_value(self):
        for beta in [0., .25, 1.]:
            self.assertAlmostEqual(m.surrogate(m.INITIAL, m.INITIAL, beta=beta),
                                   m.objective(m.INITIAL, beta=beta)[0])

    def test_all_seven_gradients(self):
        for p in [m.INITIAL, np.array([.6, -.1, .8, .2, -.9, .1, 1.2])]:
            close(m.objective(p)[1], finite_difference(lambda x: m.surrogate(x, p), p), atol=2e-9)

    def test_true_hard_derivative_differs(self):
        hard = finite_difference(lambda p: m.forward(p)['reconstruction'], m.INITIAL)
        close(hard[:2], 0., atol=1e-12)
        self.assertGreater(np.linalg.norm(m.objective(m.INITIAL, beta=0)[1][:2]), .01)

    def test_codebook_scatter(self):
        _, grad = m.objective(m.INITIAL)
        close(grad[4:], [-.22, 0., .18])

    def test_no_reconstruction_codebook_gradient(self):
        p = m.INITIAL.copy(); p[2:4] = [3., -2.]
        close(m.objective(p)[1][4:], m.objective(m.INITIAL)[1][4:])

    def test_commitment_only_encoder(self):
        delta = m.objective(m.INITIAL, beta=1)[1]-m.objective(m.INITIAL, beta=0)[1]
        close(delta[2:], 0.)
        self.assertGreater(np.linalg.norm(delta[:2]), .1)

    def test_tie_uses_first(self):
        p = m.INITIAL.copy(); p[:2] = [0., -.5]
        close(m.forward(p)['codes'], 0)

    def test_duplicate_batch_mean(self):
        close(m.objective(m.INITIAL, np.tile(m.DATA, 2))[1], m.objective(m.INITIAL)[1])

    def test_unused_code_stays(self):
        p, _ = m.train()
        self.assertEqual(p[5], 0.)

    def test_training_reconstruction(self):
        p, h = m.train()
        self.assertLess(h[-1][2], h[0][2])
        close(m.forward(p)['codes'], [0, 0, 0, 2, 2, 2])

    def test_prior_entropy(self):
        p, entropy = m.code_prior([0, 0, 2, 2])
        close(p, [.5, 0, .5]); self.assertAlmostEqual(entropy, 2.)
        self.assertAlmostEqual(m.code_prior([0, 1, 2])[1], 3.)
        self.assertAlmostEqual(m.code_prior([1, 1])[1], 1.)

    def test_uniform_kl(self):
        q = np.array([0., 0., 1.]); p = np.ones(3)/3
        self.assertAlmostEqual(float(np.sum(q[q > 0]*np.log(q[q > 0]/p[q > 0]))), np.log(3))

    def test_invalid_inputs(self):
        for p, x, b in [(np.zeros(6), m.DATA, .25), (m.INITIAL, [], .25),
                        (m.INITIAL, [np.nan], .25), (m.INITIAL, [5.], .25),
                        (m.INITIAL, m.DATA, -1.)]:
            with self.assertRaises(ValueError): m.objective(p, x, b)

    def test_invalid_codes(self):
        for k in [[], [0., 1.], [-1], [3], [True], [[1]]]:
            with self.assertRaises(ValueError): m.code_prior(k)

    def test_step_controls(self):
        close(m.train(0)[0], m.INITIAL)
        for steps in [-1, 2001, .5, True]:
            with self.assertRaises(ValueError): m.train(steps)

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
