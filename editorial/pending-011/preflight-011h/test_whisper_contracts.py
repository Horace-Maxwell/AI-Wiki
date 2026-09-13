import unittest
import numpy as np
import whisper_contracts as m

class WhisperContractChecks(unittest.TestCase):
 def test_absolute_and_dynamic_floor_arithmetic(self):
  r=m.normalize_mel(np.tile([1e-12,1e-4,1,100],(80,1)));np.testing.assert_allclose(r['features'][0],[-.5,0,1,1.5]);self.assertEqual(r['dynamic_floor'],-6)
 def test_silence_not_bounded_to_minus_one(self):np.testing.assert_allclose(m.normalize_mel(np.zeros((80,3)))['features'],-1.5)
 def test_global_max_couples_quiet_and_loud_frames(self):
  r=m.demo()['context'];self.assertEqual(r['quiet_alone'],[-1]);self.assertEqual(r['quiet_with_loud'],[-.5,1.5])
 def test_gain_and_supported_band_shapes(self):
  a=np.array(m.normalize_mel(np.ones((128,2)))['features']);b=np.array(m.normalize_mel(np.full((128,2),100.))['features']);np.testing.assert_allclose(b-a,.5);self.assertEqual(a.shape,(128,2))
 def test_prefixes_distinguish_transcription_and_translation(self):
  a=m.prefix('zh');b=m.prefix('zh','translate');self.assertEqual(a[:2],b[:2]);self.assertNotEqual(a[2],b[2]);self.assertEqual(a[-1],'<|notimestamps|>');self.assertNotIn('<|notimestamps|>',m.prefix('zh',timestamps=True))
 def test_timestamp_grid_and_frame_geometry(self):
  r=m.timestamp_grid([0,.031,1.009,29.999,30]);self.assertEqual(r['ticks'],[0,2,50,1500,1500]);self.assertLessEqual(max(abs(x) for x in r['error']),.01+1e-12);self.assertEqual(480000//160,3000);self.assertEqual(160*2/16000,.02)
 def test_silence_override_prevents_retry(self):
  r=m.decision(-2,.9,3);self.assertFalse(r['retry']);self.assertTrue(r['skip']);self.assertFalse(r['reset_prompt'])
 def test_high_no_speech_alone_does_not_skip_confident_text(self):
  r=m.decision(-.2,.9,1);self.assertFalse(r['skip']);self.assertFalse(r['retry'])
 def test_strict_threshold_equalities(self):
  r=m.decision(-1,.9,1);self.assertFalse(r['retry']);self.assertTrue(r['skip']);r=m.decision(-2,.6,1);self.assertTrue(r['retry']);self.assertFalse(r['skip']);self.assertFalse(m.decision(-.2,.1,2.4)['retry'])
 def test_retry_schedule_and_exhaustion_are_explicit(self):
  r=m.demo();self.assertEqual(r['attempts']['selected'],1);self.assertFalse(r['attempts']['exhausted']);self.assertTrue(r['exhausted']['exhausted']);self.assertEqual(r['exhausted']['selected'],5)
 def test_prompt_reset_depends_on_retained_segment(self):
  self.assertFalse(m.decision(-.2,.1,1,temperature=.5)['reset_prompt']);self.assertTrue(m.decision(-.2,.1,1,temperature=.6)['reset_prompt']);self.assertTrue(m.decision(-.2,.1,1,condition_on_previous=False)['reset_prompt']);self.assertFalse(m.decision(-2,.9,3,temperature=.8,condition_on_previous=False)['reset_prompt'])
 def test_invalid_contracts_are_rejected(self):
  for x in [np.ones((79,2)),np.full((80,2),-1),np.full((80,2),np.nan),np.ones((80,65))]:
   with self.assertRaises(ValueError):m.normalize_mel(x)
  with self.assertRaises(ValueError):m.prefix('unsupported')
  with self.assertRaises(ValueError):m.timestamp_grid([30.1])
  with self.assertRaises(ValueError):m.decision(-2,1.2,1)
  with self.assertRaises(ValueError):m.select_attempt([])
