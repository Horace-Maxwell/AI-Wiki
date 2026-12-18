"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='wav2vec';FORMULAS=8;CODE_LINES=164;name='wav2vec2';KIND='concept'
FOLDER=ROOT/'editorial/pending-011'/TOPIC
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
    elif isinstance(a,float):case.assertTrue(math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12),(a,b))
    else:case.assertEqual(a,b)
import unittest
import numpy as np


class Wav2VecChecks(unittest.TestCase):
    def test_convolution_geometry_and_finite_end_effect(self):
        self.assertEqual(m.geometry(16000),dict(frames=49,stride_samples=320,receptive_field_samples=400))
        self.assertEqual(m.geometry(400)['frames'],1);self.assertEqual(m.geometry(719)['frames'],1);self.assertEqual(m.geometry(720)['frames'],2)
    def test_overlapping_spans_are_a_union(self):
        starts=[2,4];mask=m.span_mask(12,starts,4)
        np.testing.assert_array_equal(np.flatnonzero(mask),np.arange(2,8));self.assertEqual(starts,[2,4]);self.assertEqual(int(mask.sum()),6)
    def test_product_codes_concatenate_group_entries(self):
        r=m.demo();e=np.array(r['books']);choices=np.array(r['quantized']['choices'])
        expected=np.array([np.concatenate([e[g,k] for g,k in enumerate(row)]) for row in choices])
        np.testing.assert_array_equal(r['quantized']['features'],expected)
    def test_temperature_changes_soft_weights_but_not_fixed_noise_argmax(self):
        l=np.array([[[.2,-.1]]]);e=np.array([[[-1.],[1.]]]);a=m.quantize(l,e,.2);b=m.quantize(l,e,2.)
        np.testing.assert_array_equal(a['choices'],b['choices']);self.assertGreater(a['probabilities'][0,0,0],b['probabilities'][0,0,0])
    def test_explicit_gumbel_noise_matches_inverse_transform(self):
        l=np.zeros((1,1,2));e=np.array([[[-1.],[1.]]]);u=np.array([[[.2,.8]]]);r=m.quantize(l,e,.5,u)
        np.testing.assert_allclose(r['probabilities'],m.softmax(-np.log(-np.log(u))/.5));self.assertEqual(r['choices'][0,0],1)
    def test_soft_quantizer_vjp_by_central_difference(self):
        l=np.array([[[.2,-.1,.3]],[[.4,.1,-.2]]]);e=np.array([[[1.,.2],[-.3,1.],[.5,-.8]]]);u=np.array([[.3,-.2],[-.1,.4]]);g=m.quantizer_vjp(l,e,u,hard=False);eps=1e-5
        for key,x in [('logits',l),('books',e)]:
            for i in np.ndindex(x.shape):
                plus=x.copy();minus=x.copy();plus[i]+=eps;minus[i]-=eps
                f=lambda v:float(np.sum(m.quantize(v if key=='logits' else l,v if key=='books' else e,hard=False)['features']*u))
                self.assertAlmostEqual(g[key][i],(f(plus)-f(minus))/(2*eps),delta=2e-10)
    def test_straight_through_is_not_hard_forward_derivative(self):
        l=np.array([[[.2,-.1]]]);e=np.array([[[-1.],[1.]]]);g=m.quantizer_vjp(l,e,[[1.]])['logits'];plus=l.copy();minus=l.copy();plus[0,0,0]+=1e-5;minus[0,0,0]-=1e-5
        derivative=(m.quantize(plus,e)['features']-m.quantize(minus,e)['features'])/(2e-5)
        np.testing.assert_array_equal(derivative,0);self.assertGreater(abs(g[0,0,0]),.5)
    def test_diversity_gradient_by_central_difference(self):
        l=np.random.default_rng(3).normal(size=(3,2,3));g=m.diversity(l)['gradient'];eps=1e-5
        for i in np.ndindex(l.shape):
            a=l.copy();b=l.copy();a[i]+=eps;b[i]-=eps;self.assertAlmostEqual(g[i],(m.diversity(a)['loss']-m.diversity(b)['loss'])/(2*eps),delta=2e-10)
        np.testing.assert_allclose(g.sum(axis=-1),0,atol=1e-14)
    def test_entropy_of_average_is_not_average_entropy(self):
        l=np.array([[[8.,-8.]],[[-8.,8.]]]);r=m.diversity(l);p=m.softmax(l)
        self.assertAlmostEqual(r['entropy'][0],np.log(2));self.assertLess(float(-(p*np.log(p)).sum(axis=-1).mean()),1e-4);self.assertAlmostEqual(r['loss'],0)
    def test_probability_perplexity_is_not_deterministic_code_usage(self):
        r=m.diversity(np.zeros((4,2,3)));self.assertAlmostEqual(r['probability_perplexity'],6);self.assertAlmostEqual(r['code_perplexity'],2);self.assertAlmostEqual(r['loss'],0)
    def test_two_orthogonal_targets_by_hand(self):
        r=m.contrastive([[1,0],[0,1]],[[1,0],[0,1]],[[1],[0]],kappa=1)
        self.assertAlmostEqual(r['loss'],np.log1p(np.exp(-1)))
    def test_cosine_context_and_target_gradients_by_central_difference(self):
        c=np.array([[1.,.2],[.2,1.],[-.7,.4]]);q=np.array([[.8,.3],[-.2,.9],[-1.,-.2]]);ix=[[1,2],[0,2],[0,1]];g=m.contrastive(c,q,ix);eps=1e-5
        for key,x in [('context_gradient',c),('target_gradient',q)]:
            for i in np.ndindex(x.shape):
                a=x.copy();b=x.copy();a[i]+=eps;b[i]-=eps
                f=lambda v:m.contrastive(v if key=='context_gradient' else c,v if key=='target_gradient' else q,ix)['loss']
                self.assertAlmostEqual(g[key][i],(f(a)-f(b))/(2*eps),delta=3e-9)
    def test_equal_positive_negatives_are_removed(self):
        r=m.demo()['duplicate_example'];self.assertEqual(r['loss'],0);np.testing.assert_array_equal(np.array(r['probabilities'])[:,1],0);np.testing.assert_array_equal(r['context_gradient'],0)
    def test_repeated_negative_indices_count_with_multiplicity(self):
        r=m.contrastive([[1,0],[0,1]],[[1,0],[0,1]],[[1,1],[0,0]],kappa=1)
        self.assertAlmostEqual(r['loss'],np.log1p(2*np.exp(-1)))
    def test_training_decreases_only_the_declared_context_objective(self):
        r=m.demo();self.assertTrue((np.diff(r['training_losses'])<0).all());self.assertAlmostEqual(r['training_losses'][-1],.46435581738626663)
    def test_reject_invalid_shapes_probabilities_and_parameters(self):
        l=np.zeros((1,1,2));e=np.ones((1,2,1))
        for tau in [0,True,float('nan'),'bad']:
            with self.assertRaises(ValueError):m.quantize(l,e,tau)
        for bad in [np.zeros_like(l),np.ones_like(l),np.full_like(l,np.nan)]:
            with self.assertRaises(ValueError):m.quantize(l,e,uniforms=bad)
        with self.assertRaises(ValueError):m.span_mask(8,[1,1],2)
        with self.assertRaises(ValueError):m.contrastive([[0,0],[1,0]],[[1,0],[0,1]],[[1],[0]])
        with self.assertRaises(ValueError):m.contrastive([[1,0],[0,1]],[[1,0],[0,1]],[[0],[1]])

class ArticleExamples(unittest.TestCase):
 def test_displayed_computations(self):
  r=m.demo()
  if name=='wav2vec2':
   self.assertAlmostEqual(r['training_losses'][0],2.076874682252377);self.assertAlmostEqual(r['training_losses'][-1],.46435581738626663)
   self.assertAlmostEqual(r['diversity']['loss'],.04978228391529471);self.assertAlmostEqual(r['uniform_diversity']['probability_perplexity'],6);self.assertAlmostEqual(r['uniform_diversity']['code_perplexity'],2)
   self.assertEqual(sum(r['mask']),6);self.assertEqual(r['geometry'],dict(frames=49,stride_samples=320,receptive_field_samples=400));self.assertEqual(r['duplicate_example']['loss'],0)
  else:
   self.assertAlmostEqual(r['teacher']['inertia'][0],.0408);self.assertAlmostEqual(r['teacher']['inertia'][-1],.0168)
   self.assertAlmostEqual(r['training_losses'][0],1.935602527659059);self.assertAlmostEqual(r['training_losses'][-1],.7516308898154334)
   self.assertEqual(r['teacher']['labels'],r['next_teacher']['labels']);self.assertEqual(sum(r['mask']),6)
   self.assertEqual(r['entropy']['stable'],0);self.assertEqual(r['entropy']['global_relabel'],0);self.assertAlmostEqual(r['entropy']['inconsistent'],math.log(2))
 def test_exercise_arithmetic_and_edge_cases(self):
  if name=='wav2vec2':
   q=[[1,0],[0,1]]
   self.assertAlmostEqual(m.contrastive(q,q,[[1],[0]],kappa=1)['loss'],math.log1p(math.exp(-1)))
   self.assertAlmostEqual(m.contrastive(q,q,[[1,1],[0,0]],kappa=1)['loss'],math.log1p(2*math.exp(-1)))
   l=np.array([[[.2,-.1]]]);books=np.array([[[-1.],[1.]]]);a=l.copy();b=l.copy();a[0,0,0]+=1e-5;b[0,0,0]-=1e-5
   np.testing.assert_array_equal(m.quantize(a,books)['features'],m.quantize(b,books)['features']);self.assertGreater(abs(m.quantizer_vjp(l,books,[[1.]])['logits'][0,0,0]),.5)
  else:
   x=[[1.,0],[1.,0]];e=[[0.,1],[0.,-1]];mask=[True,False]
   self.assertAlmostEqual(m.prediction(x,[0,1],e,mask,weights=(1,0))['loss'],math.log(2))
   self.assertAlmostEqual(m.prediction(x,[0,1],e,mask,weights=(1,1))['loss'],2*math.log(2))
   aligned=m.align_labels([0,1,2,3,4,5,0],4,ratio=2);self.assertEqual(aligned['retained_frames'],3);np.testing.assert_array_equal(aligned['indices'],[0,2,4])
   self.assertEqual(m.prediction(x,[0,0],[[1.,0]],mask)['loss'],0)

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
            self.assertEqual(text.count('**Answer:**' if locale=='en' else '<strong>答案：</strong>'),4)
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
        folder=ROOT/'public/examples/audio'/TOPIC;data=json.loads((folder/'data.json').read_text())
        self.assertEqual(data['programSHA256'],hashlib.sha256(program(read('en')).encode()).hexdigest())
        equivalent(self,data['result'],m.demo())
        for locale in ('en','zh'):
            text=read(locale);self.assertEqual(text.count('<figure data-speech-ssl-figure='),1)
            for suffix in ('','-mobile'):
                name=f'/examples/audio/{TOPIC}/{locale}{suffix}.svg';self.assertIn(name,text)
                svg=ET.parse(ROOT/'public'/name.lstrip('/')).getroot();self.assertEqual(svg.attrib['role'],'img')
                for tag in ('title','desc'):self.assertTrue(svg.find('{http://www.w3.org/2000/svg}'+tag).text)



if __name__=='__main__':unittest.main()
