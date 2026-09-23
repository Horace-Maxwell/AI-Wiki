"""Independent arithmetic, feedback isolation and boundaries for five original programs."""
import math
import random
import statistics
import unittest
from fractions import Fraction
import numpy as np
import exploration
import bandits
import ucb
import thompson
import contextual


class Exploration(unittest.TestCase):
    def test_uniform_tie_distribution(self):
        self.assertEqual(exploration.action_probabilities([2, 2], .7), [.5, .5])

    def test_exploration_can_pick_greedy(self):
        np.testing.assert_allclose(exploration.action_probabilities([0, 1], .2), [.1, .9])

    def test_multiple_maximizers_split_exploitation(self):
        np.testing.assert_allclose(exploration.action_probabilities([.2, .5, .5], .3), [.1, .45, .45])

    def test_endpoints(self):
        self.assertEqual(exploration.action_probabilities([0, 1], 0), [0, 1])
        self.assertEqual(exploration.action_probabilities([0, 1], 1), [.5, .5])

    def test_domains(self):
        for q,e in [([], .1), ([math.nan], .1), ([1], -1), ([1], 2), ([1], True)]:
            with self.assertRaises(ValueError): exploration.action_probabilities(q,e)
        for t in [0, -1, True, 1.5]:
            with self.assertRaises(ValueError): exploration.schedule('slow', t)
        with self.assertRaises(ValueError): exploration.run('missing')

    def test_counts_and_evaluator_identity(self):
        r=exploration.run('constant',steps=50,seed=7)
        self.assertEqual(sum(r['counts']),50);self.assertTrue(all(n>=1 for n in r['counts']))
        self.assertAlmostEqual(r['pseudoregret'],sum(n*g for n,g in zip(r['counts'],[.45,.25,0])))

    def test_separate_arm_streams(self):
        a=exploration.Bernoulli([.4,.8],11);b=exploration.Bernoulli([.4,.8],11)
        expected=[b.pull(0) for _ in range(10)];actual=[]
        for _ in range(10):a.pull(1);actual.append(a.pull(0))
        self.assertEqual(actual,expected)

    def test_schedule_rates(self):
        self.assertEqual(exploration.schedule('slow',100),.1)
        self.assertEqual(exploration.schedule('fast',100),.0001)
        self.assertLess(sum(exploration.schedule('fast',t) for t in range(4,10000)),1/3)

    def test_constant_floor_is_not_total_loss(self):
        means=[.25,.45,.7];best=max(means);floor=.1/3*sum(best-x for x in means)
        for q in [[0,0,1],[1,0,0],[0,1,1]]:
            loss=sum(p*(best-m) for p,m in zip(exploration.action_probabilities(q,.1),means))
            self.assertGreaterEqual(loss+1e-15,floor)

    def test_demo_lock_and_standard_error(self):
        r=exploration.demo();self.assertEqual(set(r['lock']['actions']),{0})
        self.assertEqual(r['lock']['counts'],[21,1]);self.assertEqual(r['lock']['estimates'],[.4,0])
        samples=[exploration.run('slow',seed=s)['pseudoregret'] for s in range(30)]
        expected=math.sqrt(sum((v-statistics.mean(samples))**2 for v in samples)/(29*30))
        self.assertAlmostEqual(r['comparisons']['slow']['pseudoregret']['se'],expected)


class Bandits(unittest.TestCase):
    def test_incremental_means_match_grouped_values(self):
        a=bandits.RunningMeans(3);seq=[(0,1),(1,0),(0,0),(2,.4),(0,.2)]
        for arm,r in seq:a.observe(arm,r)
        np.testing.assert_allclose(a.values,[.4,0,.4]);self.assertEqual(a.counts,[3,1,1])

    def test_unseen_zero_is_not_observation(self):
        a=bandits.RunningMeans(2);a.observe(0,1)
        self.assertEqual(a.counts,[1,0]);self.assertEqual(a.values,[1,0])

    def test_feedback_rejection_is_atomic(self):
        a=bandits.RunningMeans(2)
        for arm,r in [(2,1),(-1,1),(True,1),(0,math.nan),(0,1.1),(0,-.1)]:
            with self.assertRaises(ValueError):a.observe(arm,r)
        self.assertEqual(a.counts,[0,0])

    def test_exact_gap_decomposition(self):
        r=bandits.audit([0,1,2,2,0,2],[1,0,1,1,0,1],[.25,.45,.7])
        self.assertEqual(r['counts'],[2,1,3]);self.assertAlmostEqual(r['pseudoregret'],float(Fraction(23,20)))
        self.assertAlmostEqual(r['observed_shortfall'],.2);self.assertAlmostEqual(r['reward_noise'],.95)

    def test_reward_noise_identity(self):
        for seed in range(8):
            rng=random.Random(seed);actions=[rng.randrange(3) for _ in range(20)];rewards=[rng.randrange(2) for _ in actions]
            r=bandits.audit(actions,rewards,[.1,.4,.8])
            self.assertAlmostEqual(r['observed_shortfall'],r['pseudoregret']-r['reward_noise'])

    def test_lucky_observed_shortfall_can_be_negative(self):
        r=bandits.audit([1]*3,[1]*3,[.3,.7]);self.assertAlmostEqual(r['observed_shortfall'],-.9)
        self.assertEqual(r['pseudoregret'],0)

    def test_audit_empty_and_invalid(self):
        self.assertEqual(bandits.audit([],[],[.5])['reward'],0)
        for args in [([0],[],[.2]),([1],[1],[.2]),([0],[2],[.2]),([],[],[])]:
            with self.assertRaises(ValueError):bandits.audit(*args)

    def test_environment_endpoints(self):
        a=bandits.Bernoulli([0,1],3)
        self.assertEqual([a.pull(0) for _ in range(20)],[0]*20)
        self.assertEqual([a.pull(1) for _ in range(20)],[1]*20)

    def test_summary_rejects_single_run(self):
        with self.assertRaises(ValueError):bandits.summary([1])
        np.testing.assert_allclose(list(bandits.summary([1,3]).values()),[2,1])

    def test_fixed_allocation_pseudoregret_has_zero_run_variance(self):
        r=bandits.demo();self.assertAlmostEqual(r['pseudoregret']['mean'],140)
        self.assertEqual(r['pseudoregret']['se'],0);self.assertGreater(r['observed_shortfall']['se'],0)


class UCB(unittest.TestCase):
    def test_initialization_without_infinity_serialization(self):
        a=ucb.UCB1(3)
        with self.assertRaises(ValueError):a.scores()
        for expected in range(3):self.assertEqual(a.select(),expected);a.observe(expected,0)
        self.assertTrue(all(math.isfinite(v) for v in a.scores()))

    def test_clock_counts_completed_pulls(self):
        a=ucb.UCB1(2);a.observe(0,1);a.observe(1,0)
        np.testing.assert_allclose(a.scores(),[1+math.sqrt(2*math.log(2)),math.sqrt(2*math.log(2))])

    def test_rare_arm_can_have_larger_index(self):
        a=ucb.UCB1(2);a.counts=[90,10];a.values=[.55,.4]
        self.assertEqual(a.select(),1)

    def test_exact_tie_uses_first_index(self):
        a=ucb.UCB1(2);a.observe(0,1);a.observe(1,1);self.assertEqual(a.select(),0)

    def test_bound_has_inverse_gap(self):
        for gap in [.1,.2,.5]:
            expected=8*math.log(100)/gap+(1+math.pi**2/3)*gap
            self.assertAlmostEqual(ucb.regret_bound([.8-gap,.8],100),expected)

    def test_bound_equal_means_and_one_arm(self):
        self.assertEqual(ucb.regret_bound([.4,.4],20),0)
        self.assertEqual(ucb.regret_bound([.4],20),0)

    def test_domains(self):
        for means,t in [([-.1,.7],20),([0,.7],1),([0,.7],True),([],20)]:
            with self.assertRaises(ValueError):ucb.regret_bound(means,t)
        a=ucb.UCB1(2)
        with self.assertRaises(ValueError):a.observe(0,2)
        self.assertEqual(a.counts,[0,0])

    def test_trace_is_before_observation(self):
        r=ucb.run(9,20)
        for row in r['early']:self.assertEqual(sum(row['counts']),row['completed'])
        self.assertEqual(r['early'][3]['counts'],[1,1,1])

    def test_gap_counts_equal_loss(self):
        r=ucb.run(8,100);self.assertEqual(sum(r['counts']),100)
        self.assertAlmostEqual(r['pseudoregret'],.45*r['counts'][0]+.25*r['counts'][1])

    def test_single_arm_score_and_seed_reproducibility(self):
        a=ucb.UCB1(1);a.observe(0,.6);self.assertEqual(a.scores(),[.6]);self.assertEqual(a.select(),0)
        self.assertEqual(ucb.run(8,30),ucb.run(8,30))


class Thompson(unittest.TestCase):
    def test_selected_only_posterior_update(self):
        a=thompson.BetaAgent(2,1);a.observe(1,1);a.observe(1,0)
        self.assertEqual(a.alpha,[1,2]);self.assertEqual(a.beta,[1,2])

    def test_beta_moments(self):
        a=thompson.BetaAgent(1,1,prior=(2,3));m=a.moments()[0]
        self.assertAlmostEqual(m['mean'],.4);self.assertAlmostEqual(m['variance'],.04)

    def test_same_mean_different_uncertainty(self):
        a=thompson.BetaAgent(2,1);a.alpha=[1,10];a.beta=[1,10];m=a.moments()
        self.assertEqual(m[0]['mean'],m[1]['mean']);self.assertGreater(m[0]['variance'],m[1]['variance'])

    def test_binary_reward_required(self):
        a=thompson.BetaAgent(2,1)
        for arm,r in [(0,.2),(0,-1),(0,2),(2,1),(True,1),(0,math.nan)]:
            with self.assertRaises(ValueError):a.observe(arm,r)
        self.assertEqual(a.alpha,[1,1]);self.assertEqual(a.beta,[1,1])

    def test_prior_validation(self):
        for prior in [(0,1),(1,0),(-1,1),(1,math.inf),(True,1),(1,)]:
            with self.assertRaises(ValueError):thompson.BetaAgent(2,1,prior)

    def test_probability_matching_exact_integral(self):
        # Beta(2,1) has density 2*x; independent uniform competitor has CDF x.
        exact=Fraction(2,3);a=thompson.BetaAgent(2,51);a.observe(0,1)
        frequency=sum(a.select()==0 for _ in range(20000))/20000
        self.assertLess(abs(frequency-float(exact)),.02)

    def test_greedy_mean_is_different_rule(self):
        a=thompson.BetaAgent(2,1);a.observe(0,1)
        self.assertEqual({a.select('mean') for _ in range(20)},{0})
        self.assertEqual({a.select() for _ in range(200)},{0,1})

    def test_posterior_draw_does_not_update(self):
        a=thompson.BetaAgent(2,1)
        for _ in range(20):a.select()
        self.assertEqual(a.alpha,[1,1]);self.assertEqual(a.beta,[1,1])

    def test_counts_match_total_pseudocounts(self):
        r=thompson.run(4,steps=100)
        self.assertEqual(sum(r['counts']),100)
        np.testing.assert_allclose(np.array(r['alpha'])+r['beta'],np.array(r['counts'])+2)

    def test_reward_rng_is_independent_of_agent_rng(self):
        e=thompson.Bernoulli([.3],19);f=thompson.Bernoulli([.3],19);a=thompson.BetaAgent(1,91)
        for _ in range(20):a.select();self.assertEqual(e.pull(0),f.pull(0))


class Contextual(unittest.TestCase):
    def test_ridge_update_against_hand_inverse(self):
        a=contextual.LinUCB(2,2);x=[[1,2],[1,2]];a.observe(0,x,1)
        np.testing.assert_allclose(a.A[0],[[2,2],[2,5]]);np.testing.assert_allclose(a.b[0],[1,2])
        self.assertAlmostEqual(a.scores(x,False)[0],5/6)
        self.assertAlmostEqual(a.scores(x)[0],5/6+math.sqrt(5/6))

    def test_unchosen_arm_unchanged(self):
        a=contextual.LinUCB(2,2);a.observe(0,contextual.features(1),1)
        np.testing.assert_equal(a.A[1],np.eye(2));np.testing.assert_equal(a.b[1],[0,0])

    def test_sequential_statistics_match_batch_ridge(self):
        a=contextual.LinUCB(1,2);X=np.array([[1,2],[2,-1],[.5,.2]]);y=np.array([1,0,.4])
        for x,r in zip(X,y):a.observe(0,[x],float(r))
        theta=np.linalg.solve(np.eye(2)+X.T@X,X.T@y)
        self.assertAlmostEqual(a.scores([[.2,1]],False)[0],float(np.array([.2,1])@theta))

    def test_feature_and_parameter_domains(self):
        for args in [(0,2),(2,0),(2,2,-1),(2,2,1,0)]:
            with self.assertRaises(ValueError):contextual.LinUCB(*args)
        a=contextual.LinUCB(2,2)
        for x in [[[1,2]],[[1,2],[3,math.nan]],[[1],[2]]]:
            with self.assertRaises(ValueError):a.scores(x)

    def test_zero_features_and_exact_ties(self):
        a=contextual.LinUCB(2,2);self.assertEqual(a.scores([[0,0],[0,0]]),[0,0])
        self.assertEqual(a.select([[0,0],[0,0]]),0)

    def test_replay_stops_at_fixed_match_count(self):
        events=[(0,1,0),(0,0,1),(1,0,0),(1,1,0),(0,0,1)]
        self.assertEqual(contextual.replay([0,1],events,2),dict(accepted=2,scanned=4,mean=.5))

    def test_replay_exhaustion_and_invalid_policy(self):
        with self.assertRaises(RuntimeError):contextual.replay([0,1],[(0,1,0)],1)
        for p in [[0],[-1,1],[0.0,1],[True,1]]:
            with self.assertRaises(ValueError):contextual.replay(p,[(0,0,1)],1)

    def test_context_oracle_and_constant_baseline(self):
        table=np.array([[.8,.3],[.2,.9]])
        self.assertAlmostEqual(table.max(axis=1).mean(),.85)
        self.assertAlmostEqual(table.mean(axis=0).max(),.6)
        r=contextual.demo()
        self.assertAlmostEqual(r['best_context_free_value'],table.mean(axis=0).max())
        self.assertAlmostEqual(r['context_oracle_value'],table.max(axis=1).mean())

    def test_nonuniform_match_selection_bias_exact(self):
        context=[Fraction(1,2)]*2;accept=[Fraction(9,10),Fraction(1,10)];rewards=[Fraction(4,5),Fraction(9,10)]
        weighted=sum(p*a*r for p,a,r in zip(context,accept,rewards))/sum(p*a for p,a in zip(context,accept))
        self.assertEqual(weighted,Fraction(81,100));self.assertEqual(sum(p*r for p,r in zip(context,rewards)),Fraction(17,20))

    def test_counts_and_independent_uniform_log(self):
        r=contextual.train(200,5);self.assertEqual(sum(map(sum,r['counts'])),200)
        self.assertTrue(set(r['policy'])<={0,1})
        rows=list(contextual.logged_events(100,33));self.assertEqual(rows,list(contextual.logged_events(100,33)))
        self.assertEqual(len(rows),100);self.assertTrue(all(len(row)==3 for row in rows))


if __name__=='__main__':unittest.main()
