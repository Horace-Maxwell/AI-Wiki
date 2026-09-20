"""Independent gradients, analytical limits, counterexamples and input boundaries."""
import unittest
import numpy as np
import reward as rw
import rlhf as rh
import direct as dp
import constitution as co
import aifeedback as ai


def finite_gradient(fn, x, step=1e-6):
    g=np.zeros_like(x)
    for i in range(len(x)):
        plus=x.copy();minus=x.copy();plus[i]+=step;minus[i]-=step
        g[i]=(fn(plus)-fn(minus))/(2*step)
    return g


class Reward(unittest.TestCase):
    def test_gradient(self):
        s=np.array([.4,-.3,.1]);y=np.array([.8,.7,.9])
        np.testing.assert_allclose(rw.pair_loss_grad(s,rw.PAIRS,y)[1],finite_gradient(lambda x:rw.pair_loss_grad(x,rw.PAIRS,y)[0],s),atol=2e-10)
    def test_known_log_odds(self):
        s=rw.fit_scores(rw.PAIRS,np.array([.8,.8,16/17]))
        np.testing.assert_allclose(s,[np.log(4),0,-np.log(4)],atol=1e-12)
    def test_shift_invariance(self):
        s=np.array([.4,-.3,.1]);y=np.array([.8,.7,.9])
        a,g=rw.pair_loss_grad(s,rw.PAIRS,y);b,h=rw.pair_loss_grad(s+50,rw.PAIRS,y)
        self.assertAlmostEqual(a,b);np.testing.assert_allclose(g,h,atol=1e-14)
    def test_cycle_cannot_all_win(self):
        p=np.array([[0,1],[1,2],[2,0]]);s=rw.fit_scores(p,np.full(3,.8))
        np.testing.assert_array_equal(s,np.zeros(3));self.assertAlmostEqual(rw.pair_loss_grad(s,p,np.full(3,.8))[0],np.log(2))
    def test_unseen_response_unidentified(self):
        r=rw.demo();self.assertEqual(*r['unseen_losses']);self.assertGreater(r['unseen_probability'][1]-r['unseen_probability'][0],.9)
    def test_proxy_overoptimization(self):
        r=rw.demo()['optimization'];self.assertTrue(all(a['proxy']<b['proxy'] for a,b in zip(r,r[1:])));self.assertLess(r[-1]['gold'],-.98);self.assertGreater(r[1]['gold'],r[0]['gold'])
    def test_invalid_and_extreme(self):
        for target in [np.array([2.,.5,.5]),np.array([np.nan,.5,.5])]:
            with self.assertRaises(ValueError):rw.pair_loss_grad(np.zeros(3),rw.PAIRS,target)
        loss,g=rw.pair_loss_grad(np.array([1000.,-1000.,0.]),rw.PAIRS,np.array([0.,1.,.5]));self.assertTrue(np.isfinite(loss));self.assertTrue(np.isfinite(g).all())


class RLHF(unittest.TestCase):
    def test_gradient(self):
        q=np.array([.6,.3,.1]);r=np.array([1.,0.,-1.]);s=np.array([.1,-.3,.7])
        np.testing.assert_allclose(rh.objective_grad(s,q,r,.7)[1],finite_gradient(lambda x:rh.objective_grad(x,q,r,.7)[0],s),atol=2e-10)
    def test_oracle_known_fraction(self):
        q=np.array([.6,.3,.1]);r=np.array([np.log(4),0,-np.log(4)])
        np.testing.assert_allclose(rh.policy_for_reward(q,r,1),np.array([96,12,1])/109)
    def test_oracle_stationary(self):
        q=np.array([.6,.3,.1]);r=np.array([1.,0.,-1.]);p=rh.policy_for_reward(q,r,.7)
        np.testing.assert_allclose(rh.objective_grad(np.log(p),q,r,.7)[1],0,atol=2e-15)
    def test_objective_gap_is_kl(self):
        q=np.array([.6,.3,.1]);r=np.array([1.,0.,-1.]);b=.7;p=np.array([.2,.5,.3]);star=rh.policy_for_reward(q,r,b)
        optimum=rh.objective_grad(np.log(star),q,r,b)[0];value=rh.objective_grad(np.log(p),q,r,b)[0]
        self.assertAlmostEqual(optimum-value,b*float(p@np.log(p/star)),places=13)
    def test_training_and_finite_step_gap(self):
        results=rh.demo()['results'];self.assertLess(results[0]['max_error'],1e-12);self.assertLess(results[1]['max_error'],1e-6)
        self.assertGreater(results[2]['max_error'],1e-4);self.assertLess(results[2]['max_error'],1e-3)
        for r in results:self.assertTrue(all(b[1]>=a[1]-1e-14 for a,b in zip(r['trace'],r['trace'][1:])))
    def test_reward_shift(self):
        q=np.array([.6,.3,.1]);r=np.array([1.,0.,-1.]);np.testing.assert_allclose(rh.policy_for_reward(q,r,1),rh.policy_for_reward(q,r+500,1),atol=1e-14)
    def test_reference_and_beta_domain(self):
        for q,b in [(np.array([1.,0.,0.]),1),(np.array([.6,.3,.1]),0),(np.array([.6,.3,.1]),float('nan'))]:
            with self.assertRaises(ValueError):rh.policy_for_reward(q,np.zeros(3),b)


class Direct(unittest.TestCase):
    def test_gradient(self):
        q=np.array([.5,.3,.2]);s=np.array([.4,-.2,.1]);y=np.array([.8,.7,.9])
        np.testing.assert_allclose(dp.dpo_loss_grad(s,q,.7,dp.PAIRS,y)[1],finite_gradient(lambda x:dp.dpo_loss_grad(x,q,.7,dp.PAIRS,y)[0],s),atol=1e-10)
    def test_normalization_cancels(self):
        q=np.array([.5,.3,.2]);s=np.array([.4,-.2,.1]);y=np.array([.8,.7,.9]);p=dp.softmax(s)
        self.assertAlmostEqual(dp.dpo_loss_grad(s,q,.7,dp.PAIRS,y)[0],dp.pair_loss_grad(.7*np.log(p/q),dp.PAIRS,y)[0])
    def test_exact_optimum(self):
        self.assertLess(dp.demo()['max_error'],1e-12)
    def test_preference_recovery(self):
        r=dp.demo();np.testing.assert_allclose(r['targets'],r['recovered_preferences'],atol=1e-13)
    def test_unobserved_mass_can_move(self):
        r=dp.demo();self.assertEqual(r['unseen_raw_logit_change'],0);self.assertLess(r['unseen_probability_after'],r['unseen_probability_before'])
    def test_logit_shift(self):
        q=np.array([.5,.3,.2]);s=np.array([.4,-.2,.1]);y=np.array([.8,.7,.9]);a,g=dp.dpo_loss_grad(s,q,.7,dp.PAIRS,y);b,h=dp.dpo_loss_grad(s+50,q,.7,dp.PAIRS,y)
        self.assertAlmostEqual(a,b);np.testing.assert_allclose(g,h,atol=1e-14)
    def test_invalid_support(self):
        with self.assertRaises(ValueError):dp.dpo_loss_grad(np.zeros(3),np.array([.5,.5,0]),.7,dp.PAIRS,np.full(3,.5))


class Constitution(unittest.TestCase):
    def test_revision_trace(self):
        self.assertEqual(co.revise(0),(2,[0,1,2,2]));self.assertEqual(co.revise(3)[0],2)
    def test_missing_principle(self):
        self.assertEqual(co.revise(0,('brevity','helpfulness'))[0],0);self.assertEqual(co.revise(3,('accuracy','brevity'))[0],3)
    def test_supervised_distribution(self):
        p,target=co.sft_fit(np.array([0,0,12,0]));np.testing.assert_allclose(target,[1/16,1/16,13/16,1/16]);np.testing.assert_allclose(p,target,atol=1e-12)
    def test_sft_gradient(self):
        target=np.array([1,1,13,1])/16;s=np.array([.2,-.5,.7,-.2])
        f=lambda x:float(np.logaddexp.reduce(x)-target@x)
        np.testing.assert_allclose(co.softmax(s)-target,finite_gradient(f,s),atol=2e-10)
    def test_principle_mixture_is_not_mean_score(self):
        r=co.demo();self.assertGreater(r['mixture_vs_mean_max_difference'],.06);self.assertGreater(r['prefer_wrong_if_brevity_only'],.88)
    def test_pipeline_and_fit_stationarity(self):
        r=co.demo();self.assertEqual(r['revision_counts'],[0,0,12,0]);self.assertGreater(r['policy'][2],r['reference'][2]);_,g=co.pair_loss_grad(np.array(r['reward']),np.array(r['pairs']),np.array(r['principle_labels']));self.assertLess(np.linalg.norm(g),1e-12)
    def test_invalid_and_empty_counts(self):
        with self.assertRaises(ValueError):co.revise(4)
        with self.assertRaises(ValueError):co.revise(0,('unknown',))
        with self.assertRaises(ValueError):co.sft_fit(np.zeros(4))


class AIFeedback(unittest.TestCase):
    def test_swap_complement(self):
        for a,b in [(1.,.4),(.4,1.),(1.,1.)]:self.assertAlmostEqual(ai.symmetrized(a,b)+ai.symmetrized(b,a),1)
    def test_tie_order_bias(self):
        self.assertGreater(ai.ordered_preference(1,1),.7);self.assertEqual(ai.symmetrized(1,1),.5)
    def test_zero_bias(self):
        self.assertAlmostEqual(ai.symmetrized(1,.4,0),float(ai.sigmoid(.6)))
    def test_style_bias_survives(self):
        r=ai.demo();self.assertEqual(r['strict_agreements'],1);self.assertLess(r['balanced'][1],.5);self.assertGreater(r['utility'][1],r['utility'][2])
    def test_direct_uniform_and_limits(self):
        self.assertAlmostEqual(ai.direct_reward(np.zeros(10)),0)
        low=np.full(10,-1000.);low[0]=0;high=low[::-1]
        self.assertEqual(ai.direct_reward(low),-1);self.assertEqual(ai.direct_reward(high),1)
    def test_distilled_preferences(self):
        r=ai.demo();np.testing.assert_allclose(ai.preferences(np.array(r['learned_reward']),ai.PAIRS),r['balanced'],atol=1e-12)
    def test_direct_invalid(self):
        with self.assertRaises(ValueError):ai.direct_reward(np.zeros(9))
        with self.assertRaises(ValueError):ai.direct_reward(np.full(10,np.nan))


if __name__=='__main__':unittest.main()
