"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='ddpm';FORMULAS=10;CODE_LINES=109;name='ddpm';KIND="concept"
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

def fd(fn,p,h=1e-6):
    p=np.asarray(p,float);answer=np.zeros_like(p)
    for index in np.ndindex(p.shape):
        delta=np.zeros_like(p);delta[index]=h
        answer[index]=(fn(p+delta)-fn(p-delta))/(2*h)
    return answer

class DDPM(unittest.TestCase):
    def test_forward_marginal_by_recursion(self):
        beta,alpha,abar,_=m.schedule();mean,var=1.3,0.
        for t in range(len(beta)):
            mean,var=np.sqrt(alpha[t])*mean,alpha[t]*var+beta[t]
            close([mean,var],[np.sqrt(abar[t])*1.3,1-abar[t]],atol=1e-14)

    def test_posterior_by_precision_product(self):
        beta,alpha,abar,prev=m.schedule();c0,cx,var=m.coefficients();x0,xt=.4,-.8
        for t in range(1,len(beta)):
            precision=1/(1-prev[t])+alpha[t]/beta[t]
            independent_mean=(np.sqrt(prev[t])*x0/(1-prev[t])+np.sqrt(alpha[t])*xt/beta[t])/precision
            close([c0[t]*x0+cx[t]*xt,var[t]],[independent_mean,1/precision],atol=1e-13)

    def test_clean_endpoint(self):
        c0,cx,var=m.coefficients();close([c0[0],cx[0],var[0]],[1,0,0],atol=1e-14)

    def test_noise_parameterization(self):
        beta,alpha,abar,_=m.schedule();c0,cx,_=m.coefficients();x0=.6;noise=-.3
        xt=np.sqrt(abar)*x0+np.sqrt(1-abar)*noise
        close(c0*x0+cx*xt,(xt-beta/np.sqrt(1-abar)*noise)/np.sqrt(alpha),atol=1e-14)

    def test_all_forty_eight_gradients(self):
        theta=np.random.default_rng(7).normal(0,.1,(24,2));data=m.training_data()
        close(m.objective(theta,data)[1],fd(lambda p:m.objective(p,data)[0],theta),atol=4e-10,rtol=1e-6)

    def test_quadrature_moments(self):
        x,eps,w=m.training_data();_,_,a,_=m.schedule()
        close(w.sum(),1);close(eps@w,0,atol=1e-16);close((eps*eps)@w,1)
        close(x@w,np.sqrt(a)*m.MU);close((x*x)@w,a*(m.VAR+m.MU**2)+1-a)

    def test_closed_optimum_and_training(self):
        fitted,history=m.train();close(fitted,m.optimal(),atol=1e-12)
        close(m.objective(m.optimal(),m.training_data())[1],0,atol=1e-15)
        self.assertLess(history[-1],.3);self.assertTrue(np.all(np.diff(history)<=1e-13))

    def test_weighted_bound_term(self):
        beta,alpha,a,_=m.schedule();c0,cx,var=m.coefficients();t=10;x0=.4;noise=.7;prediction=-.2
        xt=np.sqrt(a[t])*x0+np.sqrt(1-a[t])*noise
        exact=c0[t]*x0+cx[t]*xt;model=(xt-beta[t]/np.sqrt(1-a[t])*prediction)/np.sqrt(alpha[t])
        kl_mean_term=(exact-model)**2/(2*var[t])
        weight=beta[t]**2/(2*var[t]*alpha[t]*(1-a[t]))
        self.assertAlmostEqual(kl_mean_term,weight*(noise-prediction)**2)
        self.assertNotAlmostEqual(weight,1.)

    def test_reverse_gaussian_reference(self):
        close(m.reverse_moments(m.optimal(),'exact-gaussian'),[m.MU,m.VAR],atol=1e-13)
        self.assertLess(m.reverse_moments(m.optimal(),'posterior')[1],m.VAR-.05)

    def test_true_reverse_variance_exceeds_x0_conditioned(self):
        exact=m.reverse_parameters(m.optimal(),'exact-gaussian')[2]
        post=m.coefficients()[2];self.assertTrue(np.all(exact>post));self.assertGreater(exact[0],0)

    def test_sampling_matches_its_model_not_target(self):
        theta=m.optimal();x=m.sample(theta,count=16384);mean,var=m.reverse_moments(theta,terminal='standard')
        self.assertLess(abs(x.mean()-mean),5*np.sqrt(var/len(x)))
        self.assertLess(abs(x.var()-var),5*var*np.sqrt(2/(len(x)-1)))
        self.assertGreater(abs(x.var()-m.VAR),.05)

    def test_invalid_schedules_and_parameters(self):
        for count in [True,1,257,2.5]:
            with self.subTest(count=count),self.assertRaises(ValueError):m.schedule(count)
        with self.assertRaises(ValueError):m.objective(np.zeros((24,3)),m.training_data())
        with self.assertRaises(ValueError):m.reverse_parameters(np.full((24,2),np.nan))
        with self.assertRaises(ValueError):m.reverse_moments(m.optimal(),terminal='unknown')
        with self.assertRaises(ValueError):m.reverse_parameters(m.optimal(),'unknown')

class ArticleCalculations(unittest.TestCase):
    def test_displayed_calculations(self):
        out=m.demo()
        if name=='ddpm':
            np.testing.assert_allclose([out['training_mse'][0],out['training_mse'][-1]],[1,.2924168646064641],atol=1e-12,rtol=0)
            np.testing.assert_allclose([out['reverse'][key][1] for key in ['posterior','beta','exact-gaussian']],[.2785386372991948,.36098205618234586,.36],atol=1e-12,rtol=0)
            np.testing.assert_allclose(out['standard_prior_moments'],[.6926850273345079,.2786085263768731],atol=1e-12,rtol=0)
        elif name=='ddim':
            np.testing.assert_allclose([out['steps']['16'][key][1] for key in ['eta0','eta1']],[.16493974378763432,.1499314206937436],atol=1e-12,rtol=0)
            self.assertEqual(out['deterministic_seed_error'],0)
            self.assertGreater(out['deterministic_output_variance'],.16)
        elif name=='score_matching':
            np.testing.assert_allclose(out['parameters'],[.702753917385173,-.9987707544289982,.3405360428744645],atol=1e-12,rtol=0)
            np.testing.assert_allclose(out['dsm_minus_implicit'],[3.125,3.125],atol=1e-12,rtol=0)
            self.assertAlmostEqual(out['objective'][-1],-1.1197596484409384)
        else:
            np.testing.assert_allclose(out['convergence']['128']['sde_moments'],[.698424663283287,.3743282019964686],atol=1e-12,rtol=0)
            self.assertLess(out['convergence']['128']['ode_max_error'],3.1e-8)
            self.assertAlmostEqual(out['wrong_noiseless_reverse_variance'],.0024018614906617247)
    def test_exercise_answers(self):
        if name=='ddpm':
            beta,alpha,_,_=m.schedule();self.assertAlmostEqual(beta[0],.02);self.assertAlmostEqual(np.sqrt(alpha[0]),np.sqrt(.98))
            c0,cx,var=m.coefficients();np.testing.assert_allclose([c0[0],cx[0],var[0]],[1,0,0],atol=1e-14)
            self.assertGreater(m.reverse_parameters(m.optimal(),'exact-gaussian')[2][0],0)
        elif name=='ddim':
            a=np.exp(-5);v=a*.36+1-a
            self.assertAlmostEqual(m.moments(1)[1],a*.36**2/v)
            x=np.array([-.2,.4,.9]);np.testing.assert_array_equal(m.sample(x,16,0,seed=1),m.sample(x,16,0,seed=99))
            self.assertGreater(np.var(m.sample(x,16,0)),0)
        elif name=='score_matching':
            self.assertAlmostEqual(1/(2*.4**2),3.125)
            self.assertEqual((-3)**2/6,1.5);self.assertEqual((-3)**2/6-3,-1.5)
            theta=np.array([.4,-.2,.3]);self.assertAlmostEqual(m.denoising(theta)[0]-m.objective(theta,.4)[0],3.125)
        else:
            h=.01;self.assertAlmostEqual(m.BETA*h,.02);self.assertAlmostEqual((np.sqrt(m.BETA)*h)**2,.0002)
            self.assertGreater(np.sqrt(m.BETA*h),np.sqrt(m.BETA)*h)
            mean,var=m.marginal(0);self.assertAlmostEqual(mean,.7);self.assertAlmostEqual(var,.36)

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
