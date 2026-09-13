import unittest,math
import numpy as np
import rnnt as m

class RNNTChecks(unittest.TestCase):
 def test_uniform_target_probability_and_terminal_blank(self):
  r=m.infer(np.zeros((2,3,3)),[1,1]);self.assertAlmostEqual(r['probability'],3/81);self.assertEqual(m.enumerate_alignments(np.zeros((2,3,3)),[1,1])['count'],3)
 def test_multiple_repeated_labels_can_share_one_frame(self):
  e=m.enumerate_alignments(np.zeros((1,4,2)),[1,1,1]);self.assertEqual(e['count'],1);self.assertEqual([s[2] for s in e['alignments'][0]['steps']],[1,1,1,0]);self.assertAlmostEqual(e['probability'],1/16)
 def test_empty_target_is_all_blanks(self):self.assertAlmostEqual(m.infer(np.zeros((2,1,2)),[])['probability'],.25)
 def test_alignment_count_is_stars_and_bars(self):
  for T in range(1,5):
   for U in range(4):self.assertEqual(m.enumerate_alignments(np.zeros((T,U+1,2)),[1]*U)['count'],math.comb(T+U-1,U))
 def test_dynamic_program_matches_enumeration(self):
  d=m.demo();self.assertAlmostEqual(d['inference']['log_probability'],d['enumeration']['log_probability']);self.assertAlmostEqual(d['inference']['log_probability'],d['inference']['backward_start'])
 def test_edge_posteriors_count_labels_and_consumed_frames(self):
  r=m.demo()['inference'];self.assertAlmostEqual(np.sum(r['blank_posterior']),2);self.assertAlmostEqual(np.sum(r['label_posterior']),2);self.assertAlmostEqual(np.sum(r['state_visits']),4);self.assertLessEqual(np.max(r['state_visits']),1+1e-14);np.testing.assert_allclose(np.array(r['blank_posterior'])[-1,:-1],0,atol=1e-14)
 def test_posteriors_match_enumerated_edge_counts(self):
  d=m.demo();b=np.zeros((2,3));y=b.copy();z=d['enumeration']['log_probability']
  for path in d['enumeration']['alignments']:
   for t,u,k in path['steps']:(b if k==0 else y)[t,u]+=np.exp(path['log_probability']-z)
  np.testing.assert_allclose(b,d['inference']['blank_posterior'],atol=1e-14);np.testing.assert_allclose(y,d['inference']['label_posterior'],atol=1e-14)
 def test_gradient_by_central_difference(self):
  x=np.array(m.demo()['logits']);g=np.array(m.infer(x,[1,1])['gradient']);eps=1e-5
  for i in np.ndindex(x.shape):
   a=x.copy();b=x.copy();a[i]+=eps;b[i]-=eps;self.assertAlmostEqual(g[i],(m.infer(a,[1,1])['loss']-m.infer(b,[1,1])['loss'])/(2*eps),delta=6e-10)
  np.testing.assert_allclose(g.sum(axis=2),0,atol=2e-14)
 def test_additive_joiner_gradient_sums_over_other_axis(self):
  a=np.array([[.2,.1],[-.1,.3]]);p=np.array([[.1,-.1],[.3,.1]]);g=np.array(m.infer(m.additive_joiner(a,p),[1])['gradient']);eps=1e-5
  plus=a.copy();minus=a.copy();plus[0,0]+=eps;minus[0,0]-=eps;estimate=(m.infer(m.additive_joiner(plus,p),[1])['loss']-m.infer(m.additive_joiner(minus,p),[1])['loss'])/(2*eps);self.assertAlmostEqual(g.sum(axis=1)[0,0],estimate,delta=5e-10)
 def test_output_prefix_changes_joiner_distribution(self):
  x=m.additive_joiner([[0,0]],[[0,0],[-1,1]]);lp,_=m.inputs(x,[1]);self.assertNotEqual(lp[0,0,1],lp[0,1,1]);self.assertTrue((np.diff(m.demo()['training_losses'])<0).all())
 def test_extreme_logits_stay_finite_in_log_space(self):
  x=np.full((6,6,4),-50.);x[:,:,3]=50;r=m.infer(x,[1]*5);self.assertGreater(r['loss'],1000);self.assertTrue(np.isfinite(r['gradient']).all());self.assertAlmostEqual(np.sum(r['state_visits']),11,places=10)
 def test_reject_blank_targets_and_wrong_lattice(self):
  for x,target in [(np.zeros((0,2,2)),[1]),(np.zeros((2,2,2)),[]),(np.zeros((2,2,2)),[0]),(np.full((2,2,2),np.inf),[1]),(np.zeros((2,2,2),complex),[1])]:
   with self.assertRaises(ValueError):m.infer(x,target)
