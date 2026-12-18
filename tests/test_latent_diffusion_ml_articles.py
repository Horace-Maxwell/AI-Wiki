"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='latent-diffusion';FORMULAS=6;CODE_LINES=48;name='latent_diffusion';KIND="concept"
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

class LatentDiffusion(unittest.TestCase):
    def test_population_eigensystem_and_codec(self):
        close(m.Q.T@m.Q,np.eye(4));close(m.COV@m.Q,m.Q*m.EIGEN)
        b,v,scale=m.codec();close(b.T@b,np.eye(2),atol=1e-14);close(v,[4,1]);self.assertAlmostEqual(scale**2,.4)
    def test_rank_reconstruction_error_is_discarded_variance(self):
        for rank in [1,2,3,4]:
            b,_,_=m.codec(rank);p=b@b.T;self.assertAlmostEqual(np.trace((np.eye(4)-p)@m.COV),m.EIGEN[rank:].sum())
    def test_roundtrip_only_preserves_retained_subspace(self):
        x=np.array([[1,2,3,4],[-1,.5,2,0.]])
        for rank in [2,4]:
            b,_,_=m.codec(rank);close(m.decode(m.encode(x,rank),rank),m.MEAN+(x-m.MEAN)@b@b.T,atol=1e-14)
        self.assertGreater(np.linalg.norm(m.decode(m.encode(x))-x),.1)
    def test_scalar_rescaling_is_not_whitening(self):
        _,v,s=m.codec();close(v*s*s,[1.6,.4]);self.assertAlmostEqual(np.mean(v*s*s),1);self.assertNotAlmostEqual(v[0]*s*s,1)
    def test_wrong_decoder_scale(self):
        z=np.array([[1.,2.],[-.3,.8]]);s=m.codec()[2]
        close(m.decode(z,undo_scale=False)-m.MEAN,s*(m.decode(z)-m.MEAN),atol=1e-14)
    def test_exact_reverse_sampler_moments(self):
        z=m.latent_sample();v=m.codec()[1]*m.codec()[2]**2;n=len(z)
        self.assertTrue(np.all(abs(z.mean(axis=0))<5*np.sqrt(v/n)))
        self.assertTrue(np.all(abs(z.var(axis=0)-v)<5*v*np.sqrt(2/(n-1))))
    def test_attention_hand_calculation(self):
        y,w=m.attention([[1.,0]],[[1.,0],[0.,1]],np.eye(2),np.eye(2),np.eye(2));p=np.exp(1/np.sqrt(2));close(w,[[p/(1+p),1/(1+p)]]);close(y,w)
    def test_invalid_codec_and_image_shape(self):
        for rank in [0,5,True]:
            with self.assertRaises(ValueError):m.codec(rank)
        with self.assertRaises(ValueError):m.encode([[1,2]])
        with self.assertRaises(ValueError):m.decode([[1,2,3]])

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
