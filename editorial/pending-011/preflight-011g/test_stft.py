import unittest
import numpy as np
import stft as m


class STFTChecks(unittest.TestCase):
 def test_four_point_transform_by_direct_sum(self):
  x=np.array([1.,2.,3.,4.]);r=m.analyze(x,frame=4,hop=2,pad=False);w=np.array([0,.5,1,.5]);expected=np.array([sum(x[n]*w[n]*np.exp(-2j*np.pi*k*n/4) for n in range(4)) for k in range(3)]);np.testing.assert_allclose(r['spectrum'][0],expected,atol=1e-14)
 def test_reconstruction_with_padding(self):
  for n in [1,7,33,128]:
   x=np.linspace(-.4,.7,n);r=m.reconstruct(m.analyze(x));self.assertTrue(r['exactly_invertible']);np.testing.assert_allclose(r['values'],x,atol=1e-14)
 def test_actual_nola_denominator(self):
  r=m.reconstruct(m.analyze(np.arange(20.)));self.assertTrue((r['denominator']>0).all())
 def test_unpadded_first_sample_has_no_coverage(self):
  r=m.reconstruct(m.analyze(np.ones(32),pad=False));self.assertFalse(r['covered'][0]);self.assertFalse(r['exactly_invertible']);self.assertEqual(r['values'][0],0)
 def test_large_hop_can_leave_hann_zeros(self):self.assertFalse(m.reconstruct(m.analyze(np.ones(64),hop=32))['exactly_invertible'])
 def test_zero_padding_preserves_old_complex_bins(self):
  x=np.arange(32.);a=m.analyze(x,nfft=32);b=m.analyze(x,nfft=128);np.testing.assert_allclose(a['spectrum'],b['spectrum'][:,::4],atol=1e-12)
 def test_parseval_requires_interior_double_weight(self):
  x=np.array([1.,2.,3.,4.]);r=m.analyze(x,frame=4,hop=2,pad=False);self.assertAlmostEqual(m.frame_energy(r['spectrum'],4)[0],14)
 def test_magnitude_does_not_recover_sign(self):
  x=np.arange(16.);a=m.analyze(x);b=m.analyze(-x);np.testing.assert_allclose(abs(a['spectrum']),abs(b['spectrum']));np.testing.assert_allclose(m.reconstruct(b)['values'],-x,atol=1e-14)
 def test_frame_center_positions(self):
  r=m.analyze(np.ones(64));self.assertEqual(r['starts'][0]+16-r['left'],0);self.assertTrue((np.diff(r['starts'])==8).all())
 def test_frame_energy_matches_windowed_time(self):
  x=np.linspace(-1,1,64);r=m.analyze(x);work=np.pad(x,(r['left'],r['work_length']-r['left']-len(x)));expected=[np.sum((work[i:i+32]*r['window'])**2) for i in r['starts']];np.testing.assert_allclose(m.frame_energy(r['spectrum'],32),expected,atol=1e-13)
 def test_finite_demo(self):self.assertLess(m.demo()['max_reconstruction_error'],1e-13)
 def test_invalid_config(self):
  for kw in [dict(frame=3),dict(hop=0),dict(nfft=16),dict(nfft=33),dict(pad=1)]:
   with self.assertRaises(ValueError):m.analyze([1,2],**kw)
  with self.assertRaises(ValueError):m.analyze([1j])
  with self.assertRaises(ValueError):m.analyze([1,2],pad=False)
if __name__=='__main__':unittest.main()
