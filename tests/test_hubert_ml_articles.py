"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='hubert';FORMULAS=8;CODE_LINES=144;name='hubert';KIND='concept'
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


class HubertChecks(unittest.TestCase):
    def test_lloyd_centers_and_monotone_distortion(self):
        r=m.cluster([[-2.],[-1.],[1.],[2.]],[[-2.],[2.]])
        np.testing.assert_allclose(r['centers'],[[-1.5],[1.5]]);np.testing.assert_array_equal(r['labels'],[0,0,1,1]);self.assertTrue((np.diff(r['inertia'])<=1e-14).all());self.assertEqual(r['inertia'][-1],1)
    def test_empty_cluster_retains_center(self):
        r=m.cluster([[0.],[0.]],[[0.],[9.]])
        np.testing.assert_array_equal(r['centers'],[[0.],[9.]]);np.testing.assert_array_equal(r['labels'],[0,0])
    def test_center_permutation_only_renames_labels_without_ties(self):
        x=[[-2.],[-1.],[1.],[2.]];a=m.cluster(x,[[-2.],[2.]]);b=m.cluster(x,[[2.],[-2.]])
        np.testing.assert_array_equal(a['labels'],1-b['labels']);np.testing.assert_allclose(a['inertia'],b['inertia'])
    def test_masked_context_cannot_read_hidden_values(self):
        r=m.demo();x=np.array(r['features']);mask=np.array(r['mask']);changed=x.copy();changed[mask]+=5
        np.testing.assert_array_equal(m.masked_context(x,mask),m.masked_context(changed,mask));np.testing.assert_array_equal(m.masked_context(x,mask)[~mask],x[~mask])
    def test_no_visible_context_is_explicit_failure(self):
        with self.assertRaises(ValueError):m.masked_context([[1.],[2.],[3.]],[True,True,True])
    def test_uniform_head_and_separate_partition_means(self):
        r=m.prediction([[1.,0],[1.,0]],[0,1],[[0.,1],[0.,-1]],[True,False],weights=(1,1))
        self.assertAlmostEqual(r['masked_mean'],np.log(2));self.assertAlmostEqual(r['unmasked_mean'],np.log(2));self.assertAlmostEqual(r['loss'],2*np.log(2))
    def test_cosine_head_gradients_by_central_difference(self):
        x=np.array([[1.,.2],[.4,1.],[-.6,.8]]);e=np.array([[1.,.1],[-.2,1.],[-1.,-.2]]);y=[0,1,2];mask=[True,False,True];g=m.prediction(x,y,e,mask,weights=(.7,.3));eps=1e-5
        for key,v in [('feature_gradient',x),('embedding_gradient',e)]:
            for i in np.ndindex(v.shape):
                a=v.copy();b=v.copy();a[i]+=eps;b[i]-=eps
                f=lambda z:m.prediction(z if key=='feature_gradient' else x,y,z if key=='embedding_gradient' else e,mask,weights=(.7,.3))['loss']
                self.assertAlmostEqual(g[key][i],(f(a)-f(b))/(2*eps),delta=4e-9)
    def test_unweighted_frames_have_zero_feature_gradient(self):
        r=m.demo();mask=np.array(r['mask']);np.testing.assert_array_equal(np.array(r['initial']['feature_gradient'])[~mask],0);self.assertAlmostEqual(sum(r['initial']['row_weights']),1)
    def test_global_label_permutation_preserves_head_loss_and_gradient(self):
        r=m.demo();x=np.array(r['context']);e=np.array(r['teacher']['centers']);y=np.array(r['teacher']['labels']);mask=r['mask'];order=np.array([2,0,1]);inverse=np.argsort(order)
        a=m.prediction(x,y,e,mask);b=m.prediction(x,inverse[y],e[order],mask)
        self.assertAlmostEqual(a['loss'],b['loss']);np.testing.assert_allclose(a['feature_gradient'],b['feature_gradient'],atol=1e-14)
    def test_supplied_features_labels_and_centers_are_not_mutated(self):
        r=m.demo();x=np.array(r['features']);e=np.array(r['teacher']['centers']);y=np.array(r['teacher']['labels']);before=[v.copy() for v in (x,e,y)]
        m.cluster(x,e);m.prediction(x,y,e,r['mask'])
        for a,b in zip((x,e,y),before):np.testing.assert_array_equal(a,b)
    def test_consistency_bound_and_global_renaming(self):
        r=m.demo()['entropy'];self.assertEqual(r['stable'],0);self.assertEqual(r['global_relabel'],0);self.assertAlmostEqual(r['inconsistent'],np.log(2))
    def test_label_rates_and_short_target_trimming(self):
        a=m.align_labels([0,0,1,1,2,2],3,2);np.testing.assert_array_equal(a['labels'],[0,1,2]);np.testing.assert_array_equal(a['indices'],[0,2,4])
        self.assertEqual(m.align_labels([0,0,1,1,2],4,2)['retained_frames'],2);np.testing.assert_array_equal(m.align_labels([0,1,2],3,1)['indices'],[0,1,2])
    def test_training_and_an_offline_refresh_need_not_change_labels(self):
        r=m.demo();self.assertTrue((np.diff(r['training_losses'])<0).all());self.assertAlmostEqual(r['training_losses'][-1],.7516308898154334);np.testing.assert_array_equal(r['teacher']['labels'],r['next_teacher']['labels'])
    def test_collapsed_one_cluster_can_have_zero_loss_without_learning(self):
        r=m.prediction([[1.,.2],[.2,1.]],[0,0],[[1.,0]],[True,True])
        self.assertEqual(r['loss'],0);np.testing.assert_array_equal(r['feature_gradient'],0)
    def test_empty_weighted_partition_is_not_silently_zero(self):
        with self.assertRaises(ValueError):m.prediction([[1.,0]],[0],[[1.,0]],[False])
        a=m.prediction([[1.,0]],[0],[[1.,0]],[False],weights=(0,1));self.assertIsNone(a['masked_mean']);self.assertEqual(a['loss'],0)
    def test_reject_invalid_labels_masks_rates_and_temperatures(self):
        for tau in [0,True,float('nan'),'bad']:
            with self.assertRaises(ValueError):m.prediction([[1.,0]],[0],[[1.,0]],[True],tau=tau)
        with self.assertRaises(ValueError):m.prediction([[1.,0]],[True],[[1.,0]],[True])
        with self.assertRaises(ValueError):m.prediction([[1.,0]],[0],[[1.,0]],[1])
        with self.assertRaises(ValueError):m.prediction([[1.,0]],[0],[[1.,0]],[True],weights=(-1,1))
        with self.assertRaises(ValueError):m.align_labels([0],2,2)
        with self.assertRaises(ValueError):m.cluster([[1.]],[[1.]],iterations=True)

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
