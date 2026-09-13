import unittest
import numpy as np
import mfcc as m


class MFCCChecks(unittest.TestCase):
 def test_orthonormal_basis(self):
  for n in [2,4,8,16]:np.testing.assert_allclose(m.basis(n)@m.basis(n).T,np.eye(n),atol=4e-15)
 def test_two_band_transform_by_hand(self):
  r=m.transform([[1],[np.e]]);np.testing.assert_allclose(r['features'],[[1/np.sqrt(2)],[-1/np.sqrt(2)]],atol=1e-14)
 def test_full_inverse_recovers_log_power(self):
  x=np.exp(np.arange(12.).reshape(4,3)/10);r=m.transform(x);np.testing.assert_allclose(m.inverse_log(r['features'],4),np.log(x),atol=1e-14)
 def test_truncated_projection_error_equals_discarded_energy(self):
  r=m.demo();self.assertAlmostEqual(r['truncation_error_energy'],r['discarded_coefficient_energy']);self.assertGreater(r['truncation_error_energy'],3)
 def test_constant_power_gain_only_changes_c0_above_floor(self):
  r=m.demo();shift=np.array(r['gain_shift']);np.testing.assert_allclose(shift[0],2*np.log(4),atol=1e-14);np.testing.assert_allclose(shift[1:],0,atol=1e-14)
 def test_floor_breaks_gain_invariance(self):
  a=m.transform([[0],[1e-10]]);b=m.transform([[0],[4e-10]]);self.assertGreater(abs(b['features'][1,0]-a['features'][1,0]),.1)
 def test_lifter_known_weights_and_inverse(self):
  np.testing.assert_allclose(m.lifter_weights(4,2),[2,1,0,1],atol=1e-14)
  x=np.exp(np.arange(8.).reshape(4,2)/10);r=m.transform(x,lifter=6);np.testing.assert_allclose(m.inverse_log(r['features'],4,lifter=6),np.log(x),atol=1e-14)
 def test_zero_lifter_weight_prevents_inverse(self):
  with self.assertRaises(ValueError):m.inverse_log(m.transform(np.ones((4,2)),lifter=2)['features'],4,lifter=2)
 def test_centering_removes_per_coefficient_means(self):
  r=np.array(m.demo()['centered']);np.testing.assert_allclose(r.mean(axis=1),0,atol=1e-15)
 def test_orthogonality_does_not_diagonalize_arbitrary_covariance(self):self.assertGreater(m.demo()['max_offdiagonal_covariance'],.5)
 def test_floor_erases_subfloor_differences(self):np.testing.assert_array_equal(m.transform([[0],[0]])['features'],m.transform([[1e-20],[1e-20]])['features'])
 def test_invalid_input(self):
  for x in [[],[[1]],[[1j],[0]],[[-1],[1]],[[float('nan')],[1]]]:
   with self.assertRaises(ValueError):m.transform(x)
  with self.assertRaises(ValueError):m.transform(np.ones((4,2)),coefficients=5)
  with self.assertRaises(ValueError):m.transform(np.ones((4,2)),lifter=-1)
if __name__=='__main__':unittest.main()
