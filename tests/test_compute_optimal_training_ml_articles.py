"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='compute-optimal-training';FORMULAS=7;CODE_LINES=70;name='compute_budget';KIND='concept'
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

class ComputeBudget(unittest.TestCase):
    def test_closed_form_hand_case(self):
        r=m.training_optimum(60000)
        self.assertAlmostEqual(r['n'],400/9);self.assertAlmostEqual(r['d'],225)
        self.assertAlmostEqual(r['loss'],2.2)
        self.assertAlmostEqual(m.A/r['n']**m.ALPHA,m.B/r['d']**m.BETA)

    def test_stationary_and_dense_grid_minimum(self):
        r=m.training_optimum(60000);z=math.log(r['n']);h=1e-5
        f=lambda x:m.loss(math.exp(x),10000/math.exp(x))
        self.assertAlmostEqual((f(z+h)-f(z-h))/(2*h),0,places=8)
        self.assertGreater((f(z+h)-2*f(z)+f(z-h))/h**2,0)
        grid=np.exp(np.linspace(0,math.log(10000),2001))
        self.assertLessEqual(r['loss'],min(m.loss(n,10000/n) for n in grid)+1e-12)

    def test_caps_and_unused_budget(self):
        self.assertEqual(m.training_optimum(60000,nmax=20)['n'],20)
        self.assertEqual(m.training_optimum(60000,dmax=100)['d'],100)
        r=m.training_optimum(60000,20,100)
        self.assertEqual((r['n'],r['d'],r['used'],r['unspent']),(20,100,12000,48000))

    def test_budget_exponents(self):
        a,b=m.training_optimum(60000),m.training_optimum(240000)
        self.assertAlmostEqual(b['n']/a['n'],2);self.assertAlmostEqual(b['d']/a['d'],2)
        self.assertAlmostEqual((b['loss']-m.E)/(a['loss']-m.E),1/math.sqrt(2))

    def test_lifetime_budget_and_independent_grid(self):
        for demand in [0,100,500]:
            r=m.lifetime_optimum(60000,demand)
            self.assertAlmostEqual(r['training']+r['inference'],60000,places=7)
            grid=np.geomspace(1,60000/(6+2*demand),3001)
            values=[m.loss(n,(60000-2*n*demand)/(6*n)) for n in grid]
            self.assertLessEqual(r['loss'],min(values)+1e-10)
        self.assertAlmostEqual(m.lifetime_optimum(60000,0)['n'],400/9,places=4)
        self.assertLess(m.lifetime_optimum(60000,500)['n'],m.training_optimum(60000)['n'])

    def test_boundaries_and_rejections(self):
        self.assertEqual(m.training_optimum(6)['n'],1)
        self.assertEqual(m.lifetime_optimum(206,100)['d'],1)
        for args in [(5,), (60000,0), (60000,math.nan)]:
            with self.assertRaises(ValueError):m.training_optimum(*args)
        with self.assertRaises(ValueError):m.lifetime_optimum(10,100)
        with self.assertRaises(ValueError):m.loss(0,1)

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
