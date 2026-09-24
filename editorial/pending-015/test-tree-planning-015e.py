"""Original tests for actual small search/learning programs, including full seed sets."""
from pathlib import Path
import importlib.util,json,math,os,unittest
from unittest.mock import patch
import random
import numpy as np
P=Path(__file__).parent

def load(topic):
 s=importlib.util.spec_from_file_location(topic,P/'program-templates-015e'/f'{topic}.py')
 m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
C,A,M=map(load,('mcts','alphazero','muzero'))
RESULTS={}

def finite_differences(module,sample,seed=0):
 w=module.init(seed);before={k:v.copy() for k,v in w.items()}
 loss,grad=module.loss_grad(w,sample);errors=[]
 for key in w:
  for index in np.ndindex(w[key].shape):
   old=w[key][index];eps=1e-6
   w[key][index]=old+eps;plus=module.loss_grad(w,sample)[0]
   w[key][index]=old-eps;minus=module.loss_grad(w,sample)[0]
   w[key][index]=old
   errors.append(abs((plus-minus)/(2*eps)-grad[key][index]))
 for k in w:np.testing.assert_array_equal(w[k],before[k])
 return max(errors),len(errors)

class MCTSTests(unittest.TestCase):
 def test_oracle_independent_modulo_pattern(self):
  for n in range(25):self.assertEqual(C.exact_value(n),-1 if n%3==0 else 1)
 def test_terminal_and_one_move_perspective(self):
  self.assertEqual(C.rollout(0,random.Random(0)),-1)
  self.assertEqual(C.rollout(1,random.Random(0)),1)
  r=C.search(1,20);self.assertEqual(r['edges'],[dict(action=1,visits=20,mean=1.)])
 def test_random_rollout_expected_value(self):
  values=[-1.,1.]
  for n in range(2,9):values.append(-(values[n-1]+values[n-2])/2)
  rng=random.Random(82)
  for n in range(2,9):
   observed=sum(C.rollout(n,rng) for _ in range(10000))/10000
   self.assertLess(abs(observed-values[n]),.035)
 def test_budget_visits_and_model_action_count(self):
  for n in (1,4,12):
   for budget in (1,2,32):
    r=C.search(n,budget,0)
    self.assertEqual(sum(e['visits'] for e in r['edges']),budget)
    self.assertEqual(r['root_visits'],budget)
    self.assertLessEqual(r['expanded_nodes'],budget+1)
    self.assertLessEqual(r['tree_actions']+r['rollout_actions'],budget*n)
    self.assertTrue(all(-1<=e['mean']<=1 for e in r['edges']))
 def test_unseen_actions_get_visited(self):
  for seed in range(8):self.assertEqual({e['action'] for e in C.search(4,2,seed)['edges']},{1,2})
 def test_immediate_win_and_no_oracle_in_search(self):
  with patch.object(C,'exact_value',side_effect=AssertionError('Oracle leaked')):
   for seed in range(8):self.assertEqual(C.search(2,128,seed)['action'],2)
 def test_bad_arguments(self):
  for state,budget,c in [(0,1,1),(1,0,1),(1,1,-1),(1,1,float('nan')),(1.5,1,1),(2,1.5,1)]:
   with self.assertRaises(ValueError):C.search(state,budget,c=c)
 def test_repeatability_and_all_seeds(self):
  self.assertEqual(C.search(12,32,3),C.search(12,32,3))
  runs=C.experiment();RESULTS['mcts']=runs;self.assertEqual(len(runs),24)
  self.assertEqual(sum(len(r['cases']) for r in runs),288)
  for r in runs:
   self.assertEqual(r['wrong_states'],[x['stones'] for x in r['cases'] if x['chosen_value']<x['optimal']])
  self.assertTrue(any(r['wrong_states'] for r in runs if r['budget']==128))

class AlphaZeroTests(unittest.TestCase):
 def test_legal_probability_and_value(self):
  w=A.init(0)
  for n in range(1,13):
   p,v,h=A.predict(w,n);self.assertAlmostEqual(p.sum(),1);self.assertTrue(np.all(p>=0));self.assertTrue(-1<=v<=1)
  self.assertEqual(A.predict(w,1)[0].tolist(),[1.,0.])
 def test_all_parameter_gradients(self):
  sample=[(1,[1.,0.],1.),(3,[.25,.75],-1.),(3,[.6,.4],.5)]
  error,count=finite_differences(A,sample);self.assertEqual(count,259);self.assertLess(error,1e-7)
  RESULTS['alphazeroGradient']=dict(parameters=count,maxError=error)
 def test_invalid_targets_and_parameters(self):
  w=A.init(0)
  for batch in ([],[(1,[0.,1.],1.)],[(2,[.2,.2],0.)],[(2,[1.,0.],2.)]):
   with self.assertRaises(ValueError):A.loss_grad(w,batch)
  for n in (0,13,1.5):
   with self.assertRaises(ValueError):A.predict(w,n)
  with self.assertRaises(ValueError):A.train(0,iterations=0)
  with self.assertRaises(ValueError):A.search(w,3,0,np.random.default_rng(0))
 def test_terminal_sign_and_visits(self):
  w=A.init(3)
  for n in (1,2,12):
   p,r=A.search(w,n,24,np.random.default_rng(3))
   self.assertAlmostEqual(p.sum(),1);self.assertEqual(sum(r['counts']),24);self.assertEqual(r['root_visits'],24)
  self.assertEqual(A.search(w,1,24,np.random.default_rng(0))[0].tolist(),[1.,0.])
 def test_root_noise_does_not_mutate_weights(self):
  w=A.init(0);before={k:v.copy() for k,v in w.items()}
  _,plain=A.search(w,4,24,np.random.default_rng(0),noise=False)
  _,noisy=A.search(w,4,24,np.random.default_rng(0),noise=True)
  self.assertNotEqual(plain['root_prior'],noisy['root_prior'])
  for key in w:np.testing.assert_array_equal(before[key],w[key])
 def test_evaluation_does_not_change_training_state(self):
  w=A.init(0);before={k:v.copy() for k,v in w.items()};a=A.evaluate(w);b=A.evaluate(w)
  self.assertEqual(a,b)
  for key in w:np.testing.assert_array_equal(before[key],w[key])
 def test_tiny_run_counts(self):
  r=A.train(0,iterations=1,games_per_iteration=2,updates=1,budget=2)
  self.assertEqual(r['games'],2);self.assertEqual(r['gradient_steps'],1)
  self.assertEqual(r['training_simulations'],r['real_moves']*2)
  self.assertEqual(r['training_searches'],r['real_moves'])
 def test_all_training_seeds(self):
  rows=[]
  for seed in range(8):
   r=A.train(seed);rows.append(r)
   self.assertEqual(r['games'],240);self.assertEqual(r['gradient_steps'],480)
   self.assertEqual(r['training_simulations'],r['real_moves']*24)
   self.assertTrue(all(np.isfinite(np.asarray(v)).all() for v in r['weights'].values()))
  RESULTS['alphazero']=rows

class MuZeroTests(unittest.TestCase):
 def test_real_task_exhaustive_returns(self):
  returns=[]
  for a in (0,1):
   for b in (0,1):
    r,s,done=M.environment(0,a);self.assertFalse(done)
    rr,t,done=M.environment(s,b);self.assertTrue(done);self.assertEqual(t,3)
    returns.append(r+.9*rr)
  np.testing.assert_allclose(returns,[.9,-.9,-.8,.82]);self.assertEqual(M.environment(3,1),(0.,3,True))
 def test_joint_unroll_all_parameter_gradients(self):
  sample=(0,[0,0,1],[0.,1.,0.],[.9,1.,0.,0.],[[1.,0.],[1.,0.],None,None])
  error,count=finite_differences(M,sample);self.assertEqual(count,220);self.assertLess(error,1e-7)
  RESULTS['muzeroGradient']=dict(parameters=count,maxError=error)
 def test_search_never_calls_real_dynamics(self):
  w=M.init(0)
  with patch.object(M,'environment',side_effect=AssertionError('True environment in search')):
   policy,r=M.search(w,0,24,np.random.default_rng(0))
  self.assertEqual(r['root_visits'],24);self.assertEqual(sum(r['counts']),24)
  self.assertLessEqual(r['model_expansions'],24);self.assertAlmostEqual(policy.sum(),1)
 def test_reward_and_discount_backup(self):
  w={k:np.zeros_like(v) for k,v in M.init(0).items()};w['br'][0]=2.;w['bv'][0]=4.
  _,r=M.search(w,0,1,np.random.default_rng(0),depth_limit=1)
  visited=[q for q in r['root_q'] if q is not None]
  self.assertEqual(len(visited),1);self.assertAlmostEqual(visited[0],5.6)
 def test_absorbing_targets_and_reward_indices(self):
  samples=M.samples_from_episode([0,1,3],[0,0],[0.,1.],[np.array([1.,0.])]*2,np.random.default_rng(0))
  self.assertEqual(len(samples),3)
  self.assertEqual(samples[0][2],[0.,1.,0.]);self.assertEqual(samples[0][3],[.9,1.,0.,0.])
  self.assertEqual(samples[1][2],[1.,0.,0.]);self.assertEqual(samples[1][3],[1.,0.,0.,0.])
  self.assertEqual(samples[2][2],[0.,0.,0.]);self.assertEqual(samples[2][4],[None]*4)
 def test_absorbing_policy_has_no_supervision(self):
  w=M.init(0);sample=(3,[0],[0.],[0.,0.],[None,None])
  _,g=M.loss_grad(w,sample,decay=0)
  self.assertTrue(np.all(g['Wp']==0));self.assertTrue(np.all(g['bp']==0))
 def test_invalid_inputs(self):
  w=M.init(0)
  for a in (-1,2,.5):
   with self.assertRaises(ValueError):M.environment(0,a)
  with self.assertRaises(ValueError):M.representation(w,-1)
  with self.assertRaises(ValueError):M.search(w,0,0,np.random.default_rng(0))
  with self.assertRaises(ValueError):M.search(w,0,1,np.random.default_rng(0),depth_limit=1.5)
  with self.assertRaises(ValueError):M.loss_grad(w,(0,[],[],[],[]))
  with self.assertRaises(ValueError):M.train(0,episodes=0)
 def test_search_evaluation_repeatability(self):
  w=M.init(0);before={k:v.copy() for k,v in w.items()};self.assertEqual(M.evaluate(w),M.evaluate(w))
  for key in w:np.testing.assert_array_equal(w[key],before[key])
 def test_tiny_run_budget_and_coverage(self):
  r=M.train(0,episodes=1,warmup=1,updates_per_episode=1,budget=2)
  self.assertEqual(r['real_moves'],4);self.assertEqual(r['training_simulations'],4);self.assertEqual(r['gradient_steps'],2)
  self.assertEqual(sum(map(sum,r['real_pair_counts'])),4)
 def test_all_training_seeds(self):
  rows=[]
  for seed in range(8):
   r=M.train(seed);rows.append(r)
   self.assertEqual(r['real_moves'],264);self.assertEqual(r['training_simulations'],3200)
   self.assertEqual(r['gradient_steps'],1056)
   self.assertEqual(sum(map(sum,r['real_pair_counts'])),264)
   self.assertTrue(all(np.isfinite(np.asarray(v)).all() for v in r['weights'].values()))
   self.assertLessEqual(r['after']['real_return'],.9+1e-12)
  RESULTS['muzero']=rows

if __name__=='__main__':
 suite=unittest.defaultTestLoader.loadTestsFromModule(__import__(__name__))
 result=unittest.TextTestRunner(verbosity=2).run(suite)
 output=Path(os.environ['AIWIKI_015E_SEED_REPORT'])
 with output.open('x') as f:json.dump(RESULTS,f,indent=2);f.write('\n')
 raise SystemExit(not result.wasSuccessful())
