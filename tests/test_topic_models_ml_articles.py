"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='topic-models';FORMULAS=7;CODE_LINES=101;name='topic_models'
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
import numpy as np
import copy,itertools,math,unittest
import numpy as np


class TopicModelChecks(unittest.TestCase):
    def test_hand_responsibility_and_one_full_em_update(self):
        q,ll=m.expectation([[2,1]],[[.6,.4]],[[.8,.2],[.1,.9]])
        np.testing.assert_allclose(q,[[[12/13,1/4],[1/13,3/4]]],rtol=0,atol=1e-14)
        theta,phi,after=m.step([[2,1]],[[.6,.4]],[[.8,.2],[.1,.9]])
        np.testing.assert_allclose(theta,[[109/156,47/156]],rtol=0,atol=1e-14)
        np.testing.assert_allclose(phi,[[96/109,13/109],[8/47,39/47]],rtol=0,atol=1e-14)
        self.assertAlmostEqual(ll,math.log(.52*.52*.48));self.assertAlmostEqual(after,2*math.log(2/3)+math.log(1/3))
    def test_token_assignment_enumeration_matches_evidence_and_posteriors(self):
        theta=np.array([[.6,.4]]);phi=np.array([[.8,.2],[.1,.9]]);words=[0,0,1]
        states=list(itertools.product(range(2),repeat=3));masses=[math.prod(theta[0,z]*phi[z,w] for z,w in zip(state,words)) for state in states];total=sum(masses)
        q,ll=m.expectation([[2,1]],theta,phi);self.assertAlmostEqual(math.exp(ll),total)
        for i,w in enumerate(words):
            for k in range(2):self.assertAlmostEqual(q[0,k,w],sum(p for z,p in zip(states,masses) if z[i]==k)/total)
    def test_expected_counts_and_empty_rows(self):
        x=np.array([[2,1],[0,0],[1,3]]);theta=np.array([[.3,.7],[.2,.8],[.9,.1]]);phi=np.array([[.8,.2],[.4,.6]])
        q,_=m.expectation(x,theta,phi);t,p,_=m.step(x,theta,phi);expected=np.zeros((3,2,2))
        for d in range(3):
            for k in range(2):
                for w in range(2):expected[d,k,w]=x[d,w]*q[d,k,w]
        np.testing.assert_allclose(expected.sum((1,2)),x.sum(1));np.testing.assert_allclose(t[1],theta[1]);np.testing.assert_allclose(t[[0,2]],expected.sum(2)[[0,2]]/x.sum(1)[[0,2],None]);np.testing.assert_allclose(p,expected.sum(0)/expected.sum((0,2))[:,None])
    def test_unused_topic_keeps_its_distribution(self):
        phi=np.array([[.6,.4],[.3,.7]]);t,p,_=m.step([[2,1],[0,2]],[[1,0],[1,0]],phi)
        np.testing.assert_array_equal(p[1],phi[1]);np.testing.assert_array_equal(t,[[1,0],[1,0]])
    def test_em_and_fixed_phi_fold_in_improve_only_their_observed_objective(self):
        x=np.array([[3,1,0],[0,1,3],[1,1,1]]);model=m.fit(x,steps=40);self.assertTrue(np.all(np.diff(model['log_likelihood'])>=-1e-10))
        phi=model['phi'].copy();folded=m.fold_in([[2,0,0],[0,0,2]],phi,steps=30);np.testing.assert_array_equal(phi,model['phi']);self.assertTrue(np.all(np.diff(folded['log_likelihood'])>=-1e-10))
        for row in [model['theta'],phi,folded['theta']]:np.testing.assert_allclose(row.sum(1),1)
        ll=sum(x[d,w]*math.log(sum(model['theta'][d,k]*phi[k,w] for k in range(2))) for d in range(3) for w in range(3) if x[d,w])
        self.assertAlmostEqual(ll,model['log_likelihood'][-1])
    def test_one_topic_is_empirical_corpus_unigram(self):
        x=np.array([[3,1],[1,0]]);r=m.fit(x,k=1,steps=1)
        np.testing.assert_allclose(r['phi'],[[4/5,1/5]]);np.testing.assert_array_equal(r['theta'],[[1],[1]])
    def test_topic_permutation_changes_names_not_probabilities(self):
        r=m.fit([[2,1,0],[0,1,2]],steps=20);x=[[2,1,0],[0,1,2]];q,ll=m.expectation(x,r['theta'],r['phi']);other,l2=m.expectation(x,r['theta'][:,::-1],r['phi'][::-1]);self.assertAlmostEqual(ll,l2);np.testing.assert_allclose(q[:,::-1],other)
    def test_word_permutation_preserves_likelihood(self):
        x=np.array([[3,1,0],[0,1,3]]);r=m.fit(x,steps=10);perm=[2,0,1]
        self.assertAlmostEqual(m.expectation(x,r['theta'],r['phi'])[1],m.expectation(x[:,perm],r['theta'],r['phi'][:,perm])[1])
    def test_vocabulary_ignores_only_reported_unseen_tokens(self):
        docs=[['x','x','y'],['y']];v=m.vocabulary(docs);self.assertEqual(v,['x','y']);x,ignored=m.vectorize([['new','x','new'],[]],v);np.testing.assert_array_equal(x,[[1,0],[0,0]]);self.assertEqual(ignored,[['new','new'],[]]);self.assertNotIn('new',v)
    def test_no_observed_tokens_keep_explicit_uniform_fold_in(self):
        r=m.fold_in([[0,0]],[[.9,.1],[.2,.8]]);np.testing.assert_array_equal(r['theta'],[[.5,.5]]);self.assertEqual(set(r['log_likelihood']),{0})
    def test_zero_probabilities_are_not_silently_clipped(self):
        with self.assertRaises(ValueError):m.expectation([[0,1]],[[1]],[[1,0]])
        q,ll=m.expectation([[1,0]],[[1]],[[1,0]]);self.assertEqual(ll,0);np.testing.assert_array_equal(q,[[[1,0]]])
    def test_perplexity_empty_and_floating_point_overflow_are_explicit(self):
        r=m.score([[0,0]],[[1]],[[.5,.5]]);self.assertIsNone(r['perplexity']);self.assertIsNone(r['log_perplexity']);self.assertEqual(r['perplexity_status'],'empty_target')
        r=m.score([[1,0]],[[1]],[[np.nextafter(0.,1.),1.]]);self.assertIsNone(r['perplexity']);self.assertEqual(r['perplexity_status'],'overflow');self.assertGreater(r['log_perplexity'],740)
    def test_counts_and_states_reject_invalid_values(self):
        for x in ([[1,-1]],[[.5,1]],[[float('nan')]],[[True]],[],[1,2],[[1e8]]):
            with self.subTest(x=x),self.assertRaises((ValueError,TypeError)):m.counts(x)
        for theta,phi in [([[.5]],[[.5,.5]]),([[1]],[[1.1,-.1]]),([[1,0]],[[.5,.5]]),([[float('inf')]],[[.5,.5]])]:
            with self.assertRaises(ValueError):m.expectation([[1,1]],theta,phi)
    def test_empty_training_and_invalid_controls(self):
        with self.assertRaises(ValueError):m.fit([[0,0]])
        for k in [True,0,17,1.5]:
            with self.assertRaises(ValueError):m.fit([[1,1]],k=k)
        for steps in [-1,True,1.5,2001]:
            with self.assertRaises(ValueError):m.fit([[1,1]],steps=steps)
    def test_inputs_unchanged_and_seed_repeatable(self):
        x=np.array([[3,1],[1,3]]);before=x.copy();a=m.fit(x,steps=5,seed=10);b=m.fit(x,steps=5,seed=10);np.testing.assert_array_equal(a['theta'],b['theta']);np.testing.assert_array_equal(x,before)
        theta=a['theta'].copy();phi=a['phi'].copy();m.step(x,theta,phi);np.testing.assert_array_equal(theta,a['theta']);np.testing.assert_array_equal(phi,a['phi'])
    def test_count_kl_and_token_likelihood_differ_by_constant(self):
        x=np.array([[2,1],[1,2]],float);r=m.fit(x,steps=3);p=r['theta']@r['phi'];prediction=x.sum(1,keepdims=True)*p
        kl=float(np.sum(x*np.log(x/prediction)-x+prediction));constant=float(np.sum(x*np.log(x))-np.sum(x.sum(1)*np.log(x.sum(1))))
        self.assertAlmostEqual(kl,constant-m.expectation(x,r['theta'],r['phi'])[1])
    def test_demo_scores_only_five_target_tokens(self):
        r=m.demo();self.assertEqual(r['held_out']['tokens'],5);self.assertEqual(r['unigram']['tokens'],5);self.assertEqual(r['ignored_observed'],[[],[],[],['unseen']]);self.assertEqual(len(r['log_likelihood']),81)
        self.assertAlmostEqual(r['held_out']['perplexity'],5.0178731454033);self.assertAlmostEqual(r['unigram']['perplexity'],6.62112331061452)

class ArticleExamples(unittest.TestCase):
 def test_displayed_computations(self):
  r=m.demo()
  if name=='topic_models':
   self.assertAlmostEqual(r['log_likelihood'][0],-41.746873,delta=5e-7);self.assertAlmostEqual(r['log_likelihood'][-1],-29.021147,delta=5e-7);self.assertAlmostEqual(r['held_out']['perplexity'],5.017873,delta=5e-7);self.assertAlmostEqual(r['unigram']['perplexity'],6.621123,delta=5e-7);self.assertEqual(r['held_out']['tokens'],5)
  else:
   self.assertEqual(r['exact']['states'],256);self.assertEqual(r['sample']['kept'],70);self.assertAlmostEqual(r['exact']['log_evidence'],-12.485709,delta=5e-7);self.assertAlmostEqual(r['max_predictive_error'],.014450,delta=5e-7);np.testing.assert_allclose(r['exact']['posterior_predictive'][0],[.485291,.201651,.204976,.108082],rtol=0,atol=5e-7)
 def test_exercise_arithmetic_and_failures(self):
  if name=='topic_models':
   self.assertAlmostEqual((2*(12/13)+1/4)/3,109/156)
   r=m.fold_in([[0,0]],[[.9,.1],[.2,.8]]);np.testing.assert_array_equal(r['theta'],[[.5,.5]])
  else:
   d,w,a,b=m.prepare([[0,0,1],[1]],2,2);nd,nw=m.tables(d,w,np.array([0,0,1,1]),2,2,2);np.testing.assert_allclose(m.local(nd,nw,0,0,a,b),[25/28,3/28]);np.testing.assert_allclose(m.conditional([[0,0,1],[1]],[0,0,1,1],0,2,2),[9/11,2/11])
   np.testing.assert_allclose(m.exact([[]],2,2,eta=[.2,.8])['posterior_predictive'],[[.2,.8]])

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
            self.assertEqual(data['topic'],TOPIC);self.assertEqual(data['kind'],'concept')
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
        sources=[s['id'] for s in meta['sources']];self.assertEqual(guide['sources'],sources)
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
            text=read(locale);self.assertEqual(text.count('<figure data-topic-model-figure='),1)
            for suffix in ('','-mobile'):
                name=f'/examples/nlp/{TOPIC}/{locale}{suffix}.svg';self.assertIn(name,text)
                svg=ET.parse(ROOT/'public'/name.lstrip('/')).getroot();self.assertEqual(svg.attrib['role'],'img')
                for tag in ('title','desc'):self.assertTrue(svg.find('{http://www.w3.org/2000/svg}'+tag).text)


if __name__=='__main__':unittest.main()
