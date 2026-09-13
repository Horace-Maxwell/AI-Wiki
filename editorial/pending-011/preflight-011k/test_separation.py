import unittest
import numpy as np
import separation as m


class SeparationChecks(unittest.TestCase):
    def test_oracle_ratio_masks_and_psm_by_hand(self):
        r=m.oracle_masks([[1],[-1.5]])
        np.testing.assert_allclose(r['amplitude'][:,0],[.4,.6]);np.testing.assert_allclose(r['wiener'][:,0],[4/13,9/13]);np.testing.assert_allclose(r['phase'][:,0],[-2,3])
        np.testing.assert_allclose(r['phase']*r['mixture'],[[1],[-1.5]])
    def test_phase_mask_is_real_least_squares_projection(self):
        r=m.oracle_masks([[1+1j],[2-1j]]);g=r['phase'][0,0];y=r['mixture'][0];s=1+1j
        self.assertAlmostEqual(g,1/3);self.assertAlmostEqual(abs(g*y-s)**2,1)
        for other in [g-.1,g+.1]:self.assertGreater(abs(other*y-s)**2,abs(g*y-s)**2)
    def test_exact_cancellation_cannot_be_recovered_by_any_finite_mask(self):
        r=m.oracle_masks([[1],[-1]]);self.assertFalse(r['phase_defined'][0]);self.assertEqual(r['mixture'][0],0);np.testing.assert_array_equal(r['phase']*r['mixture'],[[0],[0]])
    def test_silent_oracle_bins_have_explicit_equal_shares(self):
        r=m.oracle_masks(np.zeros((3,2)));np.testing.assert_allclose(r['amplitude'],1/3);np.testing.assert_allclose(r['wiener'],1/3);self.assertFalse(r['phase_defined'].any())
    def test_assignment_global_minimum_and_tie_policy(self):
        r=m.best_assignment([[4,0,3],[0,5,4],[7,2,0]]);self.assertEqual(r['assignment'],[1,0,2]);self.assertEqual(r['loss'],0)
        self.assertEqual(m.best_assignment(np.ones((3,3)))['assignment'],[0,1,2])
    def test_output_and_reference_permutations_preserve_pit(self):
        rng=np.random.default_rng(1);s=rng.normal(size=(3,15));e=s+.2*rng.normal(size=s.shape);base=m.pit_mse(e,s)['loss']
        for order in [[2,0,1],[1,0,2]]:self.assertAlmostEqual(m.pit_mse(e[order],s)['loss'],base);self.assertAlmostEqual(m.pit_mse(e,s[order])['loss'],base)
    def test_time_swapping_is_hidden_by_independent_block_matching(self):
        r=m.demo()['temporal_swap'];self.assertEqual(r['whole_clip_mse'],1);self.assertEqual(r['independent_block_mse'],[0,0])
    def test_sisdr_scale_and_polarity_invariance(self):
        s=np.array([1.,-1,1,-1]);noise=np.array([1.,1,-1,-1]);a=m.sisdr(s,s+.5*noise)
        self.assertAlmostEqual(a['db'],10*np.log10(4));self.assertAlmostEqual(a['orthogonality'],0)
        for scale in [.2,2,-2]:self.assertAlmostEqual(m.sisdr(s,scale*(s+.5*noise))['db'],a['db'])
    def test_centering_policy_is_explicit(self):
        s=np.array([1.,-1,1,-1]);e=s+2
        self.assertEqual(m.sisdr(s,e)['status'],'exact-up-to-scale');self.assertAlmostEqual(m.sisdr(s,e,False)['db'],10*np.log10(1/4))
    def test_sisdr_degenerate_states_are_not_invented_finite_scores(self):
        s=[1,-1,1,-1]
        for reference,estimate,status in [([0]*4,s,'silent-reference'),(s,[0]*4,'silent-estimate'),(s,[1,1,-1,-1],'orthogonal'),(s,[2,-2,2,-2],'exact-up-to-scale')]:
            r=m.sisdr(reference,estimate);self.assertEqual(r['status'],status);self.assertIsNone(r['db'])
    def test_mask_sum_and_waveform_mixture_consistency(self):
        x=np.sin(np.arange(65));w=np.arange(12.).reshape(3,4)/10;r=m.mask_model(x,w)
        np.testing.assert_allclose(r['masks'].sum(axis=0),1,atol=2e-16);np.testing.assert_allclose(r['waves'].sum(axis=0),x,atol=1e-15)
    def test_parseval_loss_matches_actual_time_mse_even_and_odd(self):
        rng=np.random.default_rng(9)
        for length in [15,16,127,128]:
            s=rng.normal(size=(2,length))*.2;x=s.sum(axis=0);w=rng.normal(size=(2,4))*.1;r=m.objective(x,s,w)
            self.assertAlmostEqual(r['loss'],m.pit_mse(r['model']['waves'],s)['loss'],places=14)
    def test_pit_weight_gradient_by_finite_differences_away_from_ties(self):
        t=np.arange(31);s=np.array([np.sin(2*np.pi*3*t/31),.5*np.sin(2*np.pi*10*t/31)]);x=s.sum(axis=0);w=np.array([[.2,.5,-.1,.3],[-.2,-.3,.2,-.1]]);r=m.objective(x,s,w)
        for index in np.ndindex(w.shape):
            plus=w.copy();minus=w.copy();plus[index]+=1e-6;minus[index]-=1e-6
            rp=m.objective(x,s,plus);rm=m.objective(x,s,minus);self.assertEqual(rp['assignment'],rm['assignment'])
            self.assertAlmostEqual((rp['loss']-rm['loss'])/2e-6,r['gradient'][index],delta=2e-10)
    def test_actual_training_reduces_fixed_mixture_loss(self):
        r=m.demo();self.assertAlmostEqual(r['training']['first'],.065);self.assertLess(r['training']['last'],.002)
        self.assertTrue(np.all(np.diff(r['training']['history'])<0));self.assertAlmostEqual(r['swapped_output_mse'],r['training']['last']);self.assertLess(r['mixture_residual'],1e-15)
    def test_zero_step_training_and_finite_large_weights(self):
        s=np.array([[1,-1,1,-1],[1,1,-1,-1]])*.1;r=m.fit(s.sum(axis=0),s,steps=0);self.assertEqual(len(r['history']),1);self.assertTrue(np.isfinite(r['waves']).all())
        a=m.mask_model(s.sum(axis=0),[[64,64,64,64],[-64,-64,-64,-64]]);self.assertTrue(np.isfinite(a['masks']).all())
    def test_invalid_shapes_and_nonfinite_inputs(self):
        for x in [[],[1,2,3],[1j]*4,[True]*4,[float('nan')]*4,[9]*4]:
            with self.assertRaises(ValueError):m.real(x,1)
        for c in [[[1]],[[1,2,3],[4,5,6]],[[0,float('inf')],[0,1]]]:
            with self.assertRaises(ValueError):m.best_assignment(c)
        with self.assertRaises(ValueError):m.oracle_masks([[1],[float('nan')]])
        with self.assertRaises(ValueError):m.sisdr([1]*4,[1]*5)
        with self.assertRaises(ValueError):m.fit([1]*4,[[1]*4,[0]*4],rate=float('nan'))
        with self.assertRaises(ValueError):m.mask_model([1]*4,np.ones((2,3)))


if __name__=='__main__':unittest.main()
