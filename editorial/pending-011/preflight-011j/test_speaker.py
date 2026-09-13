import unittest
import numpy as np
import speaker as m


class SpeakerChecks(unittest.TestCase):
    def test_uniform_statistics_by_hand(self):
        r=m.pooling([[1,0],[1,2],[3,0],[3,2]])
        np.testing.assert_allclose(r['mean'],[2,1]);np.testing.assert_allclose(r['variance'],[1,1]);np.testing.assert_allclose(r['std'],np.sqrt(1+1e-8))
    def test_channel_attention_normalizes_over_time(self):
        r=m.pooling([[0,0],[2,4]],[[0,np.log(3)],[np.log(3),0]])
        np.testing.assert_allclose(r['weights'],[[.25,.75],[.75,.25]]);np.testing.assert_allclose(r['mean'],[1.5,1])
    def test_pooling_is_permutation_invariant_for_supplied_frames(self):
        x=np.array([[1.,2],[3,1],[0,4]]);a=np.array([[0.,1],[2,0],[-1,2]]);order=[2,0,1]
        np.testing.assert_allclose(m.pooling(x,a)['pooled'],m.pooling(x[order],a[order])['pooled'])
    def test_pooling_frame_gradient_by_finite_difference(self):
        x=np.array([[1.,2],[3,1],[0,4]]);a=np.array([[0.,1],[2,0],[-1,2]]);u=np.array([.2,-.4,.3,.7]);g=m.pooling_vjp(x,a,u)['frames'];eps=1e-5
        for i in np.ndindex(x.shape):
            plus=x.copy();minus=x.copy();plus[i]+=eps;minus[i]-=eps
            fd=(u@m.pooling(plus,a)['pooled']-u@m.pooling(minus,a)['pooled'])/(2*eps)
            self.assertAlmostEqual(g[i],fd,delta=2e-10)
    def test_pooling_attention_gradient_by_finite_difference(self):
        x=np.array([[1.,2],[3,1],[0,4]]);a=np.array([[0.,1],[2,0],[-1,2]]);u=np.array([.2,-.4,.3,.7]);g=m.pooling_vjp(x,a,u)['attention'];eps=1e-5
        for i in np.ndindex(a.shape):
            plus=a.copy();minus=a.copy();plus[i]+=eps;minus[i]-=eps
            self.assertAlmostEqual(g[i],(u@m.pooling(x,plus)['pooled']-u@m.pooling(x,minus)['pooled'])/(2*eps),delta=2e-10)
        np.testing.assert_allclose(g.sum(axis=0),0,atol=1e-14)
    def test_constant_channel_has_explicit_stabilized_std(self):
        r=m.pooling([[2],[2]]);self.assertEqual(r['variance'][0],0);self.assertEqual(r['std'][0],1e-4)
        np.testing.assert_allclose(m.pooling_vjp([[2],[2]],[[0],[0]],[0,1])['frames'],0)
    def test_enrollment_is_mean_of_unit_embeddings(self):
        np.testing.assert_allclose(m.enroll([[2,0],[0,1]]),[1/np.sqrt(2)]*2)
        np.testing.assert_allclose(m.enroll([[20,0],[0,.1]]),m.enroll([[2,0],[0,1]]))
    def test_cancelled_or_zero_enrollment_is_rejected(self):
        for x in [[[1,0],[-1,0]],[[0,0]]]:
            with self.assertRaises(ValueError):m.enroll(x)
    def test_open_set_rejects_while_closed_set_must_choose(self):
        r=m.identify([[1,.2],[-1,-1]],[[1,0],[0,1]],threshold=.7)
        self.assertEqual(r['open_set'],[0,None]);self.assertEqual(r['closed_set'].tolist(),[0,0])
    def test_equal_threshold_accepts_and_ties_are_not_split(self):
        r=m.operating_curve([.5,.5],[True,False]);self.assertEqual(len(r['points']),2)
        self.assertEqual((r['points'][1]['miss'],r['points'][1]['false_alarm']),(0,1))
        self.assertEqual(r['eer']['rate'],.5);self.assertFalse(r['eer']['attainable']);self.assertEqual(r['eer']['mix'],.5)
    def test_eer_and_cost_choose_different_points(self):
        r=m.demo()['curve'];self.assertEqual(r['eer']['rate'],.25);self.assertTrue(r['eer']['attainable'])
        self.assertEqual(r['points'][r['min_dcf_index']]['threshold'],.9);self.assertAlmostEqual(r['min_dcf'],.75)
    def test_prior_is_not_empirical_target_fraction(self):
        a=m.demo()['curve'];b=m.demo()['balanced_curve'];self.assertNotEqual(a['min_dcf_index'],b['min_dcf_index'])
        self.assertEqual([(x['miss'],x['false_alarm']) for x in a['points']],[(x['miss'],x['false_alarm']) for x in b['points']])
    def test_perfect_and_inverted_ranking(self):
        self.assertEqual(m.operating_curve([1,0],[True,False])['eer']['rate'],0)
        self.assertEqual(m.operating_curve([0,1],[True,False])['eer']['rate'],1)
    def test_gaussian_shared_identity_score_by_hand(self):
        self.assertAlmostEqual(m.gaussian_llr([1],[1],[[1]],[[1]]),.5*np.log(4/3)+1/6)
        self.assertAlmostEqual(m.gaussian_llr([1],[-1],[[1]],[[1]]),.5*np.log(4/3)-.5)
    def test_gaussian_score_coordinate_transform(self):
        a=m.gaussian_llr([.2,-.4],[.1,.7],[[1,.2],[.2,2]],[[2,.1],[.1,1]])
        b=m.gaussian_llr([.4,-.8],[.2,1.4],[[4,.8],[.8,8]],[[8,.4],[.4,4]])
        self.assertAlmostEqual(a,b,places=13)
    def test_invalid_input_and_empty_class(self):
        for x in [[],[[1j]],[[float('nan')]],[[True]]]:
            with self.assertRaises(ValueError):m.pooling(x)
        for y in [[True,True],[0,1]]:
            with self.assertRaises(ValueError):m.operating_curve([0,1],y)
        with self.assertRaises(ValueError):m.operating_curve([1,0],[True,False],prior=1e-320,miss_cost=1e-320)
        with self.assertRaises(ValueError):m.gaussian_llr([1],[1],[[0]],[[1]])
        with self.assertRaises(ValueError):m.gaussian_llr([20],[20],[[1e-320]],[[1e-320]])
        with self.assertRaises(ValueError):m.identify([[1]],[[1]],threshold=True)


if __name__=='__main__':unittest.main()
