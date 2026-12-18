"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='video-generation';FORMULAS=6;CODE_LINES=79;name='video_generation';KIND="concept"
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

class Video(unittest.TestCase):
    def test_01_support_and_counts(self):
        self.assertEqual(len(m.sequences()), 625); self.assertEqual(len({tuple(z) for z in m.clips()}), 10)
        self.assertEqual(int(m.coherent(m.sequences()).sum()), 10)
        for t in range(4):close(np.bincount(m.clips()[:, t]), [2]*5)
    def test_02_closed_form_mass_and_likelihood(self):
        result=m.demo()
        for name,mass,nll in [('independent',10/625,4*np.log(5)),('first',10/40,np.log(40)),('second',1,np.log(10))]:
            x=result['models'][name];self.assertAlmostEqual(x['coherent_mass'],mass);self.assertAlmostEqual(x['nll'],nll);self.assertAlmostEqual(x['total'],1);close(x['marginals'],np.full((4,5),.2))
    def test_03_first_order_learns_two_neighbors(self):
        one=m.fit(m.clips())[1]
        expected=np.zeros((5,5))
        for i in range(5):expected[i,(i-1)%5]=expected[i,(i+1)%5]=.5
        close(one,expected)
    def test_04_second_order_recovers_direction(self):
        two=m.fit(m.clips())[2]
        for i in range(5):
            for d in [-1,1]:self.assertEqual(two[i,(i+d)%5,(i+2*d)%5],1)
        close(two.sum(axis=-1),1)
    def test_05_pair_order_is_not_frame_quality(self):
        fit=m.fit(m.clips());x=np.array([[0,1,0,1]])
        self.assertGreater(m.distribution(x,'first',fit)[0],0);self.assertEqual(m.distribution(x,'second',fit)[0],0)
    def test_06_reversal_scope(self):
        x=m.sequences();learned=m.fit(m.clips());close(m.distribution(x,'second',learned),m.distribution(x[:,::-1],'second',learned))
        right=m.fit(m.clips(1));self.assertAlmostEqual(abs(m.distribution(x,'second',right)-m.distribution(x[:,::-1],'second',right)).sum()/2,1)
    def test_07_unobserved_condition_fallback(self):
        fit=m.fit(np.array([[0,0,0,0]]));close(fit[1][1],np.full(5,.2));close(fit[2][1,1],np.full(5,.2))
        for model in ['independent','first','second']:self.assertAlmostEqual(m.distribution(m.sequences(),model,fit).sum(),1)
    def test_08_sampling_and_pixel_means(self):
        close(m.sample(),m.sample());self.assertTrue(m.coherent(m.sample()).all())
        mean=np.array(m.demo()['given_start_mean']);close(mean.sum(axis=1),1);self.assertEqual(np.count_nonzero(mean[1]),2)
    def test_09_bounds(self):
        for bad in [True,1.,0,2]:
            with self.assertRaises(ValueError):m.clips(bad)
        for bad in [[],[[0,1,2]],[[0,1,2,5]],[[0.,1.,2.,3.]],[[True]*4]]:
            with self.assertRaises(ValueError):m.fit(bad)
        with self.assertRaises(ValueError):m.distribution(m.clips(),'typo',m.fit(m.clips()))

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
