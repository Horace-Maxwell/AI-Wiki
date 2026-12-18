"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='structured-output';FORMULAS=4;CODE_LINES=84;name='structured';KIND='engineering'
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


class Structured(unittest.TestCase):
    def test_layer_counts_and_monotonicity(self):
        d=m.demo();self.assertEqual(d['counts'],dict(parse=11,schema=6,arithmetic=5,evidence=2));self.assertEqual(d['total_cases'],14)
        for v in d['results'].values():self.assertGreaterEqual(v['parse'],v['schema']);self.assertGreaterEqual(v['schema'],v['arithmetic']);self.assertGreaterEqual(v['arithmetic'],v['evidence'])
    def test_json_integer_is_not_python_bool(self):
        d=m.demo();self.assertTrue(d['results']['exact_decimal']['evidence']);self.assertFalse(d['results']['boolean']['schema']);self.assertFalse(d['results']['fraction']['schema'])
    def test_duplicate_and_nonfinite_and_size(self):
        for s in ['{"x":1,"x":2}','{"x":NaN}','{"x":Infinity}','{"x":1e9999}', '{"a":1e9999999999999999999999999}', '"'+'a'*4097+'"','['*1100+'0'+']'*1100]:
            with self.assertRaises(ValueError):m.parse(s)
        self.assertFalse(m.inspect('{"a":1e9999999999999999999999999}')["parse"])
        self.assertIsInstance(m.parse('['*16+'0'+']'*16),list)
        with self.assertRaises(ValueError):m.parse('['*17+'0'+']'*17)
    def test_schema_arithmetic_and_truth_differ(self):
        r=m.demo()['results'];self.assertTrue(r['wrong_total']['schema']);self.assertFalse(r['wrong_total']['arithmetic']);self.assertTrue(r['wrong_price']['arithmetic']);self.assertFalse(r['wrong_price']['evidence']);self.assertTrue(r['unknown_item']['arithmetic']);self.assertFalse(r['unknown_item']['evidence'])
    def test_exact_over_28_digits(self):
        s='{"item":"clip","quantity":3,"unit_price":0.100000000000000000000000000001,"total":0.300000000000000000000000000003,"currency":"USD"}'
        self.assertTrue(m.inspect(s)['arithmetic']);self.assertFalse(m.inspect(s)['evidence']);self.assertFalse(m.inspect(s.replace('000003','000004'))['arithmetic'])
        self.assertEqual(Fraction(m.parse('0.10'))*3,Fraction(m.parse('0.30')))
    def test_retry_budget_and_first_success(self):
        d=m.demo();self.assertEqual(d['retry_success']['attempts'],2);self.assertTrue(d['retry_success']['accepted']);self.assertFalse(d['retry_exhausted']['accepted']);self.assertEqual(d['retry_exhausted']['attempts'],2);self.assertFalse(m.bounded_retry([])['accepted'])
        with self.assertRaises(ValueError):m.bounded_retry([],True)
    def test_schema_explicit_fields_and_bounds(self):
        good=m.parse(m.demo()['cases']['valid'])
        for k,v in [('quantity',0),('quantity',11),('item',''),('total',Decimal('NaN')),('currency','GBP')]:
            bad=good.copy();bad[k]=v;self.assertFalse(m.schema_valid(bad))
        self.assertFalse(m.schema_valid({**good,'extra':1}));self.assertFalse(m.schema_valid([]))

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
