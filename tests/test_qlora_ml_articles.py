"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='qlora';FORMULAS=7;CODE_LINES=45;name='quantized';KIND="concept"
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
class Quantized(unittest.TestCase):
 def test_codebook_and_exact_entries(self):
  self.assertEqual(len(m.NF4),16);self.assertTrue(np.all(np.diff(m.NF4)>0));self.assertEqual(m.NF4[7],0);a=m.encode(m.NF4,16);np.testing.assert_array_equal(m.decode(a),m.NF4);self.assertEqual(a['packed'].tolist(),[16,50,84,118,152,186,220,254])
 def test_odd_partial_and_zero_blocks(self):
  for n in [1,7,8,9]:
   a=m.encode(np.zeros(n),8);self.assertEqual(a['packed'].nbytes,(n+1)//2);np.testing.assert_array_equal(m.decode(a),0)
  a=m.encode([0.,.2,1.,-.4,-1.],3);self.assertEqual(len(a['scales']),2);self.assertEqual(m.decode(a).shape,(5,))
 def test_quantization_nearest_oracle(self):
  w=np.random.default_rng(2).normal(size=(3,5));s=m.encode(w,4);d=m.decode(s).ravel()
  for i,v in enumerate(w.ravel()):
   scale=s['scales'][i//4];self.assertAlmostEqual(abs(d[i]-v),min(abs(scale*q-v) for q in m.NF4),places=14)
 def test_scale_proxy_and_accounting(self):
  codes,mean,radius,out=m.quantize_scales([1.,1.,1.]);np.testing.assert_array_equal(codes,0);np.testing.assert_array_equal(out,1.)
  x=np.array([.3,.7,1.9]);c,center,r,o=m.quantize_scales(x);self.assertLessEqual(max(abs(x-o)),r/254+1e-14)
  self.assertEqual(4+8/64+32/16384,4.126953125)
 def test_quantized_base_factor_gradient(self):
  rng=np.random.default_rng(3);base=m.decode(m.encode(rng.normal(size=(3,3)),4));a=rng.normal(size=(1,3));b=rng.normal(size=(3,1));x=np.eye(3);y=rng.normal(size=(3,3));loss,ga,gb=m.objective(a,b,base,x,y)
  for arr,g in [(a,ga),(b,gb)]:
   for k in np.ndindex(arr.shape):
    old=arr[k];arr[k]=old+1e-5;hi=m.objective(a,b,base,x,y)[0];arr[k]=old-1e-5;lo=m.objective(a,b,base,x,y)[0];arr[k]=old;self.assertAlmostEqual(g[k],(hi-lo)/2e-5,places=8)
 def test_training_frozen_and_svd_bound(self):
  r=m.demo();self.assertTrue(r['frozen']);self.assertEqual(r['packed_bytes'],18);self.assertLess(r['final_loss'],r['initial_loss']/10);self.assertAlmostEqual(r['final_loss'],r['rank2_oracle_loss'],places=9)
 def test_invalid(self):
  for x,b in [([],8),([np.nan],8),([1],0),([1],True)]:
   with self.assertRaises(ValueError):m.encode(x,b)
  with self.assertRaises(ValueError):m.quantize_scales([-1])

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
