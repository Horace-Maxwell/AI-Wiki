"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='clip';FORMULAS=6;CODE_LINES=46;name='clip';KIND="concept"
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

class CLIP(unittest.TestCase):
    def test_all_nine_parameter_gradients(self):
        x,y=m.features();theta=np.r_[np.random.default_rng(7).normal(size=8),np.log(2.)]
        close(m.objective(theta,x,y)[1],fd(lambda p:m.objective(p,x,y)[0],theta),rtol=1e-5,atol=1e-8)
    def test_known_orthogonal_pair_loss(self):
        theta=np.r_[np.eye(2).ravel(),np.eye(2).ravel(),np.log(3.)];loss,_,_=m.objective(theta,np.eye(2),np.eye(2));self.assertAlmostEqual(loss,np.logaddexp(0,-3.))
    def test_joint_permutation_preserves_loss(self):
        theta,_=m.train(0);x,y=m.features();perm=[3,0,7,1,6,2,4,5];self.assertAlmostEqual(m.objective(theta,x,y)[0],m.objective(theta,x[perm],y[perm])[0])
    def test_positive_feature_rescaling_cancels(self):
        theta,_=m.train(0);x,y=m.features();a=m.objective(theta,x,y);b=m.objective(theta,x*np.arange(1,9)[:,None],y*4);close(a[2],b[2],atol=1e-14)
    def test_duplicate_pairs_have_log_two_loss(self):
        theta,_=m.train(0)
        for scale in [-2.,2.,4.]:
            theta[-1]=scale;loss,g,_=m.objective(theta,np.ones((2,2)),np.ones((2,2)));self.assertAlmostEqual(loss,np.log(2));close(g,0,atol=1e-14)
    def test_training_and_heldout_geometry(self):
        theta,history=m.train();self.assertLess(history[-1],.001);self.assertTrue(np.all(np.diff(history)<0));score=m.objective(theta,*m.features(.5))[2];np.testing.assert_array_equal(score.argmax(axis=1),np.arange(8))
    def test_softmax_confidence_is_candidate_dependent(self):
        a=np.exp(m.logsoftmax(np.array([[2.,0.]])))[0];b=np.exp(m.logsoftmax(np.array([[2.,0.,2.]])))[0];self.assertLess(b[0],a[0]);self.assertEqual(b[0],b[2])
    def test_input_gradients_orthogonal_to_normalized_vector(self):
        x=np.array([[2.,-3.]]);u,norm=m.normalize(x);g=np.array([[.4,.8]]);pull=(g-u*np.sum(g*u,axis=1,keepdims=True))/norm;self.assertAlmostEqual(float(np.sum(x*pull)),0)
    def test_invalid_inputs(self):
        for x in [np.zeros((2,2)),[1,2],[[np.nan,1]]]:
            with self.assertRaises(ValueError):m.normalize(x)
        with self.assertRaises(ValueError):m.train(True)
        with self.assertRaises(ValueError):m.objective(np.zeros(8),*m.features())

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
