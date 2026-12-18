"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='multilingual-nlp';FORMULAS=6;CODE_LINES=85;name='multilingual';KIND='concept'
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

class MultilingualTests(unittest.TestCase):
    def test_known_row_rotation_and_heldout_labels(self):
        r=m.demo();np.testing.assert_allclose(r['mapping'],[[0,-1],[1,0]],atol=1e-14)
        self.assertLess(r['seed_squared_error'],1e-28);self.assertEqual(r['aligned']['accuracy'],1);self.assertEqual(r['raw_heldout_accuracy'],0)

    def test_orthogonal_map_preserves_all_dot_products(self):
        r=m.demo();x=np.array(r['source']);w=np.array(r['mapping'])
        np.testing.assert_allclose((x@w)@(x@w).T,x@x.T,atol=1e-14)

    def test_objective_matches_trace_bound_and_angle_search(self):
        x=m.vectors([[1,2],[2,-1],[-1,3]]);y=m.vectors([[2,1],[-1,-2],[3,0]])
        fitted=m.fit(x,y,[(0,0),(1,1),(2,2)]);minimum=6-2*np.linalg.svd(x.T@y,compute_uv=False).sum()
        self.assertAlmostEqual(fitted['seed_squared_error'],minimum)
        for angle in np.linspace(0,2*np.pi,501):
            q=np.array([[np.cos(angle),-np.sin(angle)],[np.sin(angle),np.cos(angle)]])
            for w in [q,q@np.diag([1,-1])]:self.assertLessEqual(minimum,np.sum((x@w-y)**2)+1e-12)

    def test_rank_deficiency_exposes_two_equal_seed_fits(self):
        r=m.demo()['nonidentifiable'];self.assertFalse(r['unique']);self.assertEqual(r['rank'],1)
        for key in ['first_mapping','alternative_mapping']:np.testing.assert_allclose(np.array([[1.,0.]])@r[key],[[1,0]])
        self.assertNotEqual(r['first_predictions'][1],r['alternative_predictions'][1])

    def test_nonisometry_leaves_positive_residual(self):
        self.assertGreater(m.demo()['distorted_seed_squared_error'],.01)

    def test_seed_order_does_not_change_optimum(self):
        x=[[1,0],[0,1]];y=[[0,1],[-1,0]]
        np.testing.assert_allclose(m.fit(x,y,[(0,0),(1,1)])['mapping'],m.fit(x,y,[(1,1),(0,0)])['mapping'],atol=1e-14)

    def test_test_dictionary_rejects_label_leakage(self):
        f=m.fit([[1,0],[0,1]],[[1,0],[0,1]],[(0,0)])
        for test in [[(0,0)],[(1,0)],[(0,1)]]:
            with self.assertRaises(ValueError):m.evaluate(f,test)

    def test_sampling_ratios_and_zero_count_policy(self):
        p=m.language_sampling([10000,100],.3);self.assertAlmostEqual(p[0]/p[1],100**.3)
        np.testing.assert_allclose(m.language_sampling([100,0,1],0),[.5,0,.5]);np.testing.assert_allclose(m.language_sampling([3,1],1),[.75,.25])
        self.assertAlmostEqual((p[1]/100)/(p[0]/10000),100**.7)

    def test_sampling_scale_invariance(self):
        np.testing.assert_allclose(m.language_sampling([3,1,8],.3),m.language_sampling([300,100,800],.3),atol=1e-15)

    def test_macro_does_not_hide_small_language(self):
        r=m.aggregate([90,1],[100,10]);self.assertAlmostEqual(r['micro'],91/110);self.assertEqual(r['macro'],.5)

    def test_cosine_zero_and_duplicate_tie_contract(self):
        self.assertEqual(m.nearest([[1,0]],[[1,0],[1,0]],np.eye(2))['indices'],[0])
        with self.assertRaises(ValueError):m.vectors([[0,0]])
        with self.assertRaises(ValueError):m.nearest([[1,0]],[[1,0]],np.diag([2.,1.]))

    def test_invalid_shapes_dictionary_and_counts(self):
        with self.assertRaises(ValueError):m.fit([[1,0]],[[1,0,0]],[(0,0)])
        with self.assertRaises(ValueError):m.pairs([(0,0),(0,1)],2,2)
        with self.assertRaises(ValueError):m.pairs([(True,0)],2,2)
        for n,a in [([0,0],.3),([-1,2],.3),([1,2],True),([1,2],1.1)]:
            with self.assertRaises(ValueError):m.language_sampling(n,a)
        with self.assertRaises(ValueError):m.aggregate([1],[0])

class ArticleExamples(unittest.TestCase):
 def test_displayed_computations(self):
  r=m.demo()
  if name=='dialogue':
   self.assertEqual(r['no_query']['action'],'handoff');self.assertAlmostEqual(r['no_query']['value'],-.2)
   self.assertEqual(r['one_query']['action'],'ask');self.assertAlmostEqual(r['one_query']['value'],.5)
   self.assertAlmostEqual(r['after_north']['value'],.644);self.assertAlmostEqual(r['after_north']['action_values']['offer:0'],.6)
   np.testing.assert_allclose([x['posterior'] for x in r['trace']],[[.9,.1],[.5,.5],[.9,.1]])
  elif name=='semantic_parsing':
   self.assertAlmostEqual(r['initial_training_loss'],0);np.testing.assert_allclose(r['initial_training_gradient'],0,atol=1e-14)
   self.assertEqual(r['initial_on_b']['best_program'],('literal',2));self.assertEqual(r['trained_on_b']['program_answer'],1)
   self.assertEqual(len(r['training_loss']),101);self.assertLess(r['training_loss'][-1],r['training_loss'][0])
   np.testing.assert_allclose(r['marginal_vs_program']['probabilities'],[3/7,2/7,2/7])
  elif name=='multilingual':
   self.assertEqual(r['seed_pairs'],[(0,0),(2,2),(4,4)]);self.assertEqual(r['heldout_pairs'],[(1,1),(3,3),(5,5)])
   self.assertEqual(r['raw_heldout_accuracy'],0);self.assertEqual(r['aligned']['accuracy'],1)
   self.assertFalse(r['nonidentifiable']['unique']);self.assertGreater(r['distorted_seed_squared_error'],0)
   self.assertAlmostEqual(r['aggregation']['micro'],91/110);self.assertEqual(r['aggregation']['macro'],.5)
  else:
   self.assertEqual(len(r['pool']),12);self.assertEqual(len(r['test']),10)
   for method in ['scratch','transfer']:self.assertEqual(sum(x['subsets'] for x in r[method]),1070)
   for metric,expected in [('micro',.65),('macro',.625)]:self.assertAlmostEqual(r['scratch'][1]['mean'][metric],expected)
   self.assertAlmostEqual(r['transfer'][1]['mean']['micro'],.8);self.assertAlmostEqual(r['transfer'][1]['mean']['macro'],.5)
   self.assertAlmostEqual(r['transfer'][2]['mean']['micro'],.8+.2/66);self.assertAlmostEqual(r['transfer'][2]['mean']['macro'],.5+.5/66)
 def test_exercise_arithmetic_and_edge_cases(self):
  if name=='dialogue':
   result=m.update(m.model(transition=[[.8,.2],[.3,.7]]),[1.,0.],0)
   self.assertAlmostEqual(result['evidence'],.74);np.testing.assert_allclose(result['posterior'],[36/37,1/37])
   self.assertAlmostEqual(-.1+.82*(39/41)+.18*(-.2),.644)
   self.assertEqual(m.demo()['metrics']['joint_goal_accuracy'],0);self.assertEqual(m.demo()['metrics']['slot_accuracy'],.5)
  elif name=='semantic_parsing':
   r=m.demo();self.assertFalse(m.equal(True,1));self.assertEqual(r['marginal_vs_program']['program_answer'],1);self.assertEqual(r['marginal_vs_program']['marginal_answer'],2)
   self.assertGreater(2/7+2/7,3/7)
   for form in r['forms']:self.assertEqual(m.execute(form,r['world_a']),2)
   self.assertEqual([m.execute(form,r['world_b']) for form in r['forms']],[1,2,2])
  elif name=='multilingual':
   x=np.array([[1.,0.]]);a=np.eye(2);b=np.diag([1.,-1.]);np.testing.assert_array_equal(x@a,x@b)
   self.assertFalse(np.array_equal(np.array([[0.,1.]])@a,np.array([[0.,1.]])@b))
   p=m.language_sampling([10000,100],.3);self.assertAlmostEqual(p[0]/p[1],100**.3);self.assertAlmostEqual((p[1]/100)/(p[0]/10000),100**.7)
  else:
   r=m.demo();np.testing.assert_allclose([x['mean'] for x in r['rare_bright_posteriors']],[.9,.6,.45])
   np.testing.assert_allclose([x['variance'] for x in r['rare_bright_posteriors']],[.03,.06,.0495])
   self.assertGreater(r['transfer'][1]['mean']['micro'],r['scratch'][1]['mean']['micro']);self.assertLess(r['transfer'][1]['mean']['macro'],r['scratch'][1]['mean']['macro'])
   pool,test=m.invented_data();strong=m.evaluate(m.fit(pool,r['prior'],4),test);self.assertEqual(strong['per_group']['rare']['accuracy'],0)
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
        folder=ROOT/'public/examples/nlp'/TOPIC;data=json.loads((folder/'data.json').read_text())
        self.assertEqual(data['programSHA256'],hashlib.sha256(program(read('en')).encode()).hexdigest())
        equivalent(self,data['result'],m.demo())
        for locale in ('en','zh'):
            text=read(locale);self.assertEqual(text.count('<figure data-dialogue-transfer-figure='),1)
            for suffix in ('','-mobile'):
                name=f'/examples/nlp/{TOPIC}/{locale}{suffix}.svg';self.assertIn(name,text)
                svg=ET.parse(ROOT/'public'/name.lstrip('/')).getroot();self.assertEqual(svg.attrib['role'],'img')
                for tag in ('title','desc'):self.assertTrue(svg.find('{http://www.w3.org/2000/svg}'+tag).text)



if __name__=='__main__':unittest.main()
