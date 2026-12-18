"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='semantic-parsing';FORMULAS=6;CODE_LINES=162;name='semantic_parsing';KIND='concept'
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

class SemanticParsingTests(unittest.TestCase):
    def setUp(self):self.a=m.demo()['world_a'];self.b=m.demo()['world_b']

    def test_composition_precedence_and_negation(self):
        p=m.programs('which pale or red and square objects?')[0]
        self.assertEqual(m.execute(p,self.a),frozenset(['a','b']))
        q=m.programs('which (pale or red) and square objects?')[0]
        self.assertEqual(m.execute(q,self.a),frozenset(['b']))
        self.assertEqual(m.execute(m.programs('which not pale objects?')[0],self.a),frozenset(['c']))

    def test_lexical_ambiguity_remains_explicit(self):
        forms=m.programs('how many light objects?');self.assertEqual(len(forms),2)
        self.assertEqual([m.execute(p,self.b) for p in forms],[1,2])

    def test_set_integer_and_boolean_are_different_types(self):
        self.assertEqual(m.result_type(m.programs('which pale objects?')[0]),'set')
        self.assertEqual(m.result_type(m.programs('how many pale objects?')[0]),'int')
        self.assertEqual(m.result_type(m.programs('are any pale objects?')[0]),'bool')
        self.assertFalse(m.equal(True,1))
        with self.assertRaises(ValueError):m.loss_grad(np.zeros(7),m.programs('are any pale objects?'),self.a,1)

    def test_denotation_gradient_by_all_parameter_differences(self):
        forms=m.programs('how many light objects?',True);theta=np.linspace(-.3,.4,7)
        for rows,y in [(self.a,2),(self.b,1),(self.b,2)]:
            gradient=m.loss_grad(theta,forms,rows,y)['gradient']
            for i in range(7):
                high=theta.copy();low=theta.copy();high[i]+=1e-6;low[i]-=1e-6
                numeric=(m.loss_grad(high,forms,rows,y)['loss']-m.loss_grad(low,forms,rows,y)['loss'])/2e-6
                self.assertAlmostEqual(gradient[i],numeric,places=8)

    def test_all_programs_agree_so_answer_supervision_has_zero_gradient(self):
        r=m.demo();self.assertAlmostEqual(r['initial_training_loss'],0)
        np.testing.assert_allclose(r['initial_training_gradient'],0,atol=1e-14)
        self.assertEqual(r['initial_on_a']['program_answer'],2);self.assertEqual(r['initial_on_b']['program_answer'],2)
        self.assertEqual(r['initial_on_b']['best_program'],('literal',2))

    def test_extra_world_disambiguates_training(self):
        r=m.demo();self.assertLess(r['training_loss'][-1],r['training_loss'][0]);self.assertTrue(np.all(np.diff(r['training_loss'])<=1e-12))
        self.assertEqual(r['trained_on_b']['program_answer'],1);self.assertEqual(r['trained_on_b']['marginal_answer'],1)

    def test_program_map_differs_from_answer_marginal_map(self):
        r=m.demo()['marginal_vs_program'];np.testing.assert_allclose(r['probabilities'],[3/7,2/7,2/7])
        self.assertEqual(r['program_answer'],1);self.assertEqual(r['marginal_answer'],2)

    def test_candidate_permutation_preserves_answer_probability(self):
        forms=m.programs('how many light objects?',True);theta=np.arange(7)/10
        a=m.predict(theta,forms,self.b);b=m.predict(theta,forms[::-1],self.b)
        left={x['answer']:x['probability'] for x in a['answer_distribution']};right={x['answer']:x['probability'] for x in b['answer_distribution']}
        self.assertEqual(left.keys(),right.keys())
        for key in left:self.assertAlmostEqual(left[key],right[key],delta=1e-15)

    def test_impossible_denotation_is_reported(self):
        with self.assertRaises(ValueError):m.loss_grad(np.zeros(7),m.programs('how many pale objects?'),self.a,20)

    def test_no_silent_token_dropping_or_ill_typed_execution(self):
        for q in ['which red objects? DROP','which 3 red objects?','which blue objects??','which (red objects?','which alien objects?','which red and objects?']:
            with self.assertRaises(ValueError):m.programs(q)
        for p in [('count',('literal',2)),('and',('literal',2),('eq','color','red')),('literal',True),('sql','DROP')]:
            with self.assertRaises(ValueError):m.execute(p,self.a)

    def test_world_validation_and_input_copy(self):
        copy=m.world(self.a);self.a[0]['color']='blue';self.assertEqual(copy[0]['color'],'pale')
        with self.assertRaises(ValueError):m.world([copy[0],copy[0]])
        with self.assertRaises(ValueError):m.world([])

    def test_score_and_candidate_bounds(self):
        with self.assertRaises(ValueError):m.distribution(np.full(7,np.nan),m.programs('which red objects?'))
        with self.assertRaises(ValueError):m.programs('which '+' and '.join(['light']*8)+' objects?')
        with self.assertRaises(ValueError):m.programs('which red objects?',True)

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
