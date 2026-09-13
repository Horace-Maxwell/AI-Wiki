import unittest
import numpy as np
import mel as m


class MelChecks(unittest.TestCase):
 def test_named_scales_have_different_coordinates(self):
  self.assertEqual(float(m.convert(1000)),15);self.assertAlmostEqual(float(m.convert(1000,'htk')),2595*np.log10(1+1000/700));self.assertNotEqual(float(m.convert(1000)),float(m.convert(1000,'htk')))
 def test_round_trip_and_upper_domain(self):
  x=np.array([0,100,999.9,1000,8000,24000,48000.])
  for scale in ('slaney','htk'):np.testing.assert_allclose(m.convert(m.convert(x,scale),scale,True),x,rtol=1e-13,atol=1e-10)
 def test_piecewise_continuity(self):
  self.assertAlmostEqual(float(m.convert(1000-1e-7)),float(m.convert(1000+1e-7)),places=7)
 def test_equal_mel_edges_not_equal_hz(self):
  r=m.bank();d=np.diff(m.convert(r['edges']));np.testing.assert_allclose(d,d[0]);self.assertGreater(np.ptp(np.diff(r['edges'])),10)
 def test_triangle_area_scaling(self):
  a=m.bank();p=m.bank(normalization='peak');factor=2/(a['edges'][2:]-a['edges'][:-2]);np.testing.assert_allclose(a['matrix'],p['matrix']*factor[:,None]);self.assertTrue((p['matrix']>=0).all());self.assertTrue((p['matrix']<=1+1e-14).all())
 def test_discrete_filter_can_be_empty(self):
  with self.assertRaises(ValueError):m.bank(nfft=4,bands=16)
 def test_parseval_one_sided_energy(self):
  x=np.array([1.,2.,3.,4.]);self.assertAlmostEqual(m.one_sided_energy(x).sum(),30);self.assertAlmostEqual(m.demo()['time_energy'],20)
 def test_pooling_loses_supported_spectral_detail(self):
  r=m.demo();a=np.array(r['collision']['first']);b=np.array(r['collision']['second']);matrix=np.array(r['filters']);self.assertTrue((b>=0).all());self.assertAlmostEqual(np.max(abs(a-b)),.25);np.testing.assert_allclose(matrix@a,matrix@b,atol=1e-14,rtol=0)
  changed=np.flatnonzero(a!=b);self.assertTrue(set(changed)<=set(r['collision']['active_bins']));self.assertEqual(len(changed),3)
 def test_power_gain_db_law(self):np.testing.assert_allclose(m.log_power([4,40])-m.log_power([1,10]),10*np.log10(4))
 def test_silence_floor_explicit(self):np.testing.assert_allclose(m.log_power([0,1e-20]),[-120,-120])
 def test_full_bank_configuration(self):
  r=m.bank(rate=48000,nfft=512,bands=10,scale='htk');self.assertEqual(r['matrix'].shape,(10,257));self.assertAlmostEqual(r['edges'][-1],24000)
 def test_invalid_configuration(self):
  for kw in [dict(rate=0),dict(nfft=5),dict(bands=True),dict(scale='unknown'),dict(fmax=5000),dict(normalization='x')]:
   with self.assertRaises(ValueError):m.bank(**kw)
  for x in [[-1],[float('nan')],[1j]]:
   with self.assertRaises(ValueError):m.log_power(x)
if __name__=='__main__':unittest.main()
