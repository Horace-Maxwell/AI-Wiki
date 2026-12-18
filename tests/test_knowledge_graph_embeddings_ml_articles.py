"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='knowledge-graph-embeddings';FORMULAS=7;CODE_LINES=80;name='embeddings';KIND="concept"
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

class RelationalEmbeddings(unittest.TestCase):
    def fixture(self, complex_model):
        rng = np.random.default_rng(77); suffix = (2, 2) if complex_model else (2,)
        return rng.normal(size=(3, *suffix)), rng.normal(size=(1, *suffix))

    def test_distmult_gradient(self):
        E, R = self.fixture(False); q = [(0, 0, 1), (2, 0, 2)]; y = [1, -1]
        _, a, b = article_module.loss_grad(E, R, q, y, False)
        finite_difference(self, lambda: article_module.loss_grad(E, R, q, y, False)[0], E, R, [a, b])

    def test_complex_gradient_including_self_loop(self):
        E, R = self.fixture(True); q = [(0, 0, 1), (2, 0, 2)]; y = [1, -1]
        _, a, b = article_module.loss_grad(E, R, q, y, True)
        finite_difference(self, lambda: article_module.loss_grad(E, R, q, y, True)[0], E, R, [a, b])

    def test_complex_against_native_complex_arithmetic(self):
        E, R = self.fixture(True); q = [(0, 0, 1), (1, 0, 2)]
        native_E, native_R = E[:, 0]+1j*E[:, 1], R[:, 0]+1j*R[:, 1]
        expected = [np.real(np.sum(native_E[h]*native_R[r]*np.conj(native_E[t]))) for h, r, t in q]
        np.testing.assert_allclose(article_module.scores(E, R, q, True), expected, atol=1e-12)

    def test_symmetry_and_imaginary_antisymmetry(self):
        E, R = self.fixture(False)
        np.testing.assert_allclose(article_module.scores(E, R, [(0, 0, 1)], False), article_module.scores(E, R, [(1, 0, 0)], False), atol=1e-12)
        E, R = self.fixture(True); R[:, 0] = 0
        np.testing.assert_allclose(article_module.scores(E, R, [(0, 0, 1)], True), -article_module.scores(E, R, [(1, 0, 0)], True), atol=1e-12)

    def test_symmetry_logistic_lower_bound(self):
        for score in [-1000, -2, 0, 3, 1000]:
            loss = (np.logaddexp(0, score)+np.logaddexp(0, -score))/2
            self.assertGreaterEqual(loss, math.log(2)-1e-15)

    def test_fit_is_training_not_generalization(self):
        x = article_module.demo()
        self.assertAlmostEqual(x['distmult']['data_loss'], math.log(2), places=12)
        self.assertLess(x['complex']['data_loss'], .01)
        self.assertEqual(x['complex']['signed_accuracy'], 1)
        self.assertEqual([x[m]['parameters'] for m in ['distmult', 'complex']], [8, 16])

    def test_invalid_label_and_extreme_loss(self):
        E, R = self.fixture(False)
        with self.assertRaises(ValueError): article_module.loss_grad(E, R, [(0, 0, 1)], [0], False)
        loss, a, b = article_module.loss_grad(E*10, R*10, [(0, 0, 1)], [-1], False)
        self.assertTrue(math.isfinite(loss)); self.assertTrue(np.isfinite(a).all()); self.assertTrue(np.isfinite(b).all())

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
