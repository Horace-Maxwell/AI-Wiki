"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='two-tower-models';FORMULAS=7;CODE_LINES=64;name='towers';KIND='concept'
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

class TwoTower(unittest.TestCase):
    def test_all_weight_gradients(self):
        u=np.array([[1.,.2],[-.3,.8]]);i=np.array([[.5,1.],[-.5,.4],[1.,-.2]]);rng=np.random.default_rng(3);model=tuple(rng.normal(0,.2,(3,2)) for _ in range(2));targets=[0,2]
        _,g=article_module.objective_gradient(u,i,targets,model,.07)
        for part in range(2):
            for ix in np.ndindex(model[part].shape):
                a=[w.copy() for w in model];b=[w.copy() for w in model];a[part][ix]+=1e-5;b[part][ix]-=1e-5
                fd=(article_module.objective_gradient(u,i,targets,a,.07)[0]-article_module.objective_gradient(u,i,targets,b,.07)[0])/2e-5
                self.assertAlmostEqual(fd,g[part][ix],places=8)
    def test_cached_scores_independent_loop(self):
        u,i,y=article_module.fixture();model,_=article_module.fit(u,i,y,steps=3);v,_=article_module.encode(i,model[1]);_,scores=article_module.retrieve(u,v,model[0]);q,_=article_module.encode(u,model[0]);expected=[[sum(a*b for a,b in zip(row,item)) for item in v] for row in q];np.testing.assert_allclose(scores,expected,atol=1e-12)
    def test_training(self):
        d=article_module.demo();self.assertLess(d['loss'][1],.21);self.assertEqual(d['top1_accuracy'],1);self.assertEqual(d['cache_max_error'],0)
    def test_both_towers_change(self):
        u,i,y=article_module.fixture();a,_=article_module.fit(u,i,y,steps=0);b,_=article_module.fit(u,i,y,steps=1)
        for x,z in zip(a,b):self.assertGreater(np.linalg.norm(z-x),0)
    def test_stale_cache_and_eligibility(self):
        d=article_module.demo();self.assertEqual(d['stale_first'],[0,1]);self.assertEqual(d['fresh_first'],[1,2]);self.assertEqual(d['eligible_first'],[1,2])
    def test_sampling_identity(self):
        x=article_module.demo()['sampling_example'];self.assertAlmostEqual(x['naive_expectation'],1.3);self.assertAlmostEqual(x['importance_expectation'],7);self.assertEqual(x['full_sum'],7)
    def test_duplicate_metadata(self):
        u,i,y=article_module.fixture();model,_=article_module.fit(u,i,y,steps=2);items=np.vstack([i[0],i[0]]);v,_=article_module.encode(items,model[1]);ids,s=article_module.retrieve(u,v,model[0]);np.testing.assert_array_equal(s[:,0],s[:,1]);self.assertEqual(ids[0],[0,1])
    def test_empty_eligible(self):
        u,i,y=article_module.fixture();model,_=article_module.fit(u,i,y,steps=0);v,_=article_module.encode(i,model[1]);ids,_=article_module.retrieve(u,v,model[0],eligible=np.zeros(len(i),bool));self.assertTrue(all(row==[] for row in ids))
    def test_invalid(self):
        u,i,y=article_module.fixture();model,_=article_module.fit(u,i,y,steps=0)
        with self.assertRaises(ValueError):article_module.objective_gradient(u,i,np.full(9,6),model)
        with self.assertRaises(ValueError):article_module.fit(u,i,y,dimension=0)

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
