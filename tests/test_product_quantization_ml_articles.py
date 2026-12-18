"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='product-quantization';FORMULAS=6;CODE_LINES=79;name='pq';KIND='concept'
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

class PQ(unittest.TestCase):
 def test_hand_codebook(self):
  books=np.array([[[0.],[2.]],[[0.],[4.]]]);x=np.array([[.1,3.8],[1.9,.1]]);codes=article_module.encode(x,books)
  np.testing.assert_array_equal(codes,[[0,1],[1,0]]);np.testing.assert_allclose(article_module.adc([1,1],codes,books),[10,2]);np.testing.assert_allclose(article_module.adc([1,1],codes,books,True),[16,4])
 def test_lookup_equals_decode(self):
  train,x,q=article_module.fixture();books,_=article_module.fit(train,4);codes=article_module.encode(x,books);decoded=article_module.decode(codes,books)
  for query in q:np.testing.assert_allclose(article_module.adc(query,codes,books),article_module.squared(query[None,:],decoded)[0],rtol=1e-12,atol=1e-12)
  from unittest.mock import patch
  with patch.object(article_module,'decode',side_effect=AssertionError('ADC must not reconstruct database')):self.assertEqual(len(article_module.adc(q[0],codes,books)),len(x))
 def test_lloyd_nonincrease(self):
  train,_,_=article_module.fixture();_,histories=article_module.fit(train,4)
  for history in histories:self.assertTrue(np.all(np.diff(history)<=1e-10))
 def test_distortion_decomposes(self):
  train,x,_=article_module.fixture();books,_=article_module.fit(train,4);decoded=article_module.decode(article_module.encode(x,books),books)
  self.assertAlmostEqual(np.sum((x-decoded)**2),sum(np.sum((a-b)**2) for a,b in zip(np.split(x,4,axis=1),np.split(decoded,4,axis=1))))
 def test_triangle_bound(self):
  train,x,q=article_module.fixture();books,_=article_module.fit(train,4);codes=article_module.encode(x,books);error=np.linalg.norm(x-article_module.decode(codes,books),axis=1)
  for query in q:self.assertTrue(np.all(np.abs(np.sqrt(article_module.squared(query[None,:],x)[0])-np.sqrt(article_module.adc(query,codes,books)))<=error+1e-12))
 def test_bytes_and_quality(self):
  r=article_module.demo();self.assertEqual(r['original_database_bytes'],8192);self.assertEqual([x['code_bytes'] for x in r['rows']],[128,256,512,1024]);self.assertEqual([x['codebook_bytes'] for x in r['rows']],[512]*4);self.assertEqual([x['ideal_bits'] for x in r['rows']],[3,6,12,24]);np.testing.assert_allclose([x['adc_recall_at5'] for x in r['rows']],[.2,.36,.56,.77])
 def test_bad_input_and_identical(self):
  with self.assertRaises(ValueError):article_module.fit(np.ones((5,3)),2,2)
  books,_=article_module.fit(np.ones((5,4)),2,3);codes=article_module.encode(np.ones((2,4)),books);np.testing.assert_array_equal(article_module.decode(codes,books),np.ones((2,4)))
  with self.assertRaises(ValueError):article_module.decode([[3,0]],books)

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
