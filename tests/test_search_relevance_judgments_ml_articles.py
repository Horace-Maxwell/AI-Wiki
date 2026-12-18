"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='search-relevance-judgments';FORMULAS=4;CODE_LINES=103;name='judgments';KIND="concept"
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

class RelevanceJudgments(unittest.TestCase):
    def test_pool_union_and_monotonicity(self):
        runs = {'a': ['x', 'y', 'z'], 'b': ['y', 'x', 'q']}
        self.assertEqual(article_module.pool(runs, 1), ['x', 'y'])
        for k in [1, 2, 3]:
            self.assertLessEqual(set(article_module.pool(runs, k)), set(article_module.pool(runs, k+1)))

    def test_only_acquired_documents_reach_assessor(self):
        visited = []
        def assessor(d): visited.append(d); return 1
        docs = article_module.pool({'A': ['x', 'y'], 'B': ['x', 'z']}, 1)
        self.assertEqual(article_module.assess(docs, assessor), {'x': 1})
        self.assertEqual(visited, ['x'])

    def test_missing_is_not_negative(self):
        a = article_module.precision_view(['u', 'n'], {'n': 0}, 2)
        self.assertEqual((a['precision'], a['judged_fraction'], a['unjudged']), (0, .5, ['u']))

    def test_condensed_ranking_changes_positions(self):
        a = article_module.demo()
        self.assertEqual(a['newcomer_zero']['precision'], 0)
        self.assertEqual(a['newcomer_condensed']['precision'], 1)
        self.assertEqual(a['newcomer_condensed']['selected'], ['a', 'c'])
        self.assertEqual(a['newcomer_oracle']['precision'], .5)
        self.assertEqual(a['newcomer_expanded']['precision'], .5)

    def test_agreement_intersection_and_binary_threshold(self):
        a = article_module.agreement({'a': 2, 'b': 1, 'x': 0}, {'a': 1, 'b': 0, 'y': 2})
        self.assertEqual(a, dict(compared=2, exact=0, binary=.5, disagreements=['a', 'b']))
        self.assertIsNone(article_module.agreement({'a': 0}, {'b': 0})['exact'])

    def test_adjudication_keeps_reasons_and_inputs(self):
        left, right = {'a': 2}, {'a': 0}
        final, audit = article_module.adjudicate(left, right, {'a': (1, 'Partial evidence only.')})
        self.assertEqual((left, right, final), ({'a': 2}, {'a': 0}, {'a': 1}))
        self.assertEqual(audit[0]['reason'], 'Partial evidence only.')

    def test_incomplete_or_unjustified_adjudication_rejected(self):
        for resolutions in [{}, {'a': (1, '')}, {'a': (3, 'reason')}, {'a': (1, 'ok'), 'b': (0, 'extra')}]:
            with self.assertRaises(ValueError): article_module.adjudicate({'a': 2}, {'a': 0}, resolutions)
        with self.assertRaises(ValueError): article_module.adjudicate({'a': 2}, {}, {})

    def test_empty_and_short_lists(self):
        self.assertEqual(article_module.pool({}, 1), [])
        self.assertIsNone(article_module.precision_view([], {}, 2)['judged_fraction'])
        self.assertEqual(article_module.precision_view(['a'], {'a': 1}, 2)['precision'], .5)

    def test_invalid_labels_rankings_and_policy(self):
        for grade in [-1, 3, True, 1.5]:
            with self.assertRaises(ValueError): article_module.agreement({'a': grade}, {})
        for run in [['a', 'a'], ['']]:
            with self.assertRaises(ValueError): article_module.pool({'A': run}, 1)
        for k in [0, True, 1.5]:
            with self.assertRaises(ValueError): article_module.pool({}, k)
            with self.assertRaises(ValueError): article_module.precision_view([], {}, k)
        with self.assertRaises(ValueError): article_module.precision_view([], {}, 1, 'guess')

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
