"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='retrieval-metrics';FORMULAS=7;CODE_LINES=88;name='metrics';KIND="concept"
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

class RetrievalMetrics(unittest.TestCase):
    def test_hand_precision_recall_ap(self):
        a = article_module.demo()['query_a']
        self.assertEqual((a['precision'], a['recall'], a['rr']), (.5, .5, 1))
        self.assertAlmostEqual(a['ap'], 5/6)
        self.assertEqual(a['judged_fraction'], .5)

    def test_aggregation_weights(self):
        a = article_module.demo()['aggregate']
        self.assertAlmostEqual(a['map'], 31/60)
        self.assertAlmostEqual(a['macro_recall'], .35)
        self.assertAlmostEqual(a['micro_recall'], 2/7)
        self.assertEqual(a['mrr'], 1)

    def test_gain_is_declared(self):
        a = article_module.demo()
        self.assertAlmostEqual(a['reversed_exponential']['ndcg'], (1+7/math.log2(3))/(7+1/math.log2(3)))
        self.assertAlmostEqual(a['reversed_linear']['ndcg'], (1+3/math.log2(3))/(3+1/math.log2(3)))
        self.assertNotEqual(a['reversed_linear']['ndcg'], a['reversed_exponential']['ndcg'])

    def test_permutations_against_independent_ap_and_ideal(self):
        labels = {'a': 3, 'b': 1, 'c': 0, 'd': 2}
        for run in itertools.permutations(labels):
            positive_ranks = [run.index(d)+1 for d, g in labels.items() if g]
            expected = sum(sum(j <= i for j in positive_ranks)/i for i in positive_ranks)/3
            actual = article_module.evaluate(run, labels, 4)
            self.assertAlmostEqual(actual['ap'], expected)
            all_gains = [sum((2**labels[d]-1)/math.log2(i+2) for i, d in enumerate(p))
                         for p in itertools.permutations(labels)]
            self.assertAlmostEqual(actual['idcg'], max(all_gains))
            self.assertLessEqual(actual['ndcg'], 1)

    def test_unretrieved_positive_stays_in_denominator(self):
        a = article_module.evaluate(['a'], {'a': 1, 'b': 1}, 3)
        self.assertEqual((a['precision'], a['recall'], a['ap']), (1/3, .5, .5))

    def test_no_relevant_and_empty_runs(self):
        a = article_module.evaluate([], {'a': 1}, 2)
        self.assertEqual((a['precision'], a['recall'], a['ap'], a['rr'], a['ndcg']), (0, 0, 0, 0, 0))
        self.assertIsNone(a['judged_fraction'])
        a = article_module.evaluate(['x'], {'x': 0}, 2)
        for key in ('recall', 'ap', 'ndcg'): self.assertIsNone(a[key])
        self.assertEqual(a['rr'], 0)

    def test_missing_runs_and_declared_queries(self):
        a = article_module.aggregate({'A': ['a']}, {'A': {'a': 1}, 'B': {'b': 1}, 'C': {'c': 0}}, 1)
        self.assertEqual((a['queries'], a['queries_with_relevant'], a['map'], a['mrr']), (3, 2, .5, 1/3))
        self.assertIsNone(article_module.aggregate({}, {}, 1)['map'])
        with self.assertRaises(ValueError): article_module.aggregate({'A': []}, {}, 1)

    def test_unknown_documents_and_strict_policy(self):
        self.assertEqual(article_module.evaluate(['u'], {'a': 1}, 1)['unjudged'], ['u'])
        with self.assertRaises(ValueError): article_module.evaluate(['u'], {'a': 1}, 1, unjudged='error')

    def test_ties_and_nonfinite_scores(self):
        self.assertEqual(article_module.ranked({'b': 1, 'a': 1}), ['a', 'b'])
        for score in [math.nan, math.inf, -math.inf]:
            with self.assertRaises(ValueError): article_module.ranked({'a': score})

    def test_invalid_inputs(self):
        for k in [0, -1, True, 1.5]:
            with self.assertRaises(ValueError): article_module.evaluate([], {}, k)
        for grade in [-1, 31, True, 1.5]:
            with self.assertRaises(ValueError): article_module.evaluate(['a'], {'a': grade}, 1)
        with self.assertRaises(ValueError): article_module.evaluate(['a', 'a'], {'a': 1}, 2)
        with self.assertRaises(ValueError): article_module.evaluate([''], {}, 1)
        with self.assertRaises(ValueError): article_module.evaluate([], {}, 1, gain='other')
        with self.assertRaises(ValueError): article_module.evaluate([], {}, 1, unjudged='other')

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
