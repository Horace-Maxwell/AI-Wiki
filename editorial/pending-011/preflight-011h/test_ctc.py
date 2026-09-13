import unittest
import numpy as np
import ctc as m

class CTCChecks(unittest.TestCase):
 def test_merge_before_removing_blank(self):self.assertEqual(m.collapse([1,1]),(1,));self.assertEqual(m.collapse([1,0,1]),(1,1));self.assertEqual(m.collapse([0,0,1,1,0,2,2]),(1,2))
 def test_two_frame_probability_by_hand(self):self.assertAlmostEqual(np.exp(m.infer(np.log([[.4,.6],[.4,.6]]),[1])['log_probability']),.84)
 def test_distinct_two_labels_have_five_three_frame_paths(self):self.assertAlmostEqual(np.exp(m.infer(np.zeros((3,3)),[1,2])['log_probability']),5/27)
 def test_repeated_labels_need_extra_blank_frames(self):
  r=m.infer(np.zeros((2,2)),[1,1]);self.assertFalse(r['possible']);self.assertIsNone(r['loss']);self.assertIsNone(r['gradient']);self.assertEqual(r['minimum_frames'],3);self.assertAlmostEqual(np.exp(m.infer(np.zeros((3,2)),[1,1])['log_probability']),1/8)
 def test_empty_and_zero_frame_boundaries(self):
  self.assertAlmostEqual(m.infer(np.zeros((2,2)),[])['loss'],np.log(4));self.assertEqual(m.infer(np.zeros((0,2)),[])['loss'],0);self.assertIsNone(m.infer(np.zeros((0,2)),[1])['gradient'])
 def test_dynamic_program_matches_every_enumerated_output(self):
  x=np.array([[.2,-.3,.1],[-.1,.4,0],[.1,-.2,.5]]);e=m.enumerate_outputs(x);self.assertAlmostEqual(e['total'],1)
  for row in e['distribution']:self.assertAlmostEqual(np.exp(m.infer(x,row['labels'])['log_probability']),row['probability'])
 def test_greedy_path_is_not_label_mode(self):
  r=m.demo()['enumeration'];self.assertEqual(r['best_path_labels'],[]);self.assertEqual(r['mode']['labels'],[1]);self.assertAlmostEqual(r['mode']['probability'],.4025);self.assertAlmostEqual(r['best_path_probability'],.16)
 def test_posterior_and_gradient_normalization(self):
  r=m.infer(np.zeros((4,3)),[1,2]);np.testing.assert_allclose(np.sum(r['posterior'],axis=1),1,atol=1e-14);np.testing.assert_allclose(np.sum(r['gradient'],axis=1),0,atol=1e-14)
 def test_gradient_by_central_difference(self):
  x=np.array([[.1,-.2,.3],[.2,.3,-.1],[-.3,.2,.1]]);g=np.array(m.infer(x,[1,2])['gradient']);eps=1e-5
  for index in np.ndindex(x.shape):
   plus=x.copy();minus=x.copy();plus[index]+=eps;minus[index]-=eps;self.assertAlmostEqual(g[index],(m.infer(plus,[1,2])['loss']-m.infer(minus,[1,2])['loss'])/(2*eps),delta=5e-10)
 def test_direct_logit_training_decreases_loss(self):self.assertTrue((np.diff(m.demo()['training_losses'])<0).all())
 def test_log_space_retains_very_small_target_mass(self):
  x=np.full((8,4),-50.);x[:,3]=50.;r=m.infer(x,[1,2,1,2,1,2]);self.assertTrue(r['possible']);self.assertGreater(r['loss'],745);self.assertTrue(np.isfinite(r['gradient']).all());np.testing.assert_allclose(np.sum(r['posterior'],axis=1),1,atol=1e-11)
 def test_invalid_logits_and_blank_targets(self):
  for x,y in [(np.zeros((9,2)),[]),(np.zeros((2,1)),[]),(np.zeros((2,2)),[0]),(np.zeros((2,2)),[True]),(np.full((2,2),np.nan),[]),(np.zeros((2,2),complex),[])]:
   with self.assertRaises(ValueError):m.infer(x,y)
