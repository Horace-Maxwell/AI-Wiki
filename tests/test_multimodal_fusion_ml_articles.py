"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='multimodal-fusion';FORMULAS=6;CODE_LINES=45;name='multimodal_fusion';KIND="concept"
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
        d=np.zeros_like(theta);d[index]=h;out[index]=(fn(theta+d)-fn(theta-d))/(2*h)
    return out

class Fusion(unittest.TestCase):
    def test_interaction_orthogonal_to_linear_features(self):
        a,b=np.array(list(itertools.product([-1.,1.],repeat=2))).T;y=a*b;close(m.design(a,b,'concat').T@y,0)
        self.assertAlmostEqual(m.fit(a,b,y,'concat')[1],1);self.assertLess(m.fit(a,b,y)[1],1e-25)
    def test_least_squares_normal_equations(self):
        a=np.array([-.8,.2,.4,1.,-.3]);b=np.array([.1,.4,-1,.2,.7]);y=np.array([1.,0,.2,-.3,.8]);theta,_=m.fit(a,b,y);x=m.design(a,b);close(x.T@(x@theta-y),0,atol=1e-14)
    def test_tensor_contains_all_orders(self):
        z=m.tensor_features([2],[3],[5]);np.testing.assert_array_equal(z,[1,5,3,15,2,10,6,30]);self.assertEqual(len(m.tensor_features([1,2],[3,4,5],[6,7,8,9])),60)
    def test_missing_modality_conditional_mean(self):
        a,b=np.array(list(itertools.product([-1.,1.],repeat=2))).T;theta,_=m.fit(a,b,a*b);prediction=m.masked_predict(theta,a,b,np.zeros(4,dtype=bool));close(prediction,0,atol=1e-14)
        for value in [-1.,1.]:self.assertEqual(np.mean((a*b)[a==value]),0)
    def test_alignment_changes_answer(self):
        a,b=np.array(list(itertools.product([-1.,1.],repeat=2))).T;theta,_=m.fit(a,b,a*b);self.assertAlmostEqual(np.mean((m.design(a,-b)@theta-a*b)**2),4)
    def test_correlated_sensor_closed_form(self):
        cov=np.array([[1.,.8],[.8,4.]]);w,var=m.precision_fusion(cov);close(w,[(4-.8)/3.4,(1-.8)/3.4]);self.assertAlmostEqual(var,(4-.8**2)/3.4)
        candidates=np.linspace(0,1,1001);errors=candidates**2+4*(1-candidates)**2+1.6*candidates*(1-candidates);self.assertLessEqual(var,errors.min()+1e-12)
    def test_false_independence_can_hurt(self):
        w=np.array([.8,.2]);cov=np.array([[1.,.8],[.8,4.]]);self.assertAlmostEqual(w@cov@w,1.056);self.assertGreater(w@cov@w,cov[0,0])
    def test_scale_covariance_changes_variance_not_weights(self):
        cov=np.array([[1.,.2],[.2,2.]]);w,a=m.precision_fusion(cov);u,b=m.precision_fusion(3*cov);close(w,u);self.assertAlmostEqual(b,3*a)
    def test_invalid_inputs(self):
        for cov in [[[1,1],[1,1]],[[1,2],[0,1]],[[np.nan,0],[0,1]]]:
            with self.assertRaises(ValueError):m.precision_fusion(cov)
        with self.assertRaises(ValueError):m.design([1],[1,2])
        with self.assertRaises(ValueError):m.masked_predict([0,0,0,1],[1],[1],[0])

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
