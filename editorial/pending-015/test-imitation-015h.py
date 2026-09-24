"""Independent probability, optimization, recovery and non-identifiability checks."""
from pathlib import Path
import importlib.util,itertools,json,math,os,random,unittest
from unittest.mock import patch
P=Path(__file__).resolve().parent

def load(topic):
 spec=importlib.util.spec_from_file_location(topic,P/'program-templates-015h'/f'{topic}.py')
 m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
I,R=map(load,('imitation-learning','inverse-rl'))
RESULTS={}

class Imitation(unittest.TestCase):
 def test_expert_and_unrepaired_closed_forms(self):
  for horizon in (1,3,16):
   for p in (.0,.1,.5,1.):
    self.assertAlmostEqual(I.evaluate([[0,1]]*horizon,p)['cost'],horizon*p)
    expected=sum((1-(1-2*p)**t)/2 for t in range(1,horizon+1))
    self.assertAlmostEqual(I.evaluate([[0,0]]*horizon,p)['cost'],expected)
 def test_exact_enumeration_of_actuator_sequences(self):
  policy=[[0,0],[1,0],[0,1]];p=.2;cost=0
  for flips in itertools.product((0,1),repeat=3):
   lane=0;total=0
   for t,flip in enumerate(flips):lane=lane^policy[t][lane]^flip;total+=lane
   probability=math.prod(p if f else 1-p for f in flips);cost+=probability*total
  self.assertAlmostEqual(I.evaluate(policy,p)['cost'],cost)
 def test_performance_difference_identity(self):
  rng=random.Random(38)
  for _ in range(30):
   policy=[[rng.randrange(2),rng.randrange(2)] for t in range(7)]
   for p in (.1,.3,.7):
    out=I.evaluate(policy,p)
    self.assertAlmostEqual(out['cost'],7*p+(1-2*p)*7*out['learner_distribution_error'])
 def test_erm_ties_and_unseen_states(self):
  policy,counts=I.fit([((0,1),1),((0,1),0),((1,1),1)],2)
  self.assertEqual(policy,[[0,0],[0,1]])
  self.assertEqual(counts[0][1],[1,1])
 def test_execution_is_not_expert_label(self):
  policy=[[1,0]]*3
  data,trace=I.collect(policy,1,0.,0.,random.Random(1),random.Random(2))
  self.assertEqual([x['intended'] for x in trace],[1,0,0])
  self.assertEqual([label for _,label in data],[0,1,1])
  self.assertTrue(all(x['next_lane']==1 for x in trace))
 def test_training_metrics_do_not_select_policy(self):
  reference=I.train(2)
  with patch.object(I,'evaluate',return_value={'cost':999}):other=I.train(2)
  self.assertEqual(other['final_policy'],reference['final_policy'])
 def test_no_noise_and_zero_additional_rounds(self):
  out=I.train(7,noise=0.,rounds=0)
  self.assertEqual(out['bc']['cost'],0)
  self.assertEqual(out['initial_policy'],out['final_policy'])
  self.assertEqual(out['final_labels'],32)
 def test_query_and_transition_accounting(self):
  out=I.train(0);self.assertEqual(out['initial_labels'],32);self.assertEqual(out['final_labels'],416)
  self.assertEqual([r['labels'] for r in out['curve']],[96,160,224,288,352,416])
  self.assertEqual(sum(len(t['dagger']) for t in out['traces'])+len(out['initial_trace']),416)
  for t in out['traces']:
   self.assertEqual([s['actuator_flip'] for s in t['dagger']],[s['actuator_flip'] for s in t['expert_augmented']])
 def test_invalid_inputs(self):
  for args in [(0,.1),(2,-.1),(2,1.1)]:
   with self.assertRaises(ValueError):I.validate(*args)
  with self.assertRaises(ValueError):I.fit([((0,2),0)],2)
  with self.assertRaises(ValueError):I.train(rounds=-1)
 def test_all_seeds_preserve_nonoptimal_results(self):
  rows=[I.experiment(i) for i in range(8)];RESULTS['imitation-learning']=rows
  for r in rows:
   self.assertEqual(r['known_training_error'],0)
   self.assertGreaterEqual(r['dagger']['cost'],r['expert']['cost']-1e-12)
  self.assertEqual([r['seed'] for r in rows if r['dagger']['cost']>1.60001],[0,3])
  self.assertGreater(rows[0]['bc']['learner_distribution_error'],.34)

class Inverse(unittest.TestCase):
 def setUp(self):self.features=[f for _,f in R.paths()];self.obs=[0,1,2,3,3]
 def test_path_enumeration_and_uniform_distribution(self):
  self.assertEqual(self.features,[(0.,0.,2.),(0.,1.,2.),(1.,1.,2.),(2.,0.,2.)])
  p,z=R.distribution([0,0,0],self.features)
  self.assertEqual(p,[.25]*4);self.assertAlmostEqual(z,math.log(4))
 def test_all_gradient_coordinates_by_finite_difference(self):
  theta=[.4,-.8,.3];delta=1e-5
  _,gradient,_,_=R.objective_gradient(theta,self.obs,self.features)
  for k in range(3):
   left=list(theta);right=list(theta);left[k]-=delta;right[k]+=delta
   numeric=(R.objective_gradient(right,self.obs,self.features)[0]-R.objective_gradient(left,self.obs,self.features)[0])/(2*delta)
   self.assertAlmostEqual(numeric,gradient[k],places=9)
 def test_covariance_hessian_and_concavity(self):
  theta=[.4,-.8,0.];p,_=R.distribution(theta,self.features);delta=1e-5
  mean=[sum(q*f[k] for q,f in zip(p,self.features)) for k in range(3)]
  for j in range(3):
   left=list(theta);right=list(theta);left[j]-=delta;right[j]+=delta
   gl=R.objective_gradient(left,self.obs,self.features,l2=0)[1];gr=R.objective_gradient(right,self.obs,self.features,l2=0)[1]
   for k in range(3):
    cov=sum(q*(f[j]-mean[j])*(f[k]-mean[k]) for q,f in zip(p,self.features))
    self.assertAlmostEqual((gr[k]-gl[k])/(2*delta),cov,places=9)
  self.assertEqual(mean[2],2.)
 def test_backward_partition_and_path_probabilities(self):
  for theta in [[0,0,0],[.7,-.5,0],[2,-3,4]]:
   probs,normalizer=R.distribution(theta,self.features);values,policy=R.soft_plan(theta)
   self.assertAlmostEqual(values[0],normalizer)
   for index,(actions,_) in enumerate(R.paths()):
    state=0;probability=1.
    for action in actions:probability*=policy[state][action];state=R.GRAPH[state][action][0]
    self.assertAlmostEqual(probability,probs[index])
 def test_constant_feature_and_temperature_identifiability(self):
  p,_=R.distribution([.7,-.5,0],self.features)
  shifted,_=R.distribution([.7,-.5,17],self.features)
  scaled,_=R.distribution([1.4,-1,0],self.features)
  for x,y in zip(p,shifted):self.assertAlmostEqual(x,y)
  self.assertEqual(max(range(4),key=p.__getitem__),max(range(4),key=scaled.__getitem__))
  self.assertGreater(scaled[3],p[3])
 def test_reward_shaping_telescopes(self):
  phi={0:.4,1:-.8,2:1.2,3:0.};gamma=.9
  for actions,_ in R.paths():
   state=0;original=shaped=0.
   for t,action in enumerate(actions):
    nxt,feature=R.GRAPH[state][action];reward=R.dot([.7,-.5,0],feature)
    original+=gamma**t*reward;shaped+=gamma**t*(reward+gamma*phi[nxt]-phi[state]);state=nxt
   self.assertAlmostEqual(shaped-original,-phi[0])
 def test_stochastic_world_is_not_controllable(self):
  # One action, two equiprobable terminal outcomes, rewards 0 and 2.
  reweighted=math.exp(2)/(1+math.exp(2))
  self.assertGreater(reweighted,.88)
  self.assertNotAlmostEqual(reweighted,.5)
  self.assertGreater(math.log((1+math.exp(2))/2),1.)
 def test_ng_policy_inequality_and_zero_reward_degeneracy(self):
  gamma=.5
  for reward,optimal in [([0,1],True),([0,-1],False),([0,0],True),([4,4],True)]:
   v1=reward[1]/(1-gamma);v0=reward[0]+gamma*v1
   margin=v1-v0
   self.assertEqual(margin>=0,optimal)
   q_expert=reward[0]+gamma*v1;q_stay=reward[0]+gamma*v0
   self.assertAlmostEqual(q_expert-q_stay,gamma*margin)
 def test_regularized_optimum_not_exact_feature_matching(self):
  fit=R.fit(self.obs,self.features,steps=2000)
  for k in range(2):
   self.assertLess(abs(fit['gradient'][k]),1e-8)
   self.assertAlmostEqual(fit['empirical'][k]-fit['expected'][k],.01*fit['weights'][k],places=7)
  self.assertLess(fit['loss'],math.log(4))
 def test_no_true_reward_access_in_fit(self):
  reference=R.fit(self.obs,self.features)
  with patch.object(R,'TRUE_WEIGHTS',(100,100,100)):
   changed=R.fit(self.obs,self.features)
  self.assertEqual(reference,changed)
 def test_boundaries_and_numerical_stability(self):
  self.assertAlmostEqual(R.logsumexp([1000,1000]),1000+math.log(2))
  with self.assertRaises(ValueError):R.paths({0:[(0,(0,0,1))]})
  with self.assertRaises(ValueError):R.objective_gradient([0,0,0],[],self.features)
  with self.assertRaises(ValueError):R.objective_gradient([0,0,0],[4],self.features)
  with self.assertRaises(ValueError):R.fit(self.obs,self.features,steps=0)
 def test_all_seeds_and_failed_transfer(self):
  rows=[R.experiment(i) for i in range(8)];RESULTS['inverse-rl']=rows
  for row in rows:
   self.assertEqual(sum(row['demo_counts']),128)
   self.assertLess(max(abs(x) for x in row['fit']['gradient']),1e-6)
   self.assertGreaterEqual(row['exact_kl'],-1e-12)
   self.assertLess(row['heldout_nll'],row['uniform_nll'])
  self.assertEqual([r['seed'] for r in rows if r['transfer_regret']>.1],[1,5,7])

if __name__=='__main__':
 suite=unittest.defaultTestLoader.loadTestsFromModule(__import__(__name__))
 result=unittest.TextTestRunner(verbosity=2).run(suite)
 output=Path(os.environ['AIWIKI_015H_SEED_REPORT'])
 with output.open('x') as f:json.dump(RESULTS,f,indent=2);f.write('\n')
 raise SystemExit(not result.wasSuccessful())
