"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='vision-language-models';FORMULAS=6;CODE_LINES=60;name='vision_language_models';KIND="concept"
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

def fd(fn,theta,h=1e-6):
    theta=np.asarray(theta,float);out=np.zeros_like(theta)
    for index in np.ndindex(theta.shape):
        d=np.zeros_like(theta);d[index]=h;out[index]=(fn(theta+d)-fn(theta-d))/(2*h)
    return out

class VisionLanguage(unittest.TestCase):
    def test_all_four_bridge_gradients(self):
        tokens,q,y=m.data();x,_=m.pool(tokens,q);theta=np.array([[.2,-.3],[.4,.1]]);close(m.objective(theta,x,y)[1],fd(lambda p:m.objective(p,x,y)[0],theta),atol=1e-8)
    def test_question_changes_spatial_selection(self):
        tokens,q,y=m.data();_,w=m.pool(tokens,q);close(w[0],[1/(1+np.exp(-4)),1/(1+np.exp(4))]);close(w.sum(axis=1),1);close(w[0],w[1,::-1])
    def test_patch_permutation_with_positions_preserves_pool(self):
        tokens,q,_=m.data();close(m.pool(tokens,q)[0],m.pool(tokens[:,::-1],q)[0],atol=1e-15)
    def test_masks_separate_objectives_and_prevent_future_leak(self):
        q,l=2,3;gen=m.attention_mask(q,l,'generation');self.assertFalse(gen[:q,q:].any());self.assertTrue(gen[q:,:q].all());np.testing.assert_array_equal(gen[q:,q:],np.tril(np.ones((l,l),bool)))
        con=m.attention_mask(q,l,'contrastive');self.assertFalse(con[:q,q:].any() or con[q:,:q].any());self.assertTrue(m.attention_mask(q,l,'matching').all())
    def test_visual_and_prompt_labels_are_not_targets(self):
        logits=np.array([[3.,-2.],[-1.,2.],[.3,.4]]);targets=np.array([-100,1,0]);mask=np.array([False,True,True]);first=m.masked_token_loss(logits,targets,mask);logits[0]=[-1000,1000];self.assertEqual(first,m.masked_token_loss(logits,targets,mask));self.assertAlmostEqual(first,(np.logaddexp(0,-3)+np.logaddexp(0,.1))/2)
    def test_training_freezes_declared_feature_map(self):
        before=m.MIX.copy();theta,history=m.train();np.testing.assert_array_equal(before,m.MIX);self.assertLess(history[-1],.002);tokens,q,y=m.data();close(np.sign(m.objective(theta,m.pool(tokens,q)[0],y)[2]),y)
    def test_wrong_visual_grounding_changes_half_answers(self):
        theta,_=m.train();tokens,q,y=m.data();wrong=m.objective(theta,m.pool(tokens,-q)[0],y)[2];self.assertAlmostEqual(np.mean(np.sign(wrong)==y),.5)
    def test_pooling_information_bound_independent_count(self):
        # Each attribute: objects agree in2/4 cases; otherwise unordered mean hides which is queried.
        self.assertAlmostEqual(m.mean_pool_bound(),.5*1+.5*.5)
        tokens,q,y=m.data();self.assertAlmostEqual(m.objective(np.eye(2),np.zeros((len(tokens),2)),y)[0],np.log(2))
    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):m.attention_mask(0,2,'generation')
        with self.assertRaises(ValueError):m.attention_mask(2,2,'unknown')
        with self.assertRaises(ValueError):m.masked_token_loss([[0,0]],[-100],[False])
        with self.assertRaises(ValueError):m.pool(np.zeros((2,2,3)),[1])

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
