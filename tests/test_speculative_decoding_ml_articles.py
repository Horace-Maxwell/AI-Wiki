"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='speculative-decoding';FORMULAS=8;CODE_LINES=81;name='speculative';KIND="concept"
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

from collections import defaultdict
class Speculative(unittest.TestCase):
    def test_hand_correction(self):
        a,r=m.correction([.5,.3,.2],[.2,.5,.3]);np.testing.assert_allclose(a,[.2,.3,.2]);np.testing.assert_allclose(r,[1,0,0]);np.testing.assert_allclose(a+.3*r,[.5,.3,.2])
    def test_all_small_distributions(self):
        rows=[np.array(x)/4 for x in itertools.product(range(5),repeat=3) if sum(x)==4]
        for p in rows:
            for q in rows:
                a,r=m.correction(p,q);beta=sum(a)
                np.testing.assert_allclose(a if r is None else a+(1-beta)*r,p,atol=1e-15)
                self.assertAlmostEqual(beta,1-sum(abs(p-q))/2)
    def test_exact_actual_multistep_branches(self):
        target,draft=m.models()
        class Choices:
            def __init__(self,choices,uniforms):self.choices=iter(choices);self.uniforms=iter(uniforms)
            def choice(self,n,p):
                x=next(self.choices);assert p[x]>0;return x
            def random(self):return next(self.uniforms)
        def expand(prefix,mass,result):
            if len(prefix)>=3:result[tuple(prefix[:3])]+=mass;return
            for guess in itertools.product(range(3),repeat=2):
                qs=[m.probabilities(draft,prefix+list(guess[:i])) for i in range(2)]
                ps=[m.probabilities(target,prefix+list(guess[:i])) for i in range(3)]
                proposal=math.prod(qs[i][guess[i]] for i in range(2));accept=[min(1,ps[i][guess[i]]/qs[i][guess[i]]) for i in range(2)]
                for stop in range(3):
                    branch=proposal*math.prod(accept[:stop])*(1-accept[stop] if stop<2 else 1)
                    if branch==0:continue
                    residual=np.maximum(ps[stop]-qs[stop],0) if stop<2 else ps[2].copy();residual/=sum(residual)
                    for extra in range(3):
                        if residual[extra]==0:continue
                        uniforms=[0.]*stop+([(1+accept[stop])/2] if stop<2 else [])
                        emitted,n=m.step(prefix,target,draft,2,Choices(list(guess)+[extra],uniforms))
                        self.assertEqual(n,stop);self.assertEqual(emitted,list(guess[:stop])+[extra])
                        expand(prefix+emitted,mass*branch*residual[extra],result)
        result=defaultdict(float);expand([],1.,result);self.assertAlmostEqual(sum(result.values()),1)
        for path in itertools.product(range(3),repeat=3):
            p=target[0][path[0]]*target[1][path[0],path[1]]*target[1][path[1],path[2]]
            self.assertAlmostEqual(result[path],p,places=13)
    def test_equal_and_disjoint_support(self):
        a,r=m.correction([.5,.5],[.5,.5]);self.assertIsNone(r)
        a,r=m.correction([1,0],[0,1]);self.assertEqual(sum(a),0);np.testing.assert_array_equal(r,[1,0])
    def test_empirical_and_prefix_length(self):
        r=m.demo();self.assertLess(max(abs(np.array(r['last_target'])-r['last_empirical'])),.035)
        p,q=m.models();x,stats=m.generate(p,q,1,8,np.random.default_rng(3));self.assertEqual(len(x),1)
    def test_cost_conditions(self):
        self.assertAlmostEqual(m.ideal_gain(.7,2,.1),(1+.7+.49)/1.2)
        self.assertAlmostEqual(m.ideal_gain(1,2,.1),3/1.2)
        self.assertLess(m.ideal_gain(.1,2,.5),1)
    def test_invalid(self):
        for p in [[.2,.2],[-.1,1.1],[np.nan],[[]]]:
            with self.assertRaises(ValueError):m.distribution(p)
        with self.assertRaises(ValueError):m.ideal_gain(.7,2,float('nan'))
        with self.assertRaises(ValueError):m.step([], *m.models(),0,np.random.default_rng(0))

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
