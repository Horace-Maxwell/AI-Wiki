"""Independent option-duration, constrained-mixture and statistical-unit checks."""
from pathlib import Path
import importlib.util,itertools,json,math,os,random,statistics,unittest
from unittest.mock import patch
import numpy as np
P=Path(__file__).resolve().parent

def load(topic):
 s=importlib.util.spec_from_file_location(topic,P/'program-templates-015i'/f'{topic}.py')
 m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
H,S,E=map(load,('hierarchical-rl','safe-rl','rl-evaluation'))
RESULTS={}

class Hierarchy(unittest.TestCase):
 def test_one_step_options_match_primitive_bellman(self):
  model=H.exact_model('right')
  np.testing.assert_allclose(model['duration'],1)
  np.testing.assert_allclose(model['kernel'].sum(axis=1),.9)
  self.assertAlmostEqual(model['reward'][5],.8-.2*.02)
  self.assertAlmostEqual(model['kernel'][0,1],.9*.8)
 def test_negative_binomial_option_duration_and_discount(self):
  model=H.exact_model('to_mid');q=.8*.9/(1-.2*.9)
  for state in range(3):
   self.assertAlmostEqual(model['duration'][state],(3-state)/.8)
   self.assertAlmostEqual(model['kernel'][state,3],q**(3-state))
   self.assertAlmostEqual(model['exit'][state,3],1.)
  self.assertGreater(model['kernel'][0,3],.9**model['duration'][0])
 def test_primitive_value_independent_closed_form(self):
  model={name:H.exact_model(name) for name in ('left','right')};v,policy,_=H.plan(model)
  q=.72/.82
  for s in range(6):self.assertAlmostEqual(v[s],-.2+(4/3)*q**(6-s),places=10)
  self.assertEqual(policy,['right']*6)
 def test_two_decisions_are_not_two_environment_steps(self):
  rows=H.experiment()['exact'];self.assertAlmostEqual(rows['primitive']['value'],rows['segments']['value'])
  self.assertAlmostEqual(rows['primitive']['expected_steps'],7.5)
  self.assertAlmostEqual(rows['segments']['expected_steps'],7.5)
  self.assertAlmostEqual(rows['segments']['expected_decisions'],2.)
  self.assertAlmostEqual(rows['restricted']['expected_decisions'],1.)
  self.assertAlmostEqual(rows['restricted']['expected_steps'],15.)
  self.assertLess(rows['restricted']['value'],rows['segments']['value'])
 def test_option_reward_neumann_expansion(self):
  # Three progress states, with independent probability .2 of waiting each step.
  c=np.array([[.2,.8,0],[0,.2,.8],[0,0,.2]])
  power=np.eye(3);reward=np.zeros(3)
  for k in range(200):reward+=(.9**k)*power@np.full(3,-.02);power=power@c
  np.testing.assert_allclose(H.exact_model('to_mid')['reward'][:3],reward,atol=1e-12)
 def test_wrong_single_step_discount_changes_backup(self):
  model=H.exact_model('to_mid');values=H.plan({o:H.exact_model(o) for o in ('left','right')})[0]
  good=model['reward'][0]+model['kernel'][0]@values
  bad=model['reward'][0]+.9*(model['exit'][0]@values)
  self.assertAlmostEqual(good,values[0]);self.assertGreater(bad,good+.1)
 def test_no_termination_rejected_not_silently_truncated(self):
  with patch.dict(H.OPTIONS,{'forever':(tuple(range(6)),False,(0.,)*6)}):
   with self.assertRaises(ValueError):H.exact_model('forever')
 def test_initiation_terminal_and_discount_boundaries(self):
  with self.assertRaises(ValueError):H.rollout('to_mid',3,random.Random(0))
  with self.assertRaises(ValueError):H.transition(6,1)
  with self.assertRaises(ValueError):H.exact_model('right',1.)
  model=H.exact_model('to_goal',0.)
  self.assertEqual(float(model['kernel'].sum()),0.)
  self.assertAlmostEqual(model['reward'][5],.796)
 def test_sample_counts_and_discount_mass(self):
  model=H.sample_model('to_mid',32,random.Random(2))
  self.assertEqual(model['option_runs'],96)
  self.assertGreaterEqual(model['real_steps'],32*(3+2+1))
  for s in range(3):
   self.assertGreater(model['kernel'][s,3],0)
   self.assertLessEqual(model['kernel'][s,3],.9)
 def test_improper_policy_value_exists_but_no_finite_arrival(self):
  result=H.evaluate(['left']*6,{'left':H.exact_model('left')})
  self.assertAlmostEqual(result['value'],-.2)
  self.assertIsNone(result['expected_steps']);self.assertIsNone(result['expected_decisions'])
 def test_all_sample_budgets_and_seeds(self):
  rows=[H.experiment(i,n) for n in (8,32,128) for i in range(8)];RESULTS['hierarchical-rl']=rows
  for r in rows:
   self.assertEqual(r['option_runs'],18*r['samples_per_option_start'])
   self.assertGreaterEqual(r['real_steps'],r['option_runs'])
   self.assertLessEqual(r['learned']['value'],r['exact']['primitive']['value']+1e-9)
  errors=[r['learned']['predicted']-r['learned']['value'] for r in rows]
  self.assertGreater(max(errors),0);self.assertLess(min(errors),0)

class Safe(unittest.TestCase):
 def test_exact_frontier_has_independent_piecewise_solution(self):
  table=S.exact_table()
  for b in (0,.25,.5,1,2,5,6):
   result=S.solve(table,b);opt=2+3*b if b<=1 else min(6,5+(b-1)/4)
   self.assertAlmostEqual(result['reward'],opt);self.assertLessEqual(result['cost'],b+1e-12)
 def test_randomization_improves_over_feasible_deterministic(self):
  table=S.exact_table();b=.5;result=S.solve(table,b)
  best=max(r['reward'] for r in table if r['cost']<=b)
  self.assertEqual(best,2);self.assertAlmostEqual(result['reward'],3.5)
  self.assertEqual(sum(x>0 for x in result['weights']),2)
 def test_every_vertex_obeys_reward_cost_supporting_bound(self):
  for row in S.exact_table():self.assertLessEqual(row['reward'],2+3*row['cost'])
 def test_incident_probability_from_complete_outcome_enumeration(self):
  for index,policy in enumerate(S.POLICIES):
   p0=S.HAZARD[0][policy[0]];state=1+policy[0];p1=S.HAZARD[state][policy[state]]
   mean=prob=0
   for a,b in itertools.product((0,1),repeat=2):
    mass=(p0 if a else 1-p0)*(p1 if b else 1-p1);mean+=mass*10*(a+b);prob+=mass*(a+b>0)
   weights=[float(i==index) for i in range(8)]
   self.assertAlmostEqual(S.incident_probability(weights),prob)
   self.assertAlmostEqual(S.exact_table()[index]['cost'],mean)
 def test_expected_budget_is_not_incident_free(self):
  optimal=S.solve(S.exact_table(),.5)
  self.assertAlmostEqual(optimal['cost'],.5)
  self.assertAlmostEqual(S.incident_probability(optimal['weights']),.05)
 def test_infeasible_budget_and_invalid_mixtures(self):
  self.assertIsNone(S.solve(S.exact_table(),-.1))
  with self.assertRaises(ValueError):S.mixture([0]*8,S.exact_table())
  with self.assertRaises(ValueError):S.policy_table([[0,float('nan')]]*3)
  with self.assertRaises(ValueError):S.sample_costs(0,0)
 def test_multiplier_update_and_all_iterates_preserved(self):
  result=S.dual_learning(S.exact_table(),.5)
  self.assertEqual(len(result['trace']),200)
  for row in result['trace']:self.assertAlmostEqual(row['after'],max(0,row['before']+.1*(row['cost']-.5)))
  self.assertEqual(result['violating_iterates'],126)
  self.assertAlmostEqual(result['average']['cost'],.65)
  self.assertAlmostEqual(result['average']['reward'],3.895)
 def test_estimation_uses_no_ground_truth_cost_table(self):
  costs,_=S.sample_costs(2);table=S.policy_table(costs);answer=S.solve(table,.5)
  with patch.object(S,'exact_table',side_effect=AssertionError('oracle unavailable')):other=S.solve(table,.5)
  self.assertEqual(answer,other)
 def test_all_seeds_keep_actual_constraint_failures(self):
  rows=[S.experiment(i) for i in range(8)];RESULTS['safe-rl']=rows
  self.assertEqual([r['seed'] for r in rows if r['evaluation']['violation']>1e-9],[2,3,4,5,6])
  for row in rows:
   self.assertLessEqual(row['estimated']['cost'],.5+1e-12)
   self.assertEqual(row['generative_queries'],192)
  self.assertEqual(rows[2]['observed_incidents'][0][1],0)

class Evaluation(unittest.TestCase):
 def test_normalization_preserves_outliers_and_rejects_invalid_references(self):
  self.assertEqual(E.normalize([[0,30]],[-10,10],[0,20]),[[1,2]])
  with self.assertRaises(ValueError):E.normalize([[1]],[0],[0])
  with self.assertRaises(ValueError):E.normalize([[1]],[1],[0])
 def test_iqm_trim_rounding_and_task_median(self):
  self.assertEqual(E.iqm([[0,1,2,100]]),1.5)
  self.assertEqual(E.iqm([[0,1,2,3,100]]),2)
  rows=[[0,0,9],[0,9,9]]
  self.assertEqual(E.metrics(rows)['median_task_means'],4.5)
  self.assertEqual(E.metrics([[0,0,100]])['gap'],2/3)
 def test_rank_reversal_without_sampling(self):
  a=[[1]*6]*4;b=[[.7]*5+[5]]*4
  self.assertGreater(E.mean(b),E.mean(a));self.assertGreater(E.iqm(a),E.iqm(b))
 def test_probability_of_improvement_accounts_for_ties(self):
  self.assertEqual(E.improvement([[1],[1]],[[1],[1]]),.5)
  self.assertAlmostEqual(E.improvement([[0],[1]],[[1],[2]]),.125)
  self.assertEqual(E.improvement([[2,0]],[[0,2]]),.5)
 def test_profiles_are_strict_and_outlier_influence_is_bounded(self):
  self.assertEqual(E.profile([[0,1,2]],[0,1,2]),[2/3,1/3,0])
  a=[[.2,.5,1,2]];b=[[.2,.5,1,10000]]
  for x,y in zip(E.profile(a,[0,1,2,10]),E.profile(b,[0,1,2,10])):self.assertLessEqual(abs(x-y),.25)
 def test_bootstrap_retains_each_task_and_can_resample_independently(self):
  rows=[[0,10],[1,11],[2,12],[3,13]];res=E.resample(rows,random.Random(7))
  self.assertEqual(len(res),4)
  self.assertTrue(all(row[0] in range(4) and row[1] in range(10,14) for row in res))
  self.assertTrue(any(row[0]!=row[1]-10 for row in res))
 def test_quantile_linear_interpolation(self):
  self.assertEqual(E.quantile([0,10,20,30],.25),7.5)
  self.assertEqual(E.interval([4]*10),[4,4])
  with self.assertRaises(ValueError):E.quantile([],0)
 def test_clustered_episodes_do_not_add_training_units(self):
  _,episodes=E.synthetic(0)
  means=[[statistics.mean(v) for v in row] for row in episodes['A']]
  naive=[[episodes['A'][i//10][t][i%10] for t in range(6)] for i in range(40)]
  self.assertAlmostEqual(E.mean(means),E.mean(naive))
  self.assertEqual(len(means),4);self.assertEqual(len(naive),40)
 def test_invalid_scores_and_bootstrap_budget(self):
  for values in [[],[[1],[1,2]],[[float('nan')]]]:
   with self.assertRaises(ValueError):E.validate(values)
  with self.assertRaises(ValueError):E.improvement([[1,2]],[[1]])
  with self.assertRaises(ValueError):E.experiment(repetitions=1)
 def test_all_seeds_and_uncertainty_records(self):
  rows=[E.experiment(i) for i in range(8)];RESULTS['rl-evaluation']=rows
  for r in rows:
   self.assertEqual(len(r['bootstrap_draws']['iqm_difference']),1000)
   self.assertGreater(r['metrics']['B']['mean'],r['metrics']['A']['mean'])
   self.assertTrue(r['mean_point_matches_naive'])
  low,high=rows[0]['intervals']['iqm_difference'];self.assertLess(low,0);self.assertGreater(high,0)
  intervals=rows[0]['intervals'];self.assertGreater(intervals['a_mean'][1]-intervals['a_mean'][0],intervals['naive_a_mean'][1]-intervals['naive_a_mean'][0])

if __name__=='__main__':
 suite=unittest.defaultTestLoader.loadTestsFromModule(__import__(__name__))
 result=unittest.TextTestRunner(verbosity=2).run(suite)
 with Path(os.environ['AIWIKI_015I_SEED_REPORT']).open('x') as f:json.dump(RESULTS,f,indent=2);f.write('\n')
 raise SystemExit(not result.wasSuccessful())
