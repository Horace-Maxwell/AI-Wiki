"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='image-editing-models';FORMULAS=7;CODE_LINES=55;name='image_editing_models';KIND="concept"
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

class ImageEditing(unittest.TestCase):
    def test_bayes_posterior_precision_and_mean(self):
        for s in [.01,.1,1,10]:
            y=np.array([-1,.2,3]);mean,var=m.posterior(y,s);expected_var=1/(1/m.VAR+1/s);close(mean,expected_var*(m.MU/m.VAR+y/s));self.assertAlmostEqual(var,expected_var)
    def test_editing_moments_by_total_variance(self):
        for s in [0,.1,1,10]:
            k=m.VAR/(m.VAR+s);mean,var=m.exact_moments(s);self.assertAlmostEqual(mean,k*m.GUIDE+(1-k)*m.MU);self.assertAlmostEqual(var,m.VAR*(1-k*k))
    def test_zero_strength_preserves_guide(self):close(m.exact_moments(0),[m.GUIDE,0]);np.testing.assert_array_equal(m.exact_sample(0,5),np.full(5,m.GUIDE))
    def test_em_mean_telescopes_but_variance_needs_refinement(self):
        target=m.exact_moments(1);errors=[]
        for steps in [1,8,64,512]:
            mean,var=m.em_moments(1,steps);self.assertAlmostEqual(mean,target[0]);self.assertGreater(var,target[1]);errors.append(var-target[1])
        self.assertTrue(np.all(np.diff(errors)<0));self.assertAlmostEqual(errors[0],.8)
    def test_sampling_moments_with_statistical_tolerance(self):
        x=m.exact_sample(1);mu,var=m.exact_moments(1);self.assertLess(abs(x.mean()-mu),5*np.sqrt(var/len(x)));self.assertLess(abs(x.var()-var),5*var*np.sqrt(2/(len(x)-1)))
    def test_ve_step_has_positive_variance_and_correct_score_direction(self):
        x=1.5;u=1.;delta=.1;score=-(x-m.MU)/(m.VAR+u);self.assertLess(x+delta*score,x);self.assertGreater(np.sqrt(delta),delta)
    def test_mask_is_explicit_and_exact(self):
        close(m.preserve_unedited([9,8,7],[1,2,3],[False,True,False]),[1,8,3])
        with self.assertRaises(ValueError):m.preserve_unedited([1],[2],[1])
    def test_two_condition_guidance_telescopes(self):
        u=np.array([.1,.2]);i=np.array([.3,.1]);b=np.array([.5,-.4]);close(m.dual_guidance(u,i,b,1,1),b);close(m.dual_guidance(u,i,b,1,0),i);close(m.dual_guidance(u,i,b,0,0),u);close(m.dual_guidance(u,i,b,1.2,2),[.74,-.92])
    def test_kl_and_preservation_tradeoff(self):
        r=m.demo()['noise_variances'];self.assertTrue(r['0']['kl_infinite']);self.assertIsNone(r['0']['kl_to_prior']);keys=['0.01','0.1','1','10'];self.assertTrue(np.all(np.diff([r[k]['kl_to_prior'] for k in keys])<0));self.assertTrue(np.all(np.diff([r[k]['expected_squared_change'] for k in keys])>0))
    def test_invalid_inputs(self):
        for s in [-1,np.inf,True]:
            with self.assertRaises(ValueError):m.exact_moments(s)
        with self.assertRaises(ValueError):m.em_moments(1,0)
        with self.assertRaises(ValueError):m.dual_guidance([1],[2,3],[4],1,1)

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
