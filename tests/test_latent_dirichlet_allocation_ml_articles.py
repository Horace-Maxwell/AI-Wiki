"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='latent-dirichlet-allocation';FORMULAS=8;CODE_LINES=107;name='lda'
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


def urn_joint(documents,z,k,v,a,b):
    # Independent sequential Polya-urn multiplication; no gamma functions.
    a=np.broadcast_to(np.asarray(a,float),(k,));b=np.broadcast_to(np.asarray(b,float),(v,));doc=[[0]*k for _ in documents];word=[[0]*v for _ in range(k)];mass=1.;i=0
    for d,tokens in enumerate(documents):
        for w in tokens:
            topic=z[i];mass*=(doc[d][topic]+a[topic])/(sum(doc[d])+a.sum());mass*=(word[topic][w]+b[w])/(sum(word[topic])+b.sum());doc[d][topic]+=1;word[topic][w]+=1;i+=1
    return mass


class LdaChecks(unittest.TestCase):
    def test_removed_token_conditional_is_nine_over_eleven(self):
        np.testing.assert_allclose(m.conditional([[0,0,1],[1]],[0,0,1,1],0,2,2),[9/11,2/11],rtol=0,atol=1e-14)
    def test_collapsed_joint_matches_independent_urn_for_every_assignment(self):
        docs=[[0,1],[1,0]]
        for z in itertools.product(range(2),repeat=4):
            self.assertAlmostEqual(math.exp(m.log_joint(docs,z,2,2,[.3,.7],[.2,.8])),urn_joint(docs,z,2,2,[.3,.7],[.2,.8]),places=13)
    def test_every_local_conditional_matches_collapsed_joint_ratio(self):
        docs=[[0,0,1],[1]]
        for state in itertools.product(range(2),repeat=4):
            for i in range(4):
                mass=[]
                for k in range(2):
                    z=list(state);z[i]=k;mass.append(urn_joint(docs,z,2,2,.5,.5))
                np.testing.assert_allclose(m.conditional(docs,state,i,2,2),np.array(mass)/sum(mass),rtol=0,atol=1e-13)
    def test_word_evidence_normalizes_over_all_word_sequences(self):
        total=sum(math.exp(m.exact([list(words)],2,2)['log_evidence']) for words in itertools.product(range(2),repeat=3));self.assertAlmostEqual(total,1)
    def test_posterior_prediction_matches_new_token_evidence_ratio(self):
        docs=[[0,1],[1]];before=m.exact(docs,2,2)
        for d in range(2):
            for word in range(2):
                extended=copy.deepcopy(docs);extended[d].append(word);after=m.exact(extended,2,2)
                self.assertAlmostEqual(math.exp(after['log_evidence']-before['log_evidence']),before['posterior_predictive'][d,word],places=12)
    def test_single_site_balance_and_sweep_stationarity(self):
        docs=[[0,1],[0]];r=m.exact(docs,2,2);states=r['states'];pi=r['probabilities'];full=np.eye(8)
        for position in range(3):
            transition=np.zeros((8,8))
            for i,z in enumerate(states):
                probabilities=m.conditional(docs,z,position,2,2)
                for topic in range(2):
                    after=list(z);after[position]=topic;transition[i,states.index(tuple(after))]+=probabilities[topic]
            flow=pi[:,None]*transition;np.testing.assert_allclose(flow,flow.T,rtol=0,atol=1e-14);np.testing.assert_allclose(transition.sum(1),1);full=full@transition
        np.testing.assert_allclose(pi@full,pi,rtol=0,atol=1e-14)
    def test_cached_sampler_matches_recomputed_count_oracle(self):
        docs=[[0,0,1],[2,1]];rng=np.random.default_rng(4);z=rng.integers(2,size=5)
        for _ in range(12):
            for i in range(5):z[i]=rng.choice(2,p=m.conditional(docs,z,i,2,3,.5,.25))
        got=m.sample(docs,2,3,eta=.25,sweeps=12,burn=2,thin=2,seed=4);np.testing.assert_array_equal(got['last_assignment'],z)
    def test_retained_counts_and_prediction_average_are_exact(self):
        docs=[[0,0,1],[2,2,3],[0,2]];d,w,a,b=m.prepare(docs,2,4,.5,.25);r=m.sample(docs,2,4,eta=.25,sweeps=30,burn=10,thin=2,seed=5);prediction=np.zeros((3,4))
        self.assertEqual(r['kept'],10)
        for z in r['retained']:
            nd,nw=m.tables(d,w,z,3,2,4);np.testing.assert_array_equal(nd.sum(1),[3,3,2]);np.testing.assert_array_equal(nw.sum(0),[3,1,3,1]);theta,phi=m.estimates(nd,nw,a,b);prediction+=theta@phi
        np.testing.assert_allclose(prediction/10,r['posterior_predictive']);nd,nw=m.tables(d,w,r['last_assignment'],3,2,4);np.testing.assert_array_equal(nd,r['document_counts']);np.testing.assert_array_equal(nw,r['word_counts'])
    def test_symmetric_topic_permutation_and_asymmetric_prior_permutation(self):
        docs=[[0,1],[1]];z=[0,1,1];swapped=[1-k for k in z]
        self.assertAlmostEqual(m.log_joint(docs,z,2,2),m.log_joint(docs,swapped,2,2))
        self.assertAlmostEqual(m.log_joint(docs,z,2,2,[.2,.8]),m.log_joint(docs,swapped,2,2,[.8,.2]))
    def test_label_switching_exposes_wrong_parameter_averaging(self):
        r=m.demo()['label_switching'];np.testing.assert_allclose(r['mean_of_predictions'],[[.82,.18]]);np.testing.assert_allclose(r['product_of_mean_parameters'],[[.5,.5]]);self.assertFalse(np.allclose(r['mean_of_predictions'],r['product_of_mean_parameters']))
    def test_one_topic_and_empty_documents_follow_prior_math(self):
        r=m.exact([[0,0,1],[]],1,2,eta=.5);self.assertEqual(len(r['states']),1);np.testing.assert_allclose(r['posterior_predictive'],[[2.5/4,1.5/4]]*2)
        empty=m.exact([[]],2,2,eta=[.2,.8]);self.assertEqual(empty['log_evidence'],0);np.testing.assert_allclose(empty['posterior_predictive'],[[.2,.8]])
        sampled=m.sample([[]],2,2,eta=[.2,.8],sweeps=3,burn=1,thin=1);np.testing.assert_allclose(sampled['posterior_predictive'],[[.2,.8]])
    def test_joint_trace_is_not_required_to_increase(self):
        r=m.sample([[0,0,1],[2,2,3],[0,2]],2,4,eta=.25,sweeps=30,burn=5,thin=5)
        self.assertTrue((np.diff(r['log_joint_trace'])<0).any());self.assertTrue(np.isfinite(r['log_joint_trace']).all())
    def test_invalid_inputs_priors_assignments_and_indices(self):
        for docs,k,v,a,b in [([],2,2,.5,.5),([[2]],2,2,.5,.5),([[True]],2,2,.5,.5),([[0]],0,2,.5,.5),([[0]],2,2,0,.5),([[0]],2,2,float('nan'),.5),([[0]],2,2,[.5],.5),([[0]],2,2,.5,1e-7)]:
            with self.assertRaises(ValueError):m.prepare(docs,k,v,a,b)
        for z in [[.5],[True],[],[2]]:
            with self.assertRaises(ValueError):m.log_joint([[0]],z,2,2)
        for i in [-1,1,True]:
            with self.assertRaises(ValueError):m.conditional([[0]],[0],i,2,2)
    def test_sampler_and_enumeration_caps_are_explicit(self):
        for kwargs in [{'sweeps':0},{'sweeps':True},{'sweeps':3,'burn':3},{'sweeps':3,'burn':0,'thin':4},{'sweeps':1000,'burn':0,'thin':1}]:
            with self.assertRaises(ValueError):m.sample([[0]],2,2,**kwargs)
        with self.assertRaises(ValueError):m.exact([[0]*13],2,2)
    def test_seed_repeatability_and_input_preservation(self):
        docs=[[0,1],[]];saved=copy.deepcopy(docs);a=m.sample(docs,2,2,sweeps=8,burn=2,thin=2,seed=11);b=m.sample(docs,2,2,sweeps=8,burn=2,thin=2,seed=11);np.testing.assert_array_equal(a['retained'],b['retained']);self.assertEqual(docs,saved)
    def test_demo_small_state_error_is_a_fixture_not_convergence_certificate(self):
        r=m.demo();self.assertEqual(r['exact']['states'],256);self.assertEqual(r['sample']['kept'],70);self.assertLess(r['max_predictive_error'],.02)
        np.testing.assert_allclose(np.sum(r['exact']['posterior_predictive'],axis=1),1)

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
