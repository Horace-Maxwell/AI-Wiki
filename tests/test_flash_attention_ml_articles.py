"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='flash-attention';FORMULAS=7;CODE_LINES=53;name='flash_blocks';KIND='concept'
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

import contextlib,io

def actual_output():
    output=io.StringIO()
    with contextlib.redirect_stdout(output):m.main()
    return json.loads(output.getvalue())

def other_article(topic):
    path=ROOT/f'src/content/articles/en/{topic}.mdx'
    module=types.ModuleType(topic)
    exec(compile(program(path.read_text()),str(path),'exec'),module.__dict__)
    return module

class FlashBlocks(unittest.TestCase):
    def test_partitions_masks_and_shapes(self):
        rng=np.random.default_rng(8)
        for t,s,d,v in [(7,7,3,2),(3,8,2,4),(1,1,1,1)]:
            q=rng.normal(size=(t,d));k=rng.normal(size=(s,d));values=rng.normal(size=(s,v))
            for mask in [np.ones((t,s),bool),rng.random((t,s))>.5]:
                for b in [1,2,3,20]:np.testing.assert_allclose(m.blocked(q,k,values,mask,b)[0],m.dense(q,k,values,mask),atol=1e-13)
    def test_extreme_stable(self):
        q=np.array([[1.]]);k=np.array([[1000.],[999.],[-1000.]]);v=np.array([[3.],[7.],[9.]])
        out,info=m.blocked(q,k,v,np.ones((1,3),bool),1)
        self.assertAlmostEqual(out[0,0],(3+7/np.e)/(1+1/np.e),places=13)
        self.assertTrue(np.isfinite(out).all())
    def test_masked_tiles_and_rows(self):
        q=np.ones((2,2));k=np.ones((4,2));v=np.arange(8.).reshape(4,2);mask=np.array([[0,0,1,0],[0,0,0,0]],bool)
        out,info=m.blocked(q,k,v,mask,2);np.testing.assert_array_equal(out[0],v[2]);np.testing.assert_array_equal(out[1],[0,0])
        self.assertEqual(info['traces'][1],[])
    def test_online_trace(self):
        q=np.array([[1.]]);k=np.array([[0.],[np.log(2)],[np.log(4)]]);v=np.array([[1.],[3.],[8.]])
        out,info=m.blocked(q,k,v,np.ones((1,3),bool),1)
        self.assertAlmostEqual(out[0,0],39/7)
        trace=info['traces'][0];self.assertAlmostEqual(trace[-1]['normalizer'],7/4)
        self.assertAlmostEqual(trace[1]['output'][0],7/3)
    def test_permutation_invariance(self):
        rng=np.random.default_rng(7);q=rng.normal(size=(2,3));k=rng.normal(size=(5,3));v=rng.normal(size=(5,2));mask=np.ones((2,5),bool);perm=[3,1,4,0,2]
        np.testing.assert_allclose(m.blocked(q,k,v,mask,2)[0],m.blocked(q,k[perm],v[perm],mask,2)[0],atol=1e-14)
    def test_live_scores_and_invalid(self):
        q=np.ones((3,2));k=np.ones((9,2));v=k.copy();mask=np.ones((3,9),bool)
        self.assertEqual(m.blocked(q,k,v,mask,2)[1]['peak_score_elements'],2)
        with self.assertRaises(ValueError):m.blocked(q,k,v,mask,0)
        q[0,0]=np.nan
        with self.assertRaises(ValueError):m.blocked(q,k,v,mask,2)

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
        equivalent(self,actual_output(),json.loads((FOLDER/'example.stdout.txt').read_text()))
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
        equivalent(self,data['result'],actual_output())
        for locale in ('en','zh'):
            text=read(locale);self.assertEqual(text.count('<figure data-generative-figure='),1)
            for suffix in ('','-mobile'):
                name=f'/examples/generative/{TOPIC}/{locale}{suffix}.svg';self.assertIn(name,text)
                svg=ET.parse(ROOT/'public'/name.lstrip('/')).getroot();self.assertEqual(svg.attrib['role'],'img')
                for tag in ('title','desc'):self.assertTrue(svg.find('{http://www.w3.org/2000/svg}'+tag).text)

if __name__=='__main__':unittest.main()
