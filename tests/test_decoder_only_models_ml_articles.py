"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='decoder-only-models';FORMULAS=7;CODE_LINES=85;name='decoder_only_models';KIND="concept"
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

def fd(f,x,epsilon=1e-6):
    out=np.empty_like(x)
    for i in range(len(x)):
        a=x.copy();b=x.copy();a[i]+=epsilon;b[i]-=epsilon;out[i]=(f(a)-f(b))/(2*epsilon)
    return out

class Decoder(unittest.TestCase):
    def test_all_parameter_gradients(self):
        x,y,_=m.dataset();w=np.random.default_rng(5).normal(0,.3,19);loss,g=m.objective(w,x[:5],y[:5]);self.assertTrue(np.isfinite(loss));np.testing.assert_allclose(g,fd(lambda t:m.objective(t,x[:5],y[:5])[0],w),atol=2e-9,rtol=2e-5)
    def test_zero_model_uniform(self):
        x,y,bits=m.dataset();z,_=m.forward(np.zeros(19),x);np.testing.assert_array_equal(z,0);self.assertAlmostEqual(m.objective(np.zeros(19),x,y)[0],np.log(2))
    def test_shifted_inputs(self):
        x,y,bits=m.dataset();np.testing.assert_array_equal(x[:,0,0],0);np.testing.assert_array_equal(x[:,1:,0],2*bits[:,:-1]-1);np.testing.assert_array_equal(y[:,0],.5)
    def test_cache_all_chunkings(self):
        x,_,_=m.dataset();w=np.random.default_rng(7).normal(0,.2,19);z,_=m.forward(w,x)
        for cuts in [[0,1,2,3,4],[0,2,4],[0,3,4],[0,4]]:
            past=None;pieces=[]
            for i,j in zip(cuts,cuts[1:]):a,past=m.cached(w,x[:,i:j],past);pieces.append(a)
            np.testing.assert_allclose(np.concatenate(pieces,axis=1),z,atol=1e-14)
    def test_future_isolation_with_nonzero_model(self):
        x,_,_=m.dataset();w=np.random.default_rng(4).normal(0,.5,19);changed=x.copy();changed[:,2:]+=3
        np.testing.assert_allclose(m.forward(w,x)[0][:,:2],m.forward(w,changed)[0][:,:2],atol=0)
    def test_normalized_autoregressive_joint(self):
        x,_,bits=m.dataset();w=np.random.default_rng(11).normal(0,.6,19);p=m.probabilities(m.forward(w,x)[0]);mass=np.prod(np.where(bits,p,1-p),axis=1);self.assertAlmostEqual(float(mass.sum()),1)
    def test_full_prefix_agreement(self):
        x,_,_=m.dataset();w=np.random.default_rng(11).normal(0,.6,19);full=m.forward(w,x)[0]
        for n in range(1,5):np.testing.assert_allclose(m.forward(w,x[:,:n])[0],full[:,:n],atol=1e-14)
    def test_optimization_floor(self):
        result=m.demo();self.assertLess(result['conditional_loss']-result['optimal_conditional_loss'],1e-5);self.assertGreaterEqual(result['conditional_loss']-result['optimal_conditional_loss'],-1e-12);self.assertLess(result['maximum_conditional_probability_error'],.004)
    def test_cache_size(self):self.assertEqual(m.demo()['cache_scalars'],2*16*4*2)
    def test_invalid_parameters_targets_cache(self):
        x,y,_=m.dataset()
        with self.assertRaises(ValueError):m.forward(np.zeros(18),x)
        with self.assertRaises(ValueError):m.objective(np.zeros(19),x,np.full_like(y,2))
        with self.assertRaises(ValueError):m.cached(np.zeros(19),x,(np.zeros((2,1,2)),np.zeros((2,1,2))))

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
