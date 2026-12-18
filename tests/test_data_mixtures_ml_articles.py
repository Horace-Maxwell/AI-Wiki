"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='data-mixtures';FORMULAS=7;CODE_LINES=88;name='data_mixtures';KIND='concept'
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

class DataMixtures(unittest.TestCase):
    def test_bernoulli_losses_and_gradients(self):
        for w in [-2.,0.,1.3]:
            q=1/(1+math.exp(-w))
            expected=-m.TARGETS*np.log(q)-(1-m.TARGETS)*np.log(1-q)
            np.testing.assert_allclose(m.domain_losses(w),expected)
            h=1e-5;fd=(m.domain_losses(w+h)-m.domain_losses(w-h))/(2*h)
            np.testing.assert_allclose(fd,q-m.TARGETS,atol=1e-10)

    def test_fixed_mixture_analytic_optimum(self):
        for weights in [[.5,.5],[.9,.1],[0,1]]:
            r=m.fit_fixed(weights);self.assertAlmostEqual(r['q'],np.dot(weights,[.9,.5]),places=7)

    def test_clip_before_aggregation_changes_priority(self):
        w=math.log(.7/.3)
        per_token=np.array([[-math.log(.7)+math.log(.9),-math.log(.3)+math.log(.1)],[-math.log(.7)+math.log(.5),-math.log(.3)+math.log(.5)]])
        probs=np.column_stack([m.TARGETS,1-m.TARGETS])
        np.testing.assert_allclose(m.clipped_excess(w),(probs*np.maximum(per_token,0)).sum(axis=1))
        mean=(probs*per_token).sum(axis=1)
        self.assertGreater(mean[0],mean[1]);self.assertLess(m.clipped_excess(w)[0],m.clipped_excess(w)[1])

    def test_exponential_update_and_smoothing_floor(self):
        weights=m.update_weights([.5,.5],[1,0],eta=math.log(3),smoothing=0)
        np.testing.assert_allclose(weights,[.75,.25])
        np.testing.assert_allclose(m.update_weights([1,0],[0,10000]),[.995,.005])
        for scores in [[0,10000],[10000,0],[0,0]]:
            w=m.update_weights([.5,.5],scores,smoothing=.02)
            self.assertAlmostEqual(sum(w),1);self.assertTrue(np.all(w>=.01))

    def test_reweighting_is_not_a_free_improvement(self):
        raw,excess=m.tune('raw'),m.tune('excess')
        self.assertLess(raw['average'][0],.2);self.assertGreater(excess['average'][0],.45)
        self.assertLess(excess['fresh_model']['losses'][0],raw['fresh_model']['losses'][0])
        self.assertGreater(excess['fresh_model']['losses'][1],raw['fresh_model']['losses'][1])

    def test_document_and_token_mass_differ(self):
        np.testing.assert_allclose(m.token_shares([.5,.5],[1,8]),[1/9,8/9])
        np.testing.assert_allclose(m.token_shares([.8,.2],[1,4]),[.5,.5])

    def test_invalid_weights_and_lengths(self):
        for w in [[0,0],[-1,2],[1],[float('nan'),1]]:
            with self.assertRaises(ValueError):m.normalized(w)
        with self.assertRaises(ValueError):m.token_shares([1,1],[0,1])
        with self.assertRaises(ValueError):m.tune('invented')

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
