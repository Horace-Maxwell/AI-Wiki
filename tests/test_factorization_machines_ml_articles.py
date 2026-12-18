"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='factorization-machines';FORMULAS=6;CODE_LINES=58;name='fm';KIND='concept'
FOLDER=ROOT/'editorial/pending-014'/TOPIC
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


article_module=m

class FactorizationMachines(unittest.TestCase):
    def test_pair_sum_identity(self):
        rng=np.random.default_rng(2);x=rng.normal(size=(5,4));m=(.3,rng.normal(size=4),rng.normal(size=(4,2)))
        expected=[m[0]+row@m[1]+sum(float(m[2][i]@m[2][j])*row[i]*row[j] for i in range(4) for j in range(i+1,4)) for row in x]
        np.testing.assert_allclose(article_module.predict(x,m),expected,atol=1e-12)
    def test_list_gradient_input(self):
        m=(.2,np.array([.5,-.5]),np.array([[1.,2.],[2.,1.]]))
        a=article_module.objective_gradient([[1.,2.]],[1.],m);b=article_module.objective_gradient(np.array([[1.,2.]]),[1.],m)
        self.assertEqual(a[0],b[0])
        for x,y in zip(a[1],b[1]):np.testing.assert_array_equal(x,y)
    def test_hand_interaction(self):
        m=(.2,np.array([.5,-.5]),np.array([[1.,2.],[2.,1.]]));self.assertAlmostEqual(article_module.predict([[1,2]],m)[0],7.7)
    def test_all_parameter_gradients(self):
        x=np.array([[1.,0.,2.],[0.,1.,-1.],[1.,1.,0.]]);y=np.array([1.,-1.,.5]);model=(.2,np.array([.1,.2,.3]),np.arange(6,dtype=float).reshape(3,2)/10)
        loss,grads=article_module.objective_gradient(x,y,model,regularization=.07)
        for part,a in enumerate(model):
            for ix in np.ndindex(np.shape(a)):
                plus=[np.array(v,copy=True) for v in model];minus=[np.array(v,copy=True) for v in model];plus[part][ix]+=1e-5;minus[part][ix]-=1e-5
                fd=(article_module.objective_gradient(x,y,plus,.07)[0]-article_module.objective_gradient(x,y,minus,.07)[0])/2e-5
                self.assertAlmostEqual(fd,np.asarray(grads[part])[ix],places=8)
    def test_two_hot_matrix_factorization(self):
        v=np.array([[1.,2.],[-1.,.5],[.3,.4]]);x=np.array([[1.,0.,1.]])
        self.assertAlmostEqual(article_module.predict(x,(0.,np.zeros(3),v))[0],v[0]@v[2])
    def test_zero_factors_stuck(self):
        x=np.array([[1.,1.]]);m=(0.,np.zeros(2),np.zeros((2,2)));_,g=article_module.objective_gradient(x,np.array([1.]),m);np.testing.assert_equal(g[2],0)
    def test_training_and_heldout(self):
        d=article_module.demo();self.assertEqual((d['train_count'],d['test_count']),(32,8));self.assertLess(d['loss'][1],d['loss'][0]/100);self.assertLess(d['test_rmse'][1],d['test_rmse'][0]);self.assertGreater(d['test_rmse'][1],d['train_rmse'])
    def test_zero_features(self):
        np.testing.assert_equal(article_module.predict(np.zeros((2,3)),(2.,np.ones(3),np.ones((3,2)))),[2,2])
    def test_invalid(self):
        with self.assertRaises(ValueError):article_module.fit([[1]],[1],rank=0)
        with self.assertRaises(ValueError):article_module.fit([[1]],[np.nan])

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
        equivalent(self,json.loads(json.dumps(m.demo(),allow_nan=False)),json.loads((FOLDER/'example.stdout.txt').read_text()))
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
        equivalent(self,data['result'],json.loads(json.dumps(m.demo(),allow_nan=False)))
        for locale in ('en','zh'):
            text=read(locale);self.assertEqual(text.count('<figure data-generative-figure='),1)
            for suffix in ('','-mobile'):
                name=f'/examples/generative/{TOPIC}/{locale}{suffix}.svg';self.assertIn(name,text)
                svg=ET.parse(ROOT/'public'/name.lstrip('/')).getroot();self.assertEqual(svg.attrib['role'],'img')
                for tag in ('title','desc'):self.assertTrue(svg.find('{http://www.w3.org/2000/svg}'+tag).text)

if __name__=='__main__':unittest.main()
