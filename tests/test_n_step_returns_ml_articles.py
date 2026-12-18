"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='n-step-returns';FORMULAS=6;CODE_LINES=59;name='n_step';KIND="concept"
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


import random
article_module=m

def close(case,actual,expected):
    case.assertEqual(len(actual),len(expected))
    for a,b in zip(actual,expected):case.assertAlmostEqual(a,float(b),places=11)

def invalid_sequences(case,call):
    for states,rewards,values,done in [([0,2],[],[0,0,0],True),([0,1],[1],[0,0,0],True),([0,2],[1],[0,0,0],False),([0,2,1],[1,1],[0,0,0],False),([0,3],[1],[0,0,0],True),([0,2],[math.nan],[0,0,0],True),([0,2],[1],[0,0,1],True),([False,2],[1],[0,0,0],True)]:
        with case.assertRaises(ValueError):call(states,rewards,values,done)

def weighted_returns(states,rewards,values,gamma,lam):
    # Independent exact Fraction enumeration of the finite n-step mixture.
    g=Fraction(gamma);l=Fraction(lam);out=[]
    for t in range(len(rewards)):
        remaining=len(rewards)-t;total=Fraction(0)
        for n in range(1,remaining+1):
            target=sum(g**k*Fraction(rewards[t+k]) for k in range(n))
            if n<remaining:target+=g**n*Fraction(values[states[t+n]])
            weight=l**(n-1) if n==remaining else (1-l)*l**(n-1)
            total+=weight*target
        out.append(float(total))
    return out

class NStep(unittest.TestCase):

    def test_fixed_targets_by_hand(self):
        s = [0, 1, 0, 2]
        r = [0, 1.6, 2]
        v = [1, 2, 0]
        for n, want in [(1, [1.8, 2.5, 2]), (2, [2.25, 3.4, 2]), (3, [3.06, 3.4, 2]), (10, [3.06, 3.4, 2])]:
            close(self, [article_module.target(s, r, v, t, n) for t in range(3)], want)

    def test_updates_wait_and_flush_once(self):
        for n in [1, 2, 3, 10]:
            rows = article_module.learn_episode([0, 1, 0, 2], [0, 1.6, 2], [1, 2, 0], n)['trace']
            self.assertEqual([x['time'] for x in rows], [0, 1, 2])
            self.assertEqual([x['available'] for x in rows], [min(t + n, 3) for t in range(3)])

    def test_online_targets_use_current_table(self):
        r = article_module.learn_episode([0, 1, 0, 2], [0, 1.6, 2], [1, 2, 0], 1)
        close(self, r['values'], [1.7, 2.43, 0])
        self.assertAlmostEqual(r['trace'][1]['target'], 2.86)

    def test_multistep_online_by_hand(self):
        close(self, article_module.learn_episode([0, 1, 0, 2], [0, 1.6, 2], [1, 2, 0], 2)['values'], [1.8125, 2.7, 0])
        close(self, article_module.learn_episode([0, 1, 0, 2], [0, 1.6, 2], [1, 2, 0], 3)['values'], [2.015, 2.7, 0])

    def test_cutoff_keeps_bootstrap_at_window_end(self):
        self.assertEqual(article_module.target([0, 1], [0], [0, 4, 0], 0, 5, terminated=False), 3.6)
        self.assertEqual(article_module.target([0, 2], [0], [0, 4, 0], 0, 5, terminated=True), 0)

    def test_gamma_endpoints(self):
        self.assertEqual(article_module.target([0, 1, 2], [1, 4], [0, 7, 0], 0, 2, gamma=0), 1)
        self.assertEqual(article_module.target([0, 1, 2], [1, 4], [0, 7, 0], 0, 2, gamma=1), 5)

    def test_invalid_sequences_and_n(self):
        invalid_sequences(self, lambda s, r, v, d: article_module.target(s, r, v, 0, 1, terminated=d))
        for n in [0, True, 1.5]:
            with self.assertRaises(ValueError):
                article_module.target([0, 2], [1], [0, 0, 0], 0, n)

    def test_no_mutation_and_input_checked_once(self):
        from unittest.mock import patch
        v = [1, 2, 0]
        with patch.object(article_module, 'sequence', wraps=article_module.sequence) as check:
            article_module.learn_episode([0, 1, 0, 2], [0, 1.6, 2], v, 2)
        self.assertEqual(check.call_count, 1)
        self.assertEqual(v, [1, 2, 0])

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
