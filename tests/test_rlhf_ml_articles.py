"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='rlhf';FORMULAS=7;CODE_LINES=102;name='rlhf';KIND="concept"
FOLDER=ROOT/'editorial/pending-013'/TOPIC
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

def finite_gradient(fn, x, step=1e-6):
    g=np.zeros_like(x)
    for i in range(len(x)):
        plus=x.copy();minus=x.copy();plus[i]+=step;minus[i]-=step
        g[i]=(fn(plus)-fn(minus))/(2*step)
    return g

class RLHF(unittest.TestCase):
    def test_gradient(self):
        q=np.array([.6,.3,.1]);r=np.array([1.,0.,-1.]);s=np.array([.1,-.3,.7])
        np.testing.assert_allclose(m.objective_grad(s,q,r,.7)[1],finite_gradient(lambda x:m.objective_grad(x,q,r,.7)[0],s),atol=2e-10)
    def test_oracle_known_fraction(self):
        q=np.array([.6,.3,.1]);r=np.array([np.log(4),0,-np.log(4)])
        np.testing.assert_allclose(m.policy_for_reward(q,r,1),np.array([96,12,1])/109)
    def test_oracle_stationary(self):
        q=np.array([.6,.3,.1]);r=np.array([1.,0.,-1.]);p=m.policy_for_reward(q,r,.7)
        np.testing.assert_allclose(m.objective_grad(np.log(p),q,r,.7)[1],0,atol=2e-15)
    def test_objective_gap_is_kl(self):
        q=np.array([.6,.3,.1]);r=np.array([1.,0.,-1.]);b=.7;p=np.array([.2,.5,.3]);star=m.policy_for_reward(q,r,b)
        optimum=m.objective_grad(np.log(star),q,r,b)[0];value=m.objective_grad(np.log(p),q,r,b)[0]
        self.assertAlmostEqual(optimum-value,b*float(p@np.log(p/star)),places=13)
    def test_training_and_finite_step_gap(self):
        results=m.demo()['results'];self.assertLess(results[0]['max_error'],1e-12);self.assertLess(results[1]['max_error'],1e-6)
        self.assertGreater(results[2]['max_error'],1e-4);self.assertLess(results[2]['max_error'],1e-3)
        for r in results:self.assertTrue(all(b[1]>=a[1]-1e-14 for a,b in zip(r['trace'],r['trace'][1:])))
    def test_reward_shift(self):
        q=np.array([.6,.3,.1]);r=np.array([1.,0.,-1.]);np.testing.assert_allclose(m.policy_for_reward(q,r,1),m.policy_for_reward(q,r+500,1),atol=1e-14)
    def test_reference_and_beta_domain(self):
        for q,b in [(np.array([1.,0.,0.]),1),(np.array([.6,.3,.1]),0),(np.array([.6,.3,.1]),float('nan'))]:
            with self.assertRaises(ValueError):m.policy_for_reward(q,np.zeros(3),b)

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
