"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='tokenizer-unigram';FORMULAS=7;CODE_LINES=118;name='unigram';KIND="concept"
FOLDER=ROOT/'editorial/pending-012'/TOPIC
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

import random

def enumerate_paths(text, prob):
    if not text:
        return [((), 1.0)]
    return [((piece,) + path, p * score)
            for piece, p in prob.items() if text.startswith(piece)
            for path, score in enumerate_paths(text[len(piece):], prob)]

class Unigram(unittest.TestCase):
    p = {"a": .4, "b": .3, "ab": .3}

    def test_hand_calculated_marginal_and_counts(self):
        counts, ll = m.expected_counts("ab", self.p)
        self.assertAlmostEqual(math.exp(ll), .42)
        for piece, expected in {"a": 2/7, "b": 2/7, "ab": 5/7}.items():
            self.assertAlmostEqual(counts[piece], expected)

    def test_forward_and_viterbi_against_enumeration(self):
        for n in range(6):
            for chars in itertools.product("ab", repeat=n):
                text = "".join(chars)
                paths = enumerate_paths(text, self.p)
                _, f, b = m.forward_backward(text, self.p)
                self.assertAlmostEqual(f[-1], sum(s for _, s in paths))
                self.assertAlmostEqual(f[-1], b[0])
                score, path = m.viterbi(text, self.p)
                self.assertAlmostEqual(math.exp(score), max(s for _, s in paths))
                self.assertEqual("".join(path), text)

    def test_expected_counts_against_enumeration(self):
        paths = enumerate_paths("abab", self.p)
        mass = sum(s for _, s in paths)
        counts, _ = m.expected_counts("abab", self.p)
        for piece in self.p:
            self.assertAlmostEqual(counts[piece], sum(path.count(piece)*s for path,s in paths)/mass)
        self.assertAlmostEqual(sum(len(piece)*v for piece,v in counts.items()), 4)

    def test_em_non_decreasing_and_hand_update(self):
        updated = m.em_step({"ab": 1}, self.p)
        self.assertAlmostEqual(updated["ab"], 5/9)
        self.assertAlmostEqual(updated["a"], 2/9)
        losses = m.demo()["training_nll"]
        self.assertTrue(all(a + 1e-12 >= b for a,b in zip(losses, losses[1:])))

    def test_tempering_and_sampling(self):
        for alpha in [.5, 1., 2.]:
            _, f, _ = m.forward_backward("ab", self.p, alpha)
            self.assertAlmostEqual(f[-1], .3**alpha + .12**alpha)
        rng = random.Random(7)
        count = sum(m.sample("ab", self.p, rng) == ("ab",) for _ in range(2000))
        self.assertLess(abs(count/2000 - 5/7), .04)

    def test_viterbi_need_not_choose_longest_piece(self):
        p = {"a": .45, "b": .45, "ab": .10}
        self.assertEqual(m.viterbi("ab", p)[1], ("a", "b"))

    def test_empty_and_missing_path(self):
        self.assertEqual(m.viterbi("", self.p), (0., ()))
        for fn in [m.forward_backward, m.viterbi]:
            with self.assertRaises(ValueError): fn("c", self.p)
        for p in [{"": 1.}, {"a": -.1, "b": 1.1}, {"a": .5}]:
            with self.assertRaises(ValueError): m.validate(p)
        with self.assertRaises(ValueError): m.lattice("a", self.p, 0)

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
