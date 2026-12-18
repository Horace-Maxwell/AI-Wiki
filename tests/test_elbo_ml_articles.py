"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='elbo';FORMULAS=10;CODE_LINES=55;name='elbo';KIND="concept"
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

def differences(fn, params, h=1e-5):
    params = np.array(params, float); result = []
    for i in range(len(params)):
        d = np.zeros_like(params); d[i] = h
        result.append((fn(params+d)-fn(params-d))/(2*h))
    return np.array(result)

class ELBO(unittest.TestCase):
    def test_01_hand_bound(self):
        close(m.discrete([.1,.4],[.5,.5])['elbo'], np.log(.4))
    def test_02_posterior_tight(self):
        a=m.discrete([.1,.4],[.2,.8]); close(a['elbo'],np.log(.5)); close(a['gap'],0)
    def test_03_gap_grid(self):
        for q in np.linspace(.01,.99,31):
            a=m.discrete([.1,.4],[q,1-q]); close(a['log_evidence']-a['elbo'],a['gap']); self.assertGreaterEqual(a['gap'],-1e-15)
    def test_04_restricted_support(self):
        a=m.discrete([.1,.4],[1,0]); close(a['elbo'],np.log(.1)); close(a['gap'],np.log(5))
    def test_05_impossible_support(self):
        a=m.discrete([0,.5],[.5,.5]); self.assertIsNone(a['elbo']); self.assertIn('infinity',a['reason'])
    def test_06_nonfinite(self):
        for x in [np.nan,np.inf,-np.inf]:
            with self.assertRaises(ValueError): m.discrete([x,.4],[.5,.5])
    def test_07_shapes(self):
        for j,q in [([],[]),([.2],[.5,.5]),([[.2]],[[1]]),([.001]*65,[1/65]*65)]:
            with self.assertRaises(ValueError): m.discrete(j,q)
    def test_08_invalid_probabilities(self):
        for j,q in [([.1,.4],[.4,.4]),([-.1,.4],[.5,.5]),([.1,.4],[-1,2]),([.6,.6],[.5,.5])]:
            with self.assertRaises(ValueError): m.discrete(j,q)
    def test_09_zero_evidence(self):
        with self.assertRaises(ValueError): m.discrete([0,0],[.5,.5])
    def test_10_mc_counterexample(self):
        a=m.discrete([.1,.4],[.5,.5]); self.assertGreater(max(a['single_sample_terms']),a['log_evidence']); close(np.mean(a['single_sample_terms']),a['elbo'])
    def test_11_gaussian_tight(self):
        a=m.gaussian(mean=.8,variance=.2); close(a['gap'],0,atol=1e-15); close(a['elbo'],a['log_evidence'])
    def test_12_gaussian_gap(self):
        for mean in [-2,0,.8,2]:
            for variance in [.01,.2,1,4]:
                a=m.gaussian(mean=mean,variance=variance); close(a['log_evidence']-a['elbo'],a['gap'],atol=1e-14)
    def test_13_independent_quadrature(self):
        n,w=np.polynomial.hermite.hermgauss(24); z=.3+np.sqrt(2*.7)*n
        log_joint=-.5*(np.log(2*np.pi)+z*z)-.5*(np.log(2*np.pi*.25)+(1-z)**2/.25)
        log_q=-.5*(np.log(2*np.pi*.7)+(z-.3)**2/.7)
        close(w@(log_joint-log_q)/np.sqrt(np.pi),m.gaussian(mean=.3,variance=.7)['elbo'])
    def test_14_gaussian_domain(self):
        for kw in [dict(x=np.nan),dict(mean=21),dict(variance=0),dict(noise_variance=-1),dict(variance=101)]:
            with self.assertRaises(ValueError): m.gaussian(**kw)
    def test_15_density_not_probability(self):
        a=m.gaussian(x=0,mean=0,variance=.001,noise_variance=.001); self.assertGreater(a['reconstruction'],0)
    def test_16_joint_scaling(self):
        a=m.discrete([.1,.4],[.5,.5]); b=m.discrete([.2,.8],[.5,.5]); close(b['elbo']-a['elbo'],np.log(2)); close(a['gap'],b['gap'])

class ArticleCalculations(unittest.TestCase):
    def test_displayed_training_or_moments(self):
        a=m.demo()
        if name=='pixelcnn':
            np.testing.assert_allclose([a['nats_per_image'][0],a['nats_per_image'][-1],a['target_entropy_nats'],a['bits_per_pixel'][-1]],[4.185528,2.718718,2.710494,.653713],atol=5e-7,rtol=0)
            self.assertEqual(sum(w.size-int(np.broadcast_to(mask[:,:,None,None],w.shape).sum()) for w,mask in [(m.unpack(m.initial())[0],m.MASK_A),(m.unpack(m.initial())[2],m.MASK_B)]),26)
        elif name=='vae':
            b=a['analytic'];np.testing.assert_allclose([a['exact_quadrature_loss'][0],a['exact_quadrature_loss'][-1],b['reconstruction_nll'],b['kl_prior'],b['marginal_nll'],b['posterior_kl'],a['fixed_seed_mc_negative_elbo']],[3.465322,1.691041,.745127,.945914,1.690697,.000343866,1.672002],atol=5e-7,rtol=0)
            self.assertAlmostEqual(np.var(m.DATA),1.72)
        elif name=='elbo':
            b=a['loose'];np.testing.assert_allclose([b['log_evidence'],b['elbo'],b['gap']],[-.693147,-.916291,.223144],atol=5e-7,rtol=0)
        else:
            b=a['exact'];np.testing.assert_allclose(b['path_variance'],[2.195247,4.187703],atol=5e-7,rtol=0);np.testing.assert_allclose(b['score_variance'],[20.767667,50.272817],atol=5e-7,rtol=0)
            np.testing.assert_allclose(b['mean_baseline_score_variance'],[11.968116,34.648373],atol=5e-7,rtol=0)
    def test_exercise_answers(self):
        if name=='elbo':
            self.assertAlmostEqual(m.gaussian(mean=.8,variance=1)['gap'],1.1952810437829497)
            self.assertAlmostEqual(m.discrete([.1,.4],[1,0])['gap'],np.log(5));self.assertEqual(.5**2,.25)
        elif name=='vae':
            self.assertAlmostEqual(m.analytic([1,0,0,0,np.log(4),0])['kl_prior'],.8068528194400547)
            a=m.analytic([1,0,.8,0,np.log(.2),0],[1]);self.assertAlmostEqual(a['posterior_kl'],0);self.assertEqual(1+m.TAU2,1.25)
        elif name=='pixelcnn':
            self.assertAlmostEqual(m.objective(np.zeros(61))[0],4.1588830833596715);self.assertNotIn((3,4),m.receptive(20));self.assertTrue(np.allclose(m.density(np.zeros(61)),1/64))
        else:
            a=m.exact(mu=0,rho=0,target=0);self.assertEqual(a['path_variance'],[4,8]);self.assertEqual(a['score_variance'],[15,74]);self.assertAlmostEqual(.3*.7,.21)
            self.assertEqual(m.bernoulli()['same_batch_mean_baseline_expectation'],.5)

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
            self.assertEqual(text.count('**Answer:**' if locale=='en' else '<strong>答案：</strong>'),4)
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
