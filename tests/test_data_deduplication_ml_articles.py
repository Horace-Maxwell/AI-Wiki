"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='data-deduplication';FORMULAS=7;CODE_LINES=111;name='data_dedup';KIND='engineering'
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

class DataDedup(unittest.TestCase):
    def test_hash_collision_does_not_merge_unequal_text(self):
        rows=m.exact_groups({'a':'one','b':'two','c':'one'},digest=lambda _:b'collision')
        self.assertEqual(rows,[['a','c'],['b']])

    def test_raw_vs_normalized_equality(self):
        docs={'a':'US','b':'us','c':' us '}
        self.assertEqual(len(m.exact_groups(docs)),3)
        self.assertEqual(m.exact_groups(docs,True),[['a','b','c']])
        self.assertEqual(m.canonical(m.canonical(' A  B ')),'a b')

    def test_jaccard_and_nontransitive_chain(self):
        a,b,c=map(set,['abc','abcd','bcd'])
        self.assertEqual([m.jaccard(a,b),m.jaccard(b,c),m.jaccard(a,c)],[.75,.75,.5])
        self.assertEqual(m.components(['a','b','c'],[('a','b'),('b','c')]),[['a','b','c']])

    def test_minhash_identity_by_all_permutations(self):
        a,b=set('abc'),set('bcd');matches=0
        for order in itertools.permutations('abcd'):
            rank={x:i for i,x in enumerate(order)}
            matches+=min(rank[x] for x in a)==min(rank[x] for x in b)
        self.assertEqual(matches,12);self.assertEqual(matches/math.factorial(4),m.jaccard(a,b))

    def test_candidate_filter_needs_verification(self):
        sig={'a':[0,0,1,1],'b':[0,0,2,2],'c':[3,3,2,2]}
        self.assertEqual(m.candidates(sig,bands=2),{('a','b'),('b','c')})
        a,b=set('ab'),set('ac')
        self.assertEqual(m.jaccard(a,b),1/3)
        self.assertLess(m.jaccard(a,b),.75)

    def test_full_tiny_pipeline_and_split_priority(self):
        r=m.demo();self.assertEqual(r['missed'],[]);self.assertEqual(r['kept'],['unique','valid'])
        self.assertEqual(r['removed']['c'],'valid')
        self.assertEqual(r['similarities']['c|valid'],.5)
        self.assertTrue(all(r['similarities']['|'.join(pair)]>=.75 for pair in r['verified']))
        self.assertTrue(set(map(tuple,r['verified']))<=set(map(tuple,r['candidates'])))

    def test_reproducible_signatures_and_guardrails(self):
        sets={'a':set('ab'),'b':set('bc')}
        self.assertEqual(m.signatures(sets),m.signatures(dict(reversed(list(sets.items())))))
        self.assertEqual(m.jaccard(set(),set()),1)
        self.assertEqual(m.shingles('a',2),set())
        with self.assertRaises(ValueError):m.signatures({'a':set()})
        with self.assertRaises(ValueError):m.candidates({'a':[1,2,3]},2)
        with self.assertRaises(ValueError):m.shingles('a',0)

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
