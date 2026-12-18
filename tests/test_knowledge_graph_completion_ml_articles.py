"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='knowledge-graph-completion';FORMULAS=6;CODE_LINES=69;name='completion';KIND="concept"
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

def finite_difference(test, objective, E, R, expected, atol=2e-7):
    for values, analytical in zip([E, R], expected):
        for index in np.ndindex(values.shape):
            before = values[index]
            values[index] = before+1e-6
            plus = objective()
            values[index] = before-1e-6
            minus = objective()
            values[index] = before
            test.assertAlmostEqual((plus-minus)/2e-6, analytical[index], delta=atol)

class CompletionProtocol(unittest.TestCase):
    def test_hand_filtered_ranks(self):
        x = article_module.demo()
        self.assertEqual(x['raw_ranks'], [2, 1]); self.assertEqual(x['filtered_ranks'], [1, 1])
        self.assertEqual(x['raw_mrr'], .75); self.assertEqual(x['filtered_mrr'], 1)

    def test_tie_conventions_and_target_retention(self):
        values = dict.fromkeys('abcd', 2)
        for mode, expected in [('optimistic', 1), ('pessimistic', 4), ('realistic', 2.5)]:
            self.assertEqual(article_module.rank(values, 'a', tie=mode), expected)
        self.assertEqual(article_module.rank(values, 'a', set(values)), 1)

    def test_two_hop_score_by_hand(self):
        edges = [('a', 'r', 'b'), ('b', 'r', 'c'), ('a', 's', 'c')]
        self.assertEqual(article_module.scores(edges, 'a', 'r', 'abc'), {'a': 0, 'b': .1, 'c': 1.1})

    def test_corruptions_change_one_endpoint_and_exclude_train(self):
        positive = ('a', 'r', 'b'); train = {positive, ('c', 'r', 'b')}
        negatives = article_module.corruptions(positive, 'abc', train)
        self.assertFalse(set(negatives) & train)
        self.assertTrue(all((h != 'a')+(t != 'b') == 1 and r == 'r' for h, r, t in negatives))
        self.assertTrue(article_module.demo()['withheld_positive_can_be_negative'])

    def test_known_filter_does_not_change_raw_predictions(self):
        train = [('a', 'r', 'b'), ('b', 'r', 'c')]; test = [('a', 'r', 'c')]
        before = article_module.evaluate(train, test, list('abc'), known=[])
        after = article_module.evaluate(train, test, list('abc'), known=[('a', 'r', 'b')])
        self.assertEqual(before['raw_ranks'], after['raw_ranks'])

    def test_invalid_protocols(self):
        with self.assertRaises(ValueError): article_module.rank({'a': math.nan}, 'a')
        with self.assertRaises(ValueError): article_module.rank({'a': 0}, 'b')
        with self.assertRaises(ValueError): article_module.evaluate([('a', 'r', 'b')], [('a', 'r', 'b')], list('ab'))
        with self.assertRaises(ValueError): article_module.evaluate([], [('a', 'r', 'c')], list('ab'))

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
