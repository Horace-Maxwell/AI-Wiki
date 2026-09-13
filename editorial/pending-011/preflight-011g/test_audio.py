import io,struct,unittest,wave
import numpy as np
import audio as m


class AudioChecks(unittest.TestCase):
 def test_rms_population_identity(self):
  r=m.stats([1,2,3]);self.assertEqual(r['mean'],[2]);self.assertAlmostEqual(r['population_variance'][0],2/3);self.assertAlmostEqual(r['rms'][0]**2,14/3);self.assertNotEqual(r['population_variance'][0],np.var([1,2,3],ddof=1))
 def test_tone_and_db_reference(self):
  r=m.demo()['tone'];self.assertAlmostEqual(r['rms'][0],.5/np.sqrt(2));self.assertAlmostEqual(r['peak'][0],.5);self.assertAlmostEqual(r['rms_dbfs'][0],20*np.log10(.5/np.sqrt(2)))
 def test_gain_changes_rms_db_by_twenty_log(self):
  x=[.1,-.1];a=m.stats(x);b=m.stats(np.array(x)*2);self.assertAlmostEqual(b['rms_dbfs'][0]-a['rms_dbfs'][0],20*np.log10(2))
 def test_stereo_average_can_cancel(self):
  r=m.demo();np.testing.assert_allclose(r['stereo']['rms'],[.5/np.sqrt(2)]*2);self.assertEqual(r['mono_average']['energy'],[0]);self.assertTrue(r['mono_average']['silence'][0])
 def test_signed_grid_endpoints(self):
  r=m.quantize([-1,1],16);self.assertEqual(r['integers'],[[-32768],[32767]]);self.assertEqual(r['max_error'],1/32768);self.assertEqual(r['saturated'],1)
 def test_nearest_even_and_clipping(self):self.assertEqual(m.quantize([-1,-.75,-.25,.25,.75,1],2)['integers'],[[-2],[-2],[0],[0],[1],[1]])
 def test_half_step_bound_only_without_overload(self):
  r=m.quantize(np.linspace(-1,.5,61),2);self.assertLessEqual(r['max_error'],r['step']/2);self.assertEqual(r['saturated'],0)
 def test_clipping_is_not_small_quantization_noise(self):
  r=m.demo()['clipping'];self.assertGreater(r['saturated'],0);self.assertGreater(r['max_error'],.49)
 def test_wav_header_and_interleaving(self):
  data=m.pcm16([[0,.5],[-1,0]],8000)
  with wave.open(io.BytesIO(data),'rb') as w:
   self.assertEqual((w.getnchannels(),w.getsampwidth(),w.getframerate(),w.getnframes()),(2,2,8000,2));self.assertEqual(struct.unpack('<4h',w.readframes(2)),(0,16384,-32768,0))
 def test_silence_has_explicit_undefined_db(self):
  self.assertEqual(m.stats([0,0])['rms_dbfs'],[None]);self.assertEqual(m.stats([0])['silence'],[True])
 def test_input_not_modified(self):
  x=np.array([.1,.2]);before=x.copy();m.quantize(x);np.testing.assert_array_equal(x,before)
 def test_invalid_inputs(self):
  for x in [[],[float('nan')],[9],[1j],np.zeros((2,3))]:
   with self.assertRaises(ValueError):m.stats(x)
  for b in [True,1,17]:
   with self.assertRaises(ValueError):m.quantize([0],b)
  with self.assertRaises(ValueError):m.pcm16([0],0)
if __name__=='__main__':unittest.main()
