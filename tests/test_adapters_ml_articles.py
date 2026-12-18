"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='adapters';FORMULAS=7;CODE_LINES=34;name='adapter';KIND="concept"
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
class Adapter(unittest.TestCase):
 def test_evaluation_grid_overlap_is_explicit(self):
  p,training,y,history=m.train(0)
  grid=np.array([(a,b) for a in np.linspace(-1,1,7) for b in np.linspace(-1,1,7)])
  self.assertEqual(len(grid),49);self.assertEqual(len(set(map(tuple,training)) & set(map(tuple,grid))),9)
  self.assertIn('all nine training points among its 49 points',read('en'))
  self.assertIn('49点中包含全部9个训练点',read('zh'))

 def test_identity_and_gradient_asymmetry(self):
  p=m.initialize();x=np.array([[1.,2.],[-1.,.3]]);y=x+.2;v,_=m.forward(p,x);np.testing.assert_array_equal(v,x);_,g=m.objective(p,x,y);np.testing.assert_array_equal(g['d'],0);self.assertGreater(np.linalg.norm(g['u']),0)
 def test_all_parameter_gradients(self):
  p=m.initialize(zero_up=False);x=np.array([[.2,.5],[.7,-1.]]);y=x-.3;_,g=m.objective(p,x,y)
  for name,a in p.items():
   for k in np.ndindex(a.shape):
    old=a[k];a[k]=old+1e-5;hi=m.objective(p,x,y)[0];a[k]=old-1e-5;lo=m.objective(p,x,y)[0];a[k]=old;self.assertAlmostEqual(g[name][k],(hi-lo)/2e-5,places=8)
 def test_input_jacobian(self):
  p=m.teacher();x=np.array([.3,-.4]);j=m.jacobian(p,x)
  for k in range(2):
   h=np.zeros(2);h[k]=1e-5;hi,_=m.forward(p,(x+h)[None,:]);lo,_=m.forward(p,(x-h)[None,:]);np.testing.assert_allclose(j[:,k],((hi-lo)/2e-5)[0],atol=1e-9)
 def test_training_beats_affine_and_grid(self):
  r=m.demo();self.assertLess(r['trace'][-1]['loss'],1e-6);self.assertLess(r['grid_loss'],1e-6);self.assertGreater(r['affine_training_loss'],.005)
 def test_nonlinearity_blocks_affine_merge(self):
  r=m.demo();self.assertGreater(r['nonaffinity'],.1)
  p=m.teacher();p['u']*=0;p['bu']*=0;np.testing.assert_array_equal(m.jacobian(p,np.zeros(2)),np.eye(2))
 def test_parameter_count(self):
  p=m.initialize();self.assertEqual(sum(v.size for v in p.values()),2*2*1+2+1);self.assertEqual(2*768*64+768+64,99136)
 def test_determinism_and_bounds(self):
  a,_,_,ha=m.train(0);b=m.initialize()
  for k in a:np.testing.assert_array_equal(a[k],b[k])
  self.assertEqual(len(ha),1)
  with self.assertRaises(ValueError):m.train(True)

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
        correction=json.loads((ROOT/'editorial/corrections/013d-adapter-grid-scope/manifest.json').read_text())
        item=correction['files'][str(Path(__file__).relative_to(ROOT))]
        self.assertEqual((FOLDER/Path(__file__).name).read_bytes(),(ROOT/item['original']).read_bytes())
        self.assertEqual(hashlib.sha256(later_animation.frozen_form(__file__).encode()).hexdigest(),item['after'])
        review=json.loads((ROOT/'src/data/reviews.json').read_text())[TOPIC]
        self.assertEqual(review['kind'],'ai-technical-check')
        self.assertEqual({s['source'] for s in review['sourceChecks']},set(front(read('en'))['sources']))
        for locale in ('en','zh'):
            frozen=(FOLDER/f'{locale}.mdx').read_text()
            item=correction['files'][f'src/content/articles/{locale}/adapters.mdx'];before,after=item['replacement']
            self.assertEqual(frozen.count(before),1);self.assertEqual(frozen.replace(before,after,1),read(locale))
            self.assertEqual(hashlib.sha256(read(locale).encode()).hexdigest(),item['after'])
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
