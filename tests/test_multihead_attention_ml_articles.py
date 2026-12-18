"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='multihead-attention';FORMULAS=7;CODE_LINES=95;name='multihead_attention';KIND="concept"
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

def fd(fun, theta):
    result = np.zeros_like(theta)
    for i in range(len(theta)):
        delta = np.zeros_like(theta); delta[i] = 1e-6
        result[i] = (fun(theta+delta)-fun(theta-delta))/(2e-6)
    return result

class Multihead(unittest.TestCase):
    def test_01_all64_parameter_gradients(self):
        rng=np.random.default_rng(13);x=rng.normal(size=(3,3,4));target=rng.normal(size=x.shape);theta=rng.normal(0,.3,64)
        for mask in [None,np.tril(np.ones((3,3),dtype=bool))]:
            analytic=m.objective(theta,x,target,mask)[1];numeric=fd(lambda z:m.objective(z,x,target,mask)[0],theta);close(analytic,numeric,atol=2e-10,rtol=2e-5)
    def test_02_head_loop_reference(self):
        rng=np.random.default_rng(7);x=rng.normal(size=(2,3,4));w=rng.normal(size=(4,4,4));expected=[]
        for row in x:
            outputs=[]
            for h in range(2):
                cols=slice(2*h,2*h+2);q=row@w[0,:,cols];k=row@w[1,:,cols];vv=row@w[2,:,cols];score=q@k.T/np.sqrt(2);pp=np.exp(score-score.max(axis=1,keepdims=True));pp/=pp.sum(axis=1,keepdims=True);outputs.append(pp@vv)
            expected.append(np.concatenate(outputs,axis=1)@w[3])
        close(m.forward(w.ravel(),x)[0],expected,atol=1e-12)
    def test_03_teacher_closed_attention(self):
        expected=1/(1+np.exp(-8/np.sqrt(2)));p=m.forward(m.teacher(),m.data())[1][4]
        close(p[:,0,:,0],expected);close(p[:,1,:,1],expected);close(p.sum(axis=-1),1)
    def test_04_causal_future_isolation(self):
        rng=np.random.default_rng(4);x=rng.normal(size=(2,3,4));w=rng.normal(0,.3,64);mask=np.tril(np.ones((3,3),dtype=bool));alter=x.copy();alter[:,2]+=20
        close(m.forward(w,x,mask)[0][:,:2],m.forward(w,alter,mask)[0][:,:2],atol=1e-13)
        self.assertTrue(np.all(m.forward(w,x,mask)[1][4][:,:,0,1:]==0))
    def test_05_head_permutation_invariant(self):
        rng=np.random.default_rng(2);theta=rng.normal(size=64);close(m.forward(theta,m.data())[0],m.forward(m.permute_heads(theta),m.data())[0],atol=1e-12);close(m.permute_heads(m.permute_heads(theta)),theta)
    def test_06_token_permutation_equivariance(self):
        rng=np.random.default_rng(2);x=rng.normal(size=(2,3,4));theta=rng.normal(size=64);order=[2,0,1];close(m.forward(theta,x[:,order])[0],m.forward(theta,x)[0][:,order],atol=1e-12)
    def test_07_restricted_average_readout_closed_error(self):
        alpha=1/(1+np.exp(-8/np.sqrt(2)));expected=2*(alpha-.5)**2;self.assertAlmostEqual(m.demo()['mean_pool_readout_mse'],expected)
    def test_08_training_and_synthetic_holdout(self):
        d=m.demo();loss=d['training_half_mse'];self.assertTrue(np.all(np.diff(loss)<0));self.assertLess(loss[-1],2e-5);self.assertLess(d['heldout_mse'],2e-5)
    def test_09_all_masked_and_invalid_shapes(self):
        x=m.data();theta=m.teacher()
        for mask in [np.zeros((2,2),dtype=bool),np.ones((2,2)),np.ones((3,3),dtype=bool)]:
            with self.assertRaises(ValueError):m.forward(theta,x,mask)
        with self.assertRaises(ValueError):m.forward(theta[:-1],x)
        with self.assertRaises(ValueError):m.objective(theta,x,np.zeros((2,2,4)))
    def test_10_zero_values_zero_output(self):
        theta=m.teacher().reshape(4,4,4).copy();theta[2]=0;close(m.forward(theta.ravel(),m.data())[0],0)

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
