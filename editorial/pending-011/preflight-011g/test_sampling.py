import unittest
import numpy as np
import sampling as m


class SamplingChecks(unittest.TestCase):
 def test_frequency_alias_by_hand(self):
  self.assertEqual(m.folded_frequency(6500,8000),1500);np.testing.assert_allclose(m.tone(6500),m.tone(1500),atol=2e-12,rtol=0)
 def test_alias_reflection_reverses_phase(self):np.testing.assert_allclose(m.tone(6500,phase=.3),m.tone(1500,phase=-.3),atol=2e-12,rtol=0)
 def test_integer_sample_rate_shift(self):np.testing.assert_allclose(m.tone(8500),m.tone(500),atol=2e-12,rtol=0)
 def test_nyquist_phase_component_is_lost(self):
  np.testing.assert_allclose(m.tone(4000,count=8,phase=-np.pi/2),0,atol=1e-14);np.testing.assert_allclose(m.tone(4000,count=8),(-1.)**np.arange(8))
 def test_filter_is_symmetric_and_unit_dc(self):
  h=m.lowpass(1500);self.assertEqual(len(h),63);np.testing.assert_allclose(h,h[::-1],atol=1e-15);self.assertAlmostEqual(h.sum(),1)
 def test_constant_survives_periodic_filter(self):np.testing.assert_allclose(m.periodic_filter(np.ones(100),m.lowpass(1500)),1,atol=1e-14)
 def test_before_decimation_suppresses_high_component(self):
  r=m.demo()['amplitudes'];self.assertAlmostEqual(r['raw']['1000'],.6);self.assertLess(r['filtered']['1000'],.001);self.assertAlmostEqual(r['filtered']['500'],1,delta=.001)
 def test_fir_response_predicts_amplitude(self):
  h=m.lowpass(1500);n=np.arange(len(h))-len(h)//2;gain=abs(np.dot(h,np.exp(-2j*np.pi*3000*n/8000)));self.assertAlmostEqual(m.demo()['amplitudes']['filtered']['1000'],.6*gain,places=12)
 def test_after_decimation_sources_are_indistinguishable(self):np.testing.assert_allclose(m.tone(3000)[::2],m.tone(1000)[::2],atol=2e-12,rtol=0)
 def test_projection_on_bin_aligned_cosine(self):self.assertAlmostEqual(m.amplitude(.7*m.tone(500),500,8000),.7)
 def test_even_filter_or_unsupported_projection_rejected(self):
  with self.assertRaises(ValueError):m.lowpass(1500,taps=32)
  with self.assertRaises(ValueError):m.amplitude(m.tone(500),501,8000)
 def test_invalid_values(self):
  for f,r in [(float('nan'),8000),(1,0),(80001,8000)]:
   with self.assertRaises(ValueError):m.folded_frequency(f,r)
  with self.assertRaises(ValueError):m.periodic_filter([1j,0],[1])
  with self.assertRaises(ValueError):m.lowpass(4000,8000)
if __name__=='__main__':unittest.main()
