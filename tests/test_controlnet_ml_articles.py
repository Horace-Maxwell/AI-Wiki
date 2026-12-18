"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='controlnet';FORMULAS=7;CODE_LINES=38;name='controlnet';KIND="concept"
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

class ControlNet(unittest.TestCase):
    def test_all_sixteen_gradients_initial_and_active(self):
        x,c=m.dataset();target=np.tanh(x@m.BASE)+.3*x+.6*c
        for theta in [m.initial(),m.initial()+np.random.default_rng(8).normal(scale=.15,size=16)]:close(m.objective(theta,x,c,target)[1],fd(lambda p:m.objective(p,x,c,target)[0],theta),atol=1e-8,rtol=1e-5)
    def test_zero_initial_output_exactly_preserves_base(self):
        x,c=m.dataset();np.testing.assert_array_equal(m.output(m.initial(),x,c),np.tanh(x@m.BASE))
    def test_gradient_gate_opens_in_sequence(self):
        x,c=m.dataset();target=np.tanh(x@m.BASE)+.3*x+.6*c;theta=m.initial();g=m.objective(theta,x,c,target)[1];close(g[:10],0);self.assertGreater(np.linalg.norm(g[10:]),.1)
        g2=m.objective(theta-.1*g,x,c,target)[1];self.assertGreater(np.linalg.norm(g2[:6]),0);self.assertGreater(np.linalg.norm(g2[6:10]),0)
    def test_zero_gradient_counterexample_is_exact_batch_cancellation(self):
        x,c=m.dataset();target=np.tanh(x@m.BASE)+.6*c;loss,g,_=m.objective(m.initial(),x,c,target);self.assertAlmostEqual(loss,.18);close(g,0,atol=1e-16)
        hidden=np.tanh(x@m.BASE);close(hidden.T@c,0,atol=1e-15);self.assertTrue(np.any(hidden!=0));self.assertTrue(np.any(c!=0))
    def test_training_and_frozen_base_bytes(self):
        old=m.BASE.copy();theta,history,_=m.train();np.testing.assert_array_equal(m.BASE,old);self.assertLess(history[-1],1e-10);self.assertTrue(np.all(np.diff(history)<0))
    def test_disable_branch_not_same_as_zero_condition(self):
        x,c=m.dataset();theta,_,_=m.train();base=np.tanh(x@m.BASE);close(m.output(theta,x,c,0),base,atol=0);self.assertGreater(np.max(abs(m.output(theta,x,np.zeros_like(c))-base)),.1)
    def test_control_strength_is_residual_scaling(self):
        x,c=m.dataset();theta=m.initial()+np.random.default_rng(1).normal(scale=.1,size=16);base=m.output(theta,x,c,0);one=m.output(theta,x,c,1);close(m.output(theta,x,c,1.5)-base,1.5*(one-base))
    def test_single_example_breaks_cancellation(self):
        x,c=m.dataset();target=np.tanh(x@m.BASE)+.6*c;g=m.objective(m.initial(),x[:1],c[:1],target[:1])[1];self.assertGreater(np.linalg.norm(g[10:]),0)
    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):m.train(-1)
        with self.assertRaises(ValueError):m.output(m.initial(),*m.dataset(),strength=np.nan)
        with self.assertRaises(ValueError):m.objective(np.zeros(15),*m.dataset(),np.zeros((16,2)))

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
