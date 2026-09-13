import unittest
import numpy as np
import enhancement as m


class EnhancementChecks(unittest.TestCase):
    def test_transform_round_trip_including_short_and_odd_signals(self):
        rng=np.random.default_rng(7)
        for n in [1,3,31,64,65,511,4096]:
            for frame in [8,32,64,256]:
                x=rng.normal(size=n);a=m.analyze(x,frame)
                np.testing.assert_allclose(m.synthesize(a,a['z']),x,atol=2e-15)
    def test_sine_window_complementarity(self):
        a=m.analyze(np.ones(64));w=a['window'];np.testing.assert_allclose(w[:32]**2+w[32:]**2,1,atol=4e-16)
    def test_unchanged_noise_free_signal(self):
        x=np.sin(np.arange(129));r=m.enhance(x,np.zeros(256),'magnitude');np.testing.assert_allclose(r['values'],x,atol=1e-15)
    def test_calibration_excludes_padded_frames(self):
        p=m.noise_profile(np.ones(256),64);self.assertEqual(p['frames'],7)
        w=np.sin(np.pi*(np.arange(64)+.5)/64);np.testing.assert_allclose(p['magnitude'],abs(np.fft.rfft(w)),atol=1e-14)
        with self.assertRaises(ValueError):m.noise_profile(np.zeros(63))
    def test_three_gains_by_hand(self):
        p={'magnitude':np.full(5,2.),'power':np.full(5,4.)};x=np.full((1,5),3.)
        for mode,value in [('magnitude',1/3),('power',np.sqrt(5)/3),('wiener',5/9)]:np.testing.assert_allclose(m.gains(x,p,mode),value,atol=1e-15)
    def test_power_subtraction_and_wiener_gains_differ(self):
        p={'power':np.ones(5)};x=np.full((1,5),2.)
        np.testing.assert_allclose(m.gains(x,p,'power')**2,m.gains(x,p,'wiener'),atol=2e-16)
    def test_gain_floor_and_zero_bins(self):
        p={'power':np.ones(5)*100};g=m.gains(np.zeros((2,5)),p,'power',floor=.03);np.testing.assert_array_equal(g,np.full((2,5),.03))
        self.assertEqual(m.enhance(np.zeros(64),np.ones(64))['values'].tolist(),[0.]*64)
    def test_gain_decay_recurrence_and_reset(self):
        p={'magnitude':np.ones(5)};a=np.tile([2.,1.,1.,2.],(5,1)).T
        np.testing.assert_allclose(m.gains(a,p,decay=.5)[:,0],[.5,.25,.125,.5])
        self.assertEqual(m.gains(a[1:2],p,decay=.5)[0,0],0)
    def test_integer_magnitudes_do_not_overflow(self):
        x=np.full((1,5),20,dtype=np.uint8);p={'power':np.full(5,200,dtype=np.uint8)}
        np.testing.assert_allclose(m.gains(x,p,'wiener'),.5)
    def test_wiener_minimum_from_independent_enumeration(self):
        s=np.array([-1,-1,1,1]);n=np.array([-2,2,-2,2]);optimum=1/5
        for g in [0,.1,.2,.3,.8,1]:self.assertAlmostEqual(np.mean((g*(s+n)-s)**2),m.wiener_risk(g,1,4))
        self.assertLess(m.wiener_risk(optimum,1,4),m.wiener_risk(.19,1,4));self.assertAlmostEqual(m.wiener_risk(optimum,1,4),.8)
    def test_correlated_noise_breaks_independent_risk_assumption(self):
        s=np.array([-1.,1]);n=-.5*s
        self.assertEqual(np.mean((2*(s+n)-s)**2),0);self.assertGreater(m.wiener_risk(2,1,.25),0)
    def test_band_targets_show_cancellation_and_silence(self):
        r=m.band_target([1],[-.5],[[1]]);self.assertEqual(r['raw'][0],2);self.assertEqual(r['clipped'][0],1)
        r=m.band_target([1,0],[0,0],[[1,1]]);self.assertFalse(r['defined'][0]);self.assertEqual(r['raw'][0],0)
    def test_band_partition_reproduces_total_energy(self):
        s=np.array([1+1j,2.,-1j]);w=np.array([[1,.5,0],[0,.5,1]])
        r=m.band_target(s,2*s,w);np.testing.assert_allclose(r['raw'],.5);self.assertTrue(r['defined'].all())
    def test_synthetic_improvement_and_noise_profile_mismatch(self):
        r=m.demo();self.assertAlmostEqual(r['before']['mse'],.08)
        for v in r['methods'].values():self.assertLess(v['score']['mse'],.001)
        self.assertGreater(r['stale_calibration']['mse'],.07)
    def test_metric_degeneracy_and_formula(self):
        self.assertEqual(m.mse_score([0,0],[1,1])['status'],'silent-reference');self.assertEqual(m.mse_score([1,1],[1,1])['status'],'exact')
        r=m.mse_score([1,-1],[.5,-.5]);self.assertAlmostEqual(r['snr_db'],10*np.log10(4));self.assertEqual(r['mse'],.25)
    def test_invalid_inputs_and_parameters(self):
        for x in [[],[True],[1j],[float('nan')],[9],['1']]:
            with self.assertRaises(ValueError):m.analyze(x)
        for n in [7,9,300,True]:
            with self.assertRaises(ValueError):m.analyze([1],n)
        for kwargs in [dict(mode='unknown'),dict(factor=-1),dict(floor=2),dict(decay=1),dict(factor=True)]:
            with self.assertRaises(ValueError):m.gains(np.ones((1,5)),{'magnitude':np.ones(5)},**kwargs)
        with self.assertRaises(ValueError):m.band_target([1],[1],[[.5]])
        with self.assertRaises(ValueError):m.wiener_risk(.5,0,0)
        with self.assertRaises(ValueError):m.mse_score([1],[1,2])


if __name__=='__main__':unittest.main()
