import unittest,math
import numpy as np
import speech_hmm as m

class SpeechHMMChecks(unittest.TestCase):
 def test_transition_and_exit_normalize_together(self):
  p=m.model([0,1,2],[1]*3,[.2,.5,.8]);np.testing.assert_allclose(p['transition'].sum(axis=1)+p['exit'],1);self.assertEqual(p['exit'][-1],1-.8)
 def test_continuous_density_can_exceed_one(self):
  r=m.infer([0],m.model([0],[.01],[.5]));self.assertAlmostEqual(r['emission_density'][0][0],1/math.sqrt(.02*np.pi));self.assertGreater(r['emission_density'][0][0],1)
 def test_one_state_includes_stay_and_exit(self):
  p=m.model([0],[1],[.6]);r=m.infer([0,0],p);self.assertAlmostEqual(r['log_likelihood'],math.log(.6*.4/(2*np.pi)));self.assertEqual(r['path'],[0,0])
 def test_minimum_duration_has_one_path(self):
  p=m.model([0,1,2],[1]*3,[.5]*3);r=m.infer([0,1,2],p);self.assertEqual(r['path'],[0,1,2]);self.assertAlmostEqual(r['log_likelihood'],3*math.log(.5)-1.5*math.log(2*np.pi))
 def test_enumeration_matches_forward_and_viterbi(self):
  d=m.demo();r=d['inference'];e=d['enumeration'];self.assertEqual(len(e['paths']),math.comb(5,2));self.assertAlmostEqual(r['log_likelihood'],e['log_likelihood']);self.assertAlmostEqual(r['viterbi_log_joint'],max(p['log_joint'] for p in e['paths']));self.assertLess(r['viterbi_log_joint'],r['log_likelihood'])
 def test_occupancy_matches_weighted_path_enumeration(self):
  d=m.demo();e=d['enumeration'];g=np.zeros((6,3))
  for row in e['paths']:
   for t,s in enumerate(row['states']):g[t,s]+=math.exp(row['log_joint']-e['log_likelihood'])
  np.testing.assert_allclose(g,d['inference']['posterior'],atol=2e-14)
 def test_posterior_flow_is_conserved(self):
  r=m.demo()['inference'];g=np.array(r['posterior']);xi=np.array(r['transition_posterior']);np.testing.assert_allclose(g.sum(axis=1),1,atol=2e-14);np.testing.assert_allclose(xi.sum(axis=2),g[:-1],atol=2e-14);np.testing.assert_allclose(xi.sum(axis=1),g[1:],atol=2e-14)
 def test_em_updates_do_not_reduce_observed_likelihood(self):self.assertTrue((np.diff(m.demo()['training_log_likelihood'])>=-1e-12).all())
 def test_one_state_em_mean_and_population_variance(self):
  p,r=m.em_step([0,1,2],m.model([1],[2],[.6]));self.assertAlmostEqual(p['means'][0],1);self.assertAlmostEqual(p['variances'][0],2/3);self.assertAlmostEqual(p['stay'][0],2/3)
 def test_geometric_duration_and_tail(self):
  r=m.demo()['duration'];self.assertEqual(r['mean'],2.5);self.assertAlmostEqual(sum(r['probabilities'])+r['tail_after_six'],1);self.assertAlmostEqual(r['probabilities'][0],.4)
 def test_scale_of_continuous_features_changes_density_not_paths(self):
  x=np.array([0,.1,1,1.1]);p=m.model([0,1],[.2,.2],[.5,.5]);a=m.infer(x,p);b=m.infer(2*x,m.model([0,2],[.8,.8],[.5,.5]));np.testing.assert_allclose(a['posterior'],b['posterior'],atol=1e-14);self.assertAlmostEqual(b['log_likelihood'],a['log_likelihood']-len(x)*math.log(2))
 def test_invalid_parameters_and_short_sequences(self):
  for args in [([0],[0],[.5]),([0],[1],[1]),([0,1],[1],[.5,.5])]:
   with self.assertRaises(ValueError):m.model(*args)
  with self.assertRaises(ValueError):m.infer([0],m.model([0,1],[1,1],[.5,.5]))
  with self.assertRaises(ValueError):m.infer([np.nan],m.model([0],[1],[.5]))
