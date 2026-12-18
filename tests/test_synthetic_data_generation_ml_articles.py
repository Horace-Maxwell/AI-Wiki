"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='synthetic-data-generation';FORMULAS=6;CODE_LINES=81;name='synthetic_data_generation';KIND="concept"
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

from numpy.testing import assert_allclose as close

def fd(fun, theta):
    result = np.zeros_like(theta)
    for i in range(len(theta)):
        delta = np.zeros_like(theta); delta[i] = 1e-6
        result[i] = (fun(theta+delta)-fun(theta-delta))/(2e-6)
    return result

class SyntheticData(unittest.TestCase):
    def test_01_joint_counts(self):
        counts=np.array([36,4,4,36,1,9,9,1]);x=np.repeat(m.STATES,counts,axis=0);close(m.fit(x),counts/100);close(m.fit(x)@m.STATES,[.2,.5,.5])
    def test_02_independence_erases_interaction(self):
        p=np.array([36,4,4,36,1,9,9,1])/100;q=m.independent(p);close(q,[.2,.2,.2,.2,.05,.05,.05,.05]);close(p@m.STATES,q@m.STATES);self.assertAlmostEqual(abs(p-q).sum()/2,.4)
    def test_03_prior_changes_only_mixture(self):
        p=np.array([36,4,4,36,1,9,9,1])/100;q=m.change_prior(p,[.5,.5]);close(q[:4],p[:4]*.5/.8);close(q[4:],p[4:]*.5/.2);self.assertAlmostEqual(abs(p-q).sum()/2,.3)
    def test_04_restore_original_prior(self):
        p=np.array([36,4,4,36,1,9,9,1])/100;close(m.change_prior(m.change_prior(p,[.5,.5]),[.8,.2]),p)
    def test_05_expected_utility_not_distribution(self):
        p=np.array([36,4,4,36,1,9,9,1])/100
        for q in [p,m.change_prior(p,[.5,.5])]:self.assertAlmostEqual(m.expected_accuracy(m.classifier(q),p),.9)
        self.assertAlmostEqual(m.expected_accuracy(m.classifier(m.independent(p)),p),.5)
    def test_06_seeded_real_holdout(self):
        d=m.demo();self.assertGreater(d['models']['joint']['heldout_accuracy'],.87);self.assertLess(d['models']['joint']['heldout_accuracy'],.93)
        self.assertLess(d['models']['independent']['population_accuracy'],.9)
        # Exact matches are inevitable on this finite support, even for correct sampling.
        self.assertEqual(d['models']['joint']['exact_training_row_fraction'],1)
    def test_07_fresh_sampling_reproducible(self):
        p=np.ones(8)/8;close(m.sample(p,100,4),m.sample(p,100,4));self.assertFalse(np.array_equal(m.sample(p,100,4),m.sample(p,100,5)))
    def test_08_log_prior_not_uniform_or_raw(self):
        p=np.array(m.demo()['log_condition_prior']);self.assertTrue(.5<p[0]<.8);self.assertAlmostEqual(p.sum(),1)
    def test_09_bounds(self):
        for x in [[],[[0,1]],[[0,1,2]],[[True]*3]]:
            with self.assertRaises(ValueError):m.fit(x)
        with self.assertRaises(ValueError):m.change_prior([1,0,0,0,0,0,0,0],[.5,.5])
        with self.assertRaises(ValueError):m.sample(np.ones(8)/8,True,1)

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
