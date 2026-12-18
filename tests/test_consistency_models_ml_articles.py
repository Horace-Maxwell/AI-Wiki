"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='consistency-models';FORMULAS=8;CODE_LINES=63;name='consistency_models';KIND="concept"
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

class Consistency(unittest.TestCase):
    def test_boundary_fixed_for_arbitrary_parameters(self):
        theta=np.random.default_rng(5).normal(size=(8,2));x=np.array([-2.,.3,1.5]);close(m.model(x,m.EPS,theta),x,atol=0,rtol=0)
    def test_oracle_constant_along_trajectory(self):
        x=np.array([-2.,.3,1.5]);start=.7+np.sqrt(.36+4)*x
        for t in [.1,.4,1.,2.]:
            xt=.7+np.sqrt(.36+t*t)*x;a,b=m.coefficients(t);close(a*xt+b,.7+np.sqrt(.37)*x,atol=1e-15)
    def test_all_sixteen_online_gradients_stopped_target(self):
        rng=np.random.default_rng(4);theta=rng.normal(size=(8,2));target=rng.normal(size=(8,2));dataset=m.data();close(m.objective(theta,target,dataset)[1],fd(lambda p:m.objective(p,target,dataset)[0],theta),atol=2e-9)
    def test_exact_teacher_training_and_ema(self):
        theta,target,loss=m.train();close(theta,m.coefficients(m.TIMES[1:]),atol=1e-12);close(theta,target,atol=1e-12);self.assertLess(loss[-1],1e-25)
    def test_teacher_pair_reaches_earlier_gaussian(self):
        high,low,w=m.data()
        close(low@w,.7,atol=1e-15);close((low*low)@w-.7**2,.36+m.TIMES[:-1]**2,atol=1e-14)
    def test_euler_teacher_can_fit_wrong_continuous_endpoint(self):
        theta,target,history=m.train('euler');self.assertLess(history[-1],1e-25)
        ratio=np.prod([1+(a-b)*b/(.36+b*b) for a,b in zip(m.TIMES[:-1],m.TIMES[1:])]);close(theta[-1],[ratio,.7*(1-ratio)],atol=1e-12)
        self.assertGreater(abs(m.sample_moments(theta)[1]-.37),.05)
    def test_positive_epsilon_not_exact_clean_data(self):
        self.assertAlmostEqual(.36+m.EPS**2,.37);self.assertNotEqual(.36,.37)
    def test_correct_multistep_noise(self):
        for t in [.1,.5,1.,2.]:self.assertAlmostEqual(m.multistep_variance(t),.37)
        self.assertGreater(m.multistep_variance(.8,True),.37)
    def test_standard_prior_is_distinct(self):
        theta=m.coefficients(m.TIMES[1:]);a,b=theta[-1];close(m.sample_moments(theta,'prior'),[b,a*a*4]);self.assertNotAlmostEqual(b,.7)
    def test_constant_consistency_without_boundary_is_degenerate(self):
        high,low,w=m.data();constant=lambda x:np.zeros_like(x);self.assertEqual(np.mean((constant(high)-constant(low))**2),0);self.assertNotEqual(constant(np.array([1.]))[0],1)
    def test_bounds(self):
        with self.assertRaises(ValueError):m.coefficients(0)
        with self.assertRaises(ValueError):m.teacher_step([1],.2,.3)
        with self.assertRaises(ValueError):m.model([1],.5,np.zeros((2,8)))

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
