"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='flow-matching';FORMULAS=8;CODE_LINES=59;name='flow_matching';KIND="concept"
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

def fd(fn,theta,h=1e-6):
    theta=np.asarray(theta,float);out=np.zeros_like(theta)
    for index in np.ndindex(theta.shape):
        delta=np.zeros_like(theta);delta[index]=h;out[index]=(fn(theta+delta)-fn(theta-delta))/(2*h)
    return out

class FlowMatching(unittest.TestCase):
    def test_path_mean_and_variance(self):
        x,u,w=m.training_data();mean,var=m.path(m.TIMES);close(x@w,mean,atol=1e-15);close((x*x)@w-mean**2,var,atol=1e-14)
    def test_conditional_target_derivative(self):
        x0=.3;x1=-.8;t=.4;h=1e-6;path=lambda t:(1-.9*t)*x0+t*x1
        self.assertAlmostEqual((path(t+h)-path(t-h))/(2*h),x1-.9*x0)
    def test_all_thirty_four_gradients(self):
        theta=np.random.default_rng(1).normal(0,.2,(17,2));data=m.training_data();close(m.objective(theta,data)[1],fd(lambda p:m.objective(p,data)[0],theta),atol=1e-9)
    def test_regression_and_independent_conditional_covariance(self):
        theta,_=m.train();close(theta,m.oracle(m.TIMES),atol=1e-12);x,u,w=m.training_data()
        for i,t in enumerate(m.TIMES):
            design=np.column_stack([x[i],np.ones(25)]);opt=np.linalg.solve(design.T@(w[:,None]*design),design.T@(w*u));close(theta[i],opt,atol=1e-12)
    def test_cfm_fm_gradient_identity_and_constant(self):
        x,u,w=m.training_data();c=m.oracle(m.TIMES);oracle=c[:,0,None]*x+c[:,1,None];theta=np.ones((17,2))*.2
        cf,g1=m.objective(theta,(x,u,w));fm,g2=m.objective(theta,(x,u,w),oracle);close(g1,g2,atol=1e-15)
        t=m.TIMES;a=1-.9*t;cov=t*.49-.9*a;v=a*a+.49*t*t
        self.assertAlmostEqual(cf-fm,np.mean(.49+.9**2-cov*cov/v))
    def test_exact_marginal_flow_solves_velocity(self):
        z=np.array([-2.,.3,1.2]);t=.4;h=1e-5
        exact=lambda t:m.path(t)[0]+np.sqrt(m.path(t)[1])*z
        close((exact(t+h)-exact(t-h))/(2*h),m.velocity(exact(t),t),atol=1e-9)
    def test_solver_error_vs_representation_error(self):
        out=m.demo();self.assertLess(out['oracle_errors']['64'],out['oracle_errors']['4']);self.assertLess(out['oracle_errors']['64'],1e-7)
        self.assertGreater(out['fitted_errors']['256'],.002);self.assertAlmostEqual(out['fitted_errors']['64'],out['fitted_errors']['256'],places=7)
    def test_nonzero_terminal_noise(self):
        self.assertAlmostEqual(m.path(1)[1],.5);self.assertAlmostEqual(m.path(1)[1]-.49,.1**2)
    def test_bounds(self):
        for t in [-.1,1.1,np.nan]:
            with self.assertRaises(ValueError):m.path(t)
        with self.assertRaises(ValueError):m.solve([1],0)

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
