"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='low-resource-languages';FORMULAS=6;CODE_LINES=90;name='low_resource';KIND='concept'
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
import math
import unittest
import numpy as np

class LowResourceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.result=m.demo()

    def test_beta_posterior_update_by_hand(self):
        updates=self.result['rare_bright_posteriors'];np.testing.assert_allclose([r['mean'] for r in updates],[.9,.6,.45])
        self.assertAlmostEqual(updates[2]['alpha'],1.8);self.assertAlmostEqual(updates[2]['beta'],2.2)
        self.assertAlmostEqual(updates[2]['variance'],1.8*2.2/(16*5))
        np.testing.assert_allclose([r['variance'] for r in updates],[.03,.06,.0495])

    def test_scratch_and_transfer_zero_label_metrics(self):
        self.assertEqual(self.result['scratch'][0]['mean']['micro'],.5)
        r=self.result['zero_label_transfer'];self.assertEqual(r['micro'],.8);self.assertEqual(r['macro'],.5);self.assertEqual(r['worst_group'],0)

    def test_budget_one_exact_expectation_and_negative_transfer(self):
        scratch=self.result['scratch'][1]['mean'];transfer=self.result['transfer'][1]['mean']
        self.assertAlmostEqual(scratch['micro'],.65);self.assertAlmostEqual(scratch['macro'],.625)
        self.assertAlmostEqual(transfer['micro'],.8);self.assertAlmostEqual(transfer['macro'],.5)
        self.assertGreater(transfer['micro'],scratch['micro']);self.assertLess(transfer['macro'],scratch['macro'])

    def test_budget_two_rare_pair_probability(self):
        transfer=self.result['transfer'][2]['mean'];self.assertAlmostEqual(transfer['micro'],.8+.2/66)
        self.assertAlmostEqual(transfer['macro'],.5+.5/66)

    def test_enumeration_counts_and_full_budget(self):
        for method in ['scratch','transfer']:
            for row in self.result[method]:self.assertEqual(row['subsets'],math.comb(12,row['budget']))
            self.assertEqual(self.result[method][-1]['mean']['macro'],1);self.assertEqual(self.result[method][-1]['subset_std']['macro'],0)
            self.assertEqual(sum(x['subsets'] for x in self.result[method]),1070)

    def test_subset_variation_is_kept_visible(self):
        r=self.result['scratch'][1];self.assertGreater(r['subset_std']['macro'],0)
        self.assertEqual(r['minimum_macro'],.5);self.assertEqual(r['maximum_macro'],.75)

    def test_stronger_wrong_prior_can_survive_all_available_labels(self):
        pool,test=m.invented_data();r=m.evaluate(m.fit(pool,{'bright':.9,'dim':.1},strength=4),test)
        self.assertEqual(r['per_group']['common']['accuracy'],1);self.assertEqual(r['per_group']['rare']['accuracy'],0)

    def test_annotation_order_does_not_change_posterior(self):
        pool,_=m.invented_data();a=m.fit(pool);b=m.fit(pool[::-1])
        for group in ['common','rare']:
            for cue in m.CUES:self.assertEqual(m.posterior(a,group,cue),m.posterior(b,group,cue))

    def test_unseen_group_uses_declared_prior(self):
        r=m.posterior(m.fit([]),'unseen','bright');self.assertEqual(r['target_labels'],0);self.assertEqual(r['mean'],.5)

    def test_leakage_and_duplicate_ids_rejected(self):
        pool,test=m.invented_data()
        with self.assertRaises(ValueError):m.evaluate(m.fit(pool[:1]),pool[:1])
        with self.assertRaises(ValueError):m.learning_curve(pool,pool,[0])
        with self.assertRaises(ValueError):m.fit([pool[0],pool[0]])

    def test_zero_label_curve_and_stable_inputs(self):
        pool,test=m.invented_data();model=m.fit(pool[:1]);pool[0]['label']=0
        self.assertEqual(m.posterior(model,'common','bright')['mean'],2/3)
        self.assertEqual(m.learning_curve([],test,[0])[0]['subsets'],1)

    def test_invalid_priors_budgets_and_labels(self):
        for prior in [{'bright':0,'dim':.5},{'bright':1,'dim':.5},{'bright':np.nan,'dim':.5},{}]:
            with self.assertRaises(ValueError):m.fit([],prior)
        for strength in [0,-1,np.nan,True]:
            with self.assertRaises(ValueError):m.fit([],strength=strength)
        pool,test=m.invented_data()
        for budgets in [[True],[13],[0,0]]:
            with self.assertRaises(ValueError):m.learning_curve(pool,test,budgets)
        pool[0]['label']=True
        with self.assertRaises(ValueError):m.fit(pool)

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
