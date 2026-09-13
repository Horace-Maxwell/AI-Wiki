import unittest
import numpy as np
import vad as m


class VADChecks(unittest.TestCase):
    def test_energy_and_partial_frame_by_hand(self):
        r=m.frame_features(np.r_[np.ones(160)*.5,np.ones(40)*.25],frame_ms=10)
        self.assertEqual(r['valid_samples'],[160,40]);np.testing.assert_allclose(r['energy'],[.25,.0625])
        self.assertAlmostEqual(r['db'][0],10*np.log10(.25))
    def test_gain_changes_power_in_db(self):
        a=m.frame_features(np.ones(160)*.1,frame_ms=10);b=m.frame_features(np.ones(160)*.2,frame_ms=10)
        self.assertAlmostEqual(b['db'][0]-a['db'][0],20*np.log10(2))
    def test_silence_floor_and_one_sample_crossing(self):
        r=m.frame_features([0]);self.assertEqual(r['db'],[-120]);self.assertEqual(r['zero_crossing'],[0])
    def test_zero_crossing_uses_sign_change_not_semantic_speech(self):
        r=m.frame_features([1,-1,1,-1]);self.assertEqual(r['zero_crossing'],[1]);self.assertEqual(r['energy'],[1])
        self.assertEqual(m.frame_features([1,1,1,1])['energy'],[1])
    def test_energy_equality_is_accepted(self):
        self.assertEqual(m.energy_mask(dict(db=[-30.,-30.1]),-30),[True,False])
    def test_hysteresis_on_and_off_equalities(self):
        s=m.Hysteresis(min_speech=1,min_silence=1);s.feed([.6,.4,.3]);r=s.finish()
        self.assertEqual(r['spans'],[[0,2]]);self.assertEqual(r['events'][0]['detected_at'],3)
    def test_intermediate_probability_resets_consecutive_low_run(self):
        s=m.Hysteresis(min_speech=1,min_silence=2);s.feed([.7,.2,.5,.2,.2]);r=s.finish()
        self.assertEqual(r['spans'],[[0,3]]);self.assertEqual(r['events'][0]['detected_at'],5)
    def test_short_speech_is_discarded_at_confirmed_end(self):
        s=m.Hysteresis(min_speech=2,min_silence=1);s.feed([.7,.1]);r=s.finish()
        self.assertEqual(r['spans'],[]);self.assertFalse(r['events'][0]['kept'])
    def test_minimum_duration_equality_is_kept(self):
        s=m.Hysteresis(min_speech=2,min_silence=1);s.feed([.7,.8,.1]);self.assertEqual(s.finish()['spans'],[[0,2]])
    def test_eof_flush_keeps_unconfirmed_short_low_run(self):
        s=m.Hysteresis(min_speech=1,min_silence=2);s.feed([.7,.1]);self.assertEqual(s.finish()['spans'],[[0,2]])
    def test_stream_chunking_does_not_change_result(self):
        p=m.demo()['probabilities'];whole=m.Hysteresis();whole.feed(p);expected=whole.finish()
        for split in range(len(p)+1):
            s=m.Hysteresis();s.feed(p[:split]);s.feed(p[split:]);self.assertEqual(s.finish(),expected)
    def test_finish_is_idempotent_and_reset_is_required(self):
        s=m.Hysteresis();s.feed([.7,.8]);a=s.finish();self.assertEqual(s.finish(),a)
        with self.assertRaises(ValueError):s.feed([.7])
        s.reset();s.feed([.1]);self.assertEqual(s.finish()['spans'],[])
    def test_padding_clips_and_merges(self):
        self.assertEqual(m.padding([[0,2],[4,6]],7,pad=1),[[0,7]])
        self.assertEqual(m.padding([],0),[])
    def test_duration_weighted_errors_by_hand(self):
        r=m.frame_metrics([True,False],[False,True],[.1,.2])
        self.assertEqual(r['miss'],.1);self.assertEqual(r['false_alarm'],.2);self.assertEqual(r['miss_rate'],1);self.assertEqual(r['false_alarm_rate'],1)
        a=m.demo()['energy_metrics'];self.assertAlmostEqual(a['miss_rate'],.5);self.assertAlmostEqual(a['false_alarm_rate'],.4)
    def test_absent_classes_have_undefined_rates(self):
        r=m.frame_metrics([False],[False],[.02]);self.assertIsNone(r['miss_rate']);self.assertIsNone(r['precision']);self.assertEqual(r['false_alarm_rate'],0)
    def test_invalid_input_and_probability_transaction(self):
        for x in [[],[1.1],[True],[float('nan')]]:
            with self.assertRaises(ValueError):m.frame_features(x)
        with self.assertRaises(ValueError):m.Hysteresis(on=.3,off=.4)
        s=m.Hysteresis()
        with self.assertRaises(ValueError):s.feed([.7,2.])
        self.assertEqual(s.index,0)
        with self.assertRaises(ValueError):m.frame_metrics([0,1],[True,False],[.1,.1])


if __name__=='__main__':unittest.main()
