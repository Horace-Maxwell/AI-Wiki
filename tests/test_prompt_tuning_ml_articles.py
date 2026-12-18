"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='prompt-tuning';FORMULAS=7;CODE_LINES=41;name='softprompt';KIND="concept"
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
class SoftPrompt(unittest.TestCase):
 def test_all_prompt_gradients(self):
  w=m.frozen();p=np.array([[.2,-.1,.4],[-.2,.3,.6]]);x=np.array([[.2,.4,-.1],[1.,-.5,.3]]);target=np.array([[.7,.3],[.2,.8]]);_,g=m.objective(p,x,target,w)
  for k in np.ndindex(p.shape):
   old=p[k];p[k]=old+1e-5;hi=m.objective(p,x,target,w)[0];p[k]=old-1e-5;lo=m.objective(p,x,target,w)[0];p[k]=old;self.assertAlmostEqual(g[k],(hi-lo)/2e-5,places=8)
 def test_frozen_weights_and_live_gradient(self):
  r=m.demo();self.assertTrue(r['weights_unchanged']);self.assertGreater(r['gradient_norm'],.001);self.assertEqual(r['trainable'],6);self.assertEqual(r['frozen_parameters'],33)
 def test_kl_reduction(self):
  r=m.demo();self.assertGreater(r['trace'][0]['kl'],.002);self.assertLess(r['trace'][-1]['kl'],r['trace'][0]['kl']/50);self.assertTrue(np.all(np.diff([x['loss'] for x in r['trace']])<0))
 def test_position_and_prompt_permutation(self):
  w=m.frozen();p=np.array([[1.,-.5,.7],[-.7,.6,1.2]]);x=np.ones((1,3));a,_=m.forward(p,x,w);b,_=m.forward(p[::-1],x,w);self.assertGreater(np.max(abs(a-b)),1e-6)
 def test_zero_prompt_and_probability_simplex(self):
  x=np.eye(3);p,c=m.forward(np.empty((0,3)),x,m.frozen());np.testing.assert_allclose(p.sum(axis=1),1);self.assertTrue(np.all(p>0));np.testing.assert_array_equal(c['a'],np.ones((3,1)))
 def test_no_gradient_updates_are_not_learning(self):
  p,initial,w,x,target,h=m.train(0);np.testing.assert_array_equal(p,initial);self.assertEqual(len(h),1);self.assertAlmostEqual(m.objective(p,x,target,w)[0],h[0]['loss'])
 def test_invalid(self):
  for p in [np.zeros((5,3)),np.zeros((2,2)),np.full((1,3),np.nan)]:
   with self.assertRaises(ValueError):m.forward(p,np.ones((1,3)),m.frozen())
  with self.assertRaises(ValueError):m.objective(np.ones((1,3)),np.ones((1,3)),np.array([[.2,.2]]),m.frozen())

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
