"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='in-context-learning';FORMULAS=7;CODE_LINES=33;name='context';KIND='concept'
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


from decimal import Decimal


class Context(unittest.TestCase):
    def test_hand_posterior(self):
        d=m.infer([[0,1]],2);self.assertEqual(d['support'],5);self.assertAlmostEqual(d['mean'],1);self.assertAlmostEqual(d['task_variance'],8)
        np.testing.assert_allclose(d['posterior'],[.2 if b==1 else 0 for a,b in m.HYPOTHESES])
    def test_identification_and_duplicate(self):
        a=m.infer([[0,1]],2);b=m.infer([[0,1],[0,1]],2);self.assertEqual(a,b)
        c=m.infer([[0,1],[1,3]],2);self.assertEqual((c['mean'],c['task_variance'],c['support']),(5,0,1))
    def test_independent_squared_risk(self):
        d=m.infer([[0,1]],2);values=[2*a+1 for a in range(-2,3)]
        for estimate in [-3,0,1,3,5]:self.assertAlmostEqual(sum((v-estimate)**2 for v in values)/5,8+(estimate-1)**2)
    def test_order_and_fixed_family(self):
        before=m.HYPOTHESES;self.assertEqual(m.infer([[0,1],[1,3]],2),m.infer([[1,3],[0,1]],2));self.assertIs(m.HYPOTHESES,before)
    def test_noisy_likelihood_ratio(self):
        d=m.infer([[0,1],[1,2.8]],2,.5);h=m.HYPOTHESES;i=h.index((2,1));j=h.index((1,1))
        self.assertAlmostEqual(d['posterior'][i]/d['posterior'][j],math.exp((.8**2-.2**2)/(.5)))
        self.assertAlmostEqual(d['predictive_variance']-d['task_variance'],.25)
    def test_zero_evidence(self):
        for c in [[[0,7]],[[0,1],[0,0]]]:
            with self.assertRaises(ValueError):m.infer(c,2)
    def test_invalid_and_prior(self):
        for c,q,s in [([[1]],2,0),([[0,np.nan]],2,0),([],np.inf,0),([],2,-1),([],2,1e-300)]:
            with self.assertRaises(ValueError):m.infer(c,q,s)
        d=m.infer([],2);self.assertAlmostEqual(d['mean'],0);self.assertAlmostEqual(d['task_variance'],26/3)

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
        correction=json.loads((ROOT/'editorial/corrections/013g-english-spacing/manifest.json').read_text())
        item=correction['files'][str(Path(__file__).relative_to(ROOT))]
        self.assertEqual((FOLDER/Path(__file__).name).read_bytes(),(ROOT/item['original']).read_bytes())
        self.assertEqual(hashlib.sha256(later_animation.frozen_form(__file__).encode()).hexdigest(),item['after'])
        review=json.loads((ROOT/'src/data/reviews.json').read_text())[TOPIC]
        self.assertEqual(review['kind'],'ai-technical-check')
        self.assertEqual({s['source'] for s in review['sourceChecks']},set(front(read('en'))['sources']))
        for locale in ('en','zh'):
            frozen=(FOLDER/f'{locale}.mdx').read_text()
            if locale=='en':
                item=correction['files'][f'src/content/articles/en/{TOPIC}.mdx']
                self.assertEqual(hashlib.sha256(frozen.encode()).hexdigest(),item['before'])
                expected=frozen
                for offset in reversed(item['insertedSpaceOffsets']):expected=expected[:offset]+' '+expected[offset:]
                self.assertEqual(expected,read(locale))
                self.assertEqual(hashlib.sha256(read(locale).encode()).hexdigest(),item['after'])
            else:self.assertEqual(frozen,read(locale))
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
