"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='policy-iteration';FORMULAS=6;CODE_LINES=100;name='policy_iteration';KIND="concept"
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

def rational_value(actions,gamma=Fraction(9,10)):
    # Independent two-equation elimination, with the terminal value fixed to zero.
    g=Fraction(gamma);a,b=actions[:2]
    if a==0:
        v0=Fraction(2)
        v1=Fraction(4) if b==0 else (Fraction(8,5)+Fraction(2,5)*g*v0)/(1-Fraction(2,5)*g)
    elif b==0:
        v1=Fraction(4);v0=g*v1
    else:
        v1=Fraction(8,5)/(1-Fraction(2,5)*g-Fraction(2,5)*g*g);v0=g*v1
    return np.array([float(v0),float(v1),0.0])

def check_model_validation(case,module):
    p,r=module.model()
    for bad in [p[:,:,:2],np.ones((2,2)),np.empty((0,2,0))]:
        with case.assertRaises(ValueError):module.validate(bad,r,.9)
    for val in [math.nan,math.inf,-.1]:
        bad=p.copy();bad[0,0,0]=val
        with case.assertRaises(ValueError):module.validate(bad,r,.9)
    with case.assertRaises(ValueError):module.validate(p,r[:2],.9)
    for g in [-.1,1,math.nan,math.inf]:
        with case.assertRaises(ValueError):module.validate(p,r,g)
    for policy in [[[.5,.5]]*2,[[1,0],[1,0],[0,0]],[[2,-1]]*3,[[math.nan,0]]*3]:
        with case.assertRaises(ValueError):module.policy_model(p,r,policy,.9)
    for actions in [[0,0],[0,0,2],[0.,0.,0.],[True,False,False]]:
        with case.assertRaises(ValueError):module.policy_matrix(actions,p)

class PolicyIteration(unittest.TestCase):

    def test_two_policy_improvements_are_needed(self):
        r = article_module.demo()['result']
        trace = r['trace']
        self.assertEqual([x['actions'] for x in trace], [[0, 0, 0], [1, 0, 0], [1, 1, 0]])
        self.assertEqual([x['changed'] for x in trace], [1, 1, 0])
        np.testing.assert_allclose([x['values'][0] for x in trace], [2, 3.6, 360 / 79])

    def test_exact_enumeration_oracle(self):
        P, r = article_module.model()
        oracle = np.max([rational_value(a) for a in itertools.product(range(2), repeat=2)], axis=0)
        for a in itertools.product(range(2), repeat=2):
            result = article_module.policy_iteration(P, r, initial=[*a, 0])
            np.testing.assert_allclose(result['values'], oracle, atol=1e-12)

    def test_componentwise_improvement(self):
        trace = article_module.demo()['result']['trace']
        for before, after in zip(trace, trace[1:]):
            self.assertTrue(np.all(np.array(after['values']) >= np.array(before['values']) - 1e-12))

    def test_exact_ties_keep_incumbent(self):
        np.testing.assert_array_equal(article_module.improve([[1, 1], [2, 2]], [1, 0]), [1, 0])

    def test_tolerance_can_accept_suboptimal_policy_with_bound(self):
        P = np.ones((1, 2, 1))
        r = np.array([[0.0, 5e-07]])
        result = article_module.policy_iteration(P, r, tie_tolerance=1e-06)
        self.assertEqual(result['actions'], [0])
        self.assertEqual(result['values'], [0])
        self.assertAlmostEqual(result['value_error_bound'], 5e-06)

    def test_round_budget_and_invalid_tolerance(self):
        P, r = article_module.model()
        with self.assertRaises(RuntimeError):
            article_module.policy_iteration(P, r, max_rounds=1)
        with self.assertRaises(ValueError):
            article_module.policy_iteration(P, r, max_rounds=0)
        for tol in [-1, math.nan]:
            with self.assertRaises(ValueError):
                article_module.improve([[0, 1]], [0], tol)

    def test_model_validation(self):
        check_model_validation(self, article_module)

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
