"""Independent finite-world, gradient and exact-path expectation checks."""
from pathlib import Path
import copy,importlib.util,json,os,unittest
from unittest.mock import patch
import numpy as np
P=Path(__file__).parent

def load(t):
 s=importlib.util.spec_from_file_location(t,P/'program-templates-015g'/f'{t}.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
F,O=map(load,('offline-rl','off-policy-evaluation'));RESULTS={}


def all_paths(mu):
 rows=[(float(mu[0,0]),[(0,0,.4,2,True,float(mu[0,0]))])]
 for a,mean in [(0,1.),(1,-2.)]:
  for noise in (-1.,1.):
   rows.append((float(mu[0,1]*mu[1,a]/2),[(0,1,-.05,1,False,float(mu[0,1])),(1,a,mean+noise,2,True,float(mu[1,a]))]))
 return rows


def true_q(pi):
 q=np.zeros((3,2));q[1]=[1.,-2.];q[0]=[.4,-.05+.9*(pi[1]@q[1])];return q


class OfflineTests(unittest.TestCase):
 def test_true_policy_values_independently(self):
  self.assertEqual([F.real_value([a,b]) for a in (0,1) for b in (0,1)],[.4,.4,.9,-1.8])
 def test_collection_counts_and_true_terminal(self):
  d=F.collect(0);c=F.statistics(d)
  self.assertEqual(c.sum(),len(d));self.assertEqual(c[0].sum(),64)
  self.assertEqual(c[1].sum(),c[0,1]);self.assertEqual(int(d[:,4].sum()),64)
 def test_fixed_target_finite_differences(self):
  d=F.collect(13,20,.4);q=np.array([[.2,-.3],[.8,.1],[0.,0.]]);y=F.targets(d,q)
  for alpha in (0,.1,1.):
   _,g=F.loss_gradient(q,d,y,alpha)
   for idx in np.ndindex(q.shape):
    up=q.copy();down=q.copy();up[idx]+=1e-6;down[idx]-=1e-6
    numeric=(F.loss_gradient(up,d,y,alpha)[0]-F.loss_gradient(down,d,y,alpha)[0])/2e-6
    self.assertAlmostEqual(numeric,g[idx],places=8)
 def test_unseen_gradient_and_shift_invariance(self):
  d=np.array([[1,0,1,2,1],[1,0,1,2,1]],dtype=float);q=np.zeros((3,2));y=np.ones(2)
  _,g=F.loss_gradient(q,d,y,1.)
  np.testing.assert_allclose(g[1],[-1.5,.5])
  def penalty(x):return F.loss_gradient(x,d,y,1)[0]-F.loss_gradient(x,d,y,0)[0]
  shifted=q.copy();shifted[1]+=7
  self.assertAlmostEqual(penalty(q),penalty(shifted));self.assertAlmostEqual(penalty(q),np.log(2))
 def test_terminal_q_values_do_not_bootstrap(self):
  d=F.collect(12);q=np.full((3,2),100.)
  target=F.targets(d,q);terminal=d[:,4].astype(bool)
  np.testing.assert_array_equal(target[terminal],d[terminal,2])
  np.testing.assert_allclose(target[~terminal],90.)
 def test_supported_backup_and_missing_action(self):
  d=F.collect(0,rare=0);q,pi=F.supported_fqi(d)
  self.assertEqual(pi,[1,0]);self.assertAlmostEqual(q[0,1],.9)
  incomplete=np.array([[0,1,0,1,0]],dtype=float)
  with self.assertRaises(ValueError):F.supported_fqi(incomplete)
 def test_two_indistinguishable_worlds(self):
  a=F.collect(7,rare=0);step=F.step
  with patch.object(F,'step',side_effect=lambda s,a:step(s,a,2.)):b=F.collect(7,rare=0)
  np.testing.assert_array_equal(a,b)
  self.assertEqual(max(F.real_value([a,b]) for a in (0,1) for b in (0,1)),.9)
  self.assertEqual(max(F.real_value([a,b],2.) for a in (0,1) for b in (0,1)),1.8)
 def test_fit_never_queries_environment_or_changes_data(self):
  d=F.collect(0);before=d.copy()
  with patch.object(F,'step',side_effect=AssertionError('New interaction')):F.fit(d,.1,outer=2,inner=3)
  np.testing.assert_array_equal(d,before)
 def test_invalid_data_and_optimizer(self):
  for n in (0,-1,True,1.5):
   with self.assertRaises(ValueError):F.collect(0,n)
  for d in ([],[[0,1,0,2,0]],[[1,0,0,1,0]],[[0,0,np.nan,2,1]]):
   with self.assertRaises(ValueError):F.validate(d)
  with self.assertRaises(ValueError):F.fit(F.collect(0),-1)
  with self.assertRaises(ValueError):F.fit(F.collect(0),learning_rate=0)
 def test_all_seeds_and_coverage_settings(self):
  rows=[]
  for rare in (0.,.05,.5):
   for seed in range(8):
    r=F.experiment(seed,rare);rows.append(r)
    self.assertEqual(r['optimal_real_return'],.9);self.assertEqual(sum(map(sum,r['counts'])),r['real_transitions'])
    for m in r['methods']:
     self.assertLessEqual(m['real_return'],.9);self.assertGreaterEqual(m['real_return'],-1.8)
     if 'gradient_steps' in m:self.assertEqual(m['gradient_steps'],1920);self.assertEqual(m['transition_targets'],24*r['real_transitions'])
  RESULTS['offline-rl']=rows


class EvaluationTests(unittest.TestCase):
 def setUp(self):
  self.mu=np.array([[.7,.3],[.95,.05]]);self.pi=O.TARGET;self.paths=all_paths(self.mu)
 def expected(self,key,q,prop=None):return sum(p*O.per_episode(ep,self.pi,q,prop)[key] for p,ep in self.paths)
 def test_complete_path_mass_and_target_value(self):
  self.assertAlmostEqual(sum(p for p,_ in self.paths),1)
  target_paths=all_paths(self.pi)
  value=sum(p*sum(.9**t*row[2] for t,row in enumerate(ep)) for p,ep in target_paths)
  self.assertAlmostEqual(value,-.752);self.assertAlmostEqual(value,O.exact_value())
 def test_is_pdis_dr_exact_expectations_with_bad_q(self):
  for q in (np.zeros((3,2)),np.array([[3.,-4.],[5.,6.],[0.,0.]])):
   for key in ('is_value','pdis','dr'):self.assertAlmostEqual(self.expected(key,q),-.752)
 def test_correct_q_wrong_propensities_and_both_wrong(self):
  wrong=np.array([[.5,.5],[.5,.5]])
  self.assertAlmostEqual(self.expected('dr',true_q(self.pi),wrong),-.752)
  self.assertGreater(abs(self.expected('dr',np.zeros((3,2)),wrong)+.752),.1)
 def test_zero_q_dr_equals_stepwise_is(self):
  for _,ep in self.paths:
   r=O.per_episode(ep,self.pi,np.zeros((3,2)));self.assertAlmostEqual(r['dr'],r['pdis'])
 def test_prefix_and_trajectory_weights_differ(self):
  ep=self.paths[-1][1];r=O.per_episode(ep,self.pi,np.zeros((3,2)))
  first=.8/.3;second=.7/.05
  self.assertAlmostEqual(r['weight'],first*second)
  self.assertAlmostEqual(r['pdis'],first*(-.05)+first*second*.9*(-1.))
  self.assertNotEqual(r['pdis'],r['is_value'])
 def test_known_q_still_has_reward_variance(self):
  q=true_q(self.pi);mean=self.expected('dr',q)
  variance=sum(p*(O.per_episode(ep,self.pi,q)['dr']-mean)**2 for p,ep in self.paths)
  self.assertGreater(variance,0)
  other=sum(p*(O.per_episode(ep,self.pi,q)['pdis']-mean)**2 for p,ep in self.paths)
  self.assertLess(variance,other)
  RESULTS['exact-variance']=dict(dr=variance,pdis=other)
 def test_weighted_one_trajectory_and_clipping_are_biased(self):
  weighted=sum(p*O.estimate([ep],self.pi,np.zeros((3,2)),self.mu)['wis'] for p,ep in self.paths)
  self.assertAlmostEqual(weighted,O.exact_value(self.mu));self.assertGreater(abs(weighted+.752),1.)
  self.assertGreater(abs(self.expected('clipped_is',np.zeros((3,2)))+.752),.5)
 def test_ess_zero_weights_and_structural_support(self):
  data=[self.paths[0][1]]*3;q=np.zeros((3,2));pi=np.array([[0.,1.],[0.,1.]])
  r=O.estimate(data,pi,q,self.mu);self.assertIsNone(r['wis']);self.assertEqual(r['effective_sample_size'],0)
  with self.assertRaises(ValueError):O.overlap(pi,np.array([[.7,.3],[1.,0.]]))
  r=O.estimate(data,self.pi,q,self.mu);self.assertAlmostEqual(r['effective_sample_size'],3)
 def test_separate_fit_and_input_preservation(self):
  training=O.generate(10000,16);evaluation=O.generate(0,10);before=copy.deepcopy([training,evaluation])
  q=O.fit_q(training);old=q.copy();O.estimate(evaluation,self.pi,q,self.mu)
  self.assertEqual([training,evaluation],before);np.testing.assert_array_equal(old,q)
  modified=copy.deepcopy(evaluation);modified[0][0]=tuple(list(modified[0][0][:2])+[100.]+list(modified[0][0][3:]))
  np.testing.assert_array_equal(O.fit_q(training),q)
 def test_invalid_policy_episode_and_probability(self):
  for p in ([[.2,.9],[.3,.7]],[[np.nan,0],[.3,.7]],[1,0]):
   with self.assertRaises(ValueError):O.policy(p)
  for e in ([],[(0,1,0,1,False,.3)],[(0,0,.4,2,True,0.)],[(0,0,0,1,False,.7),(1,0,1,2,True,.95)]):
   with self.assertRaises(ValueError):O.validate_episode(e)
  with self.assertRaises(ValueError):O.estimate([],self.pi,np.zeros((3,2)),self.mu)
 def test_all_evaluation_seeds(self):
  rows=[]
  for seed in range(8):
   r=O.experiment(seed);rows.append(r);e=r['estimates'];self.assertEqual(e['trajectories'],64)
   self.assertEqual(len(e['rows']),64);self.assertEqual(r['fitting_trajectories'],256)
   self.assertAlmostEqual(r['true_target_value'],-.752);self.assertTrue(0<=e['effective_sample_size']<=64+1e-10)
   self.assertEqual(sum(map(sum,r['evaluation_counts'])),r['evaluation_transitions'])
  RESULTS['off-policy-evaluation']=rows
if __name__=='__main__':
 result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(__import__(__name__)))
 with Path(os.environ['AIWIKI_015G_SEED_REPORT']).open('x') as f:json.dump(RESULTS,f,indent=2);f.write('\n')
 raise SystemExit(not result.wasSuccessful())
