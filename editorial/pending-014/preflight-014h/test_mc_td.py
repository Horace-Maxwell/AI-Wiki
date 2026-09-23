"""Independent arithmetic and boundary checks; imports later bind actual MDX."""
import math
import random
import unittest
from fractions import Fraction
import monte_carlo
import td_prediction
import sarsa
import n_step
import traces
import td_lambda


def close(case,actual,expected):
    case.assertEqual(len(actual),len(expected))
    for a,b in zip(actual,expected):case.assertAlmostEqual(a,float(b),places=11)


def invalid_sequences(case,call):
    for states,rewards,values,done in [([0,2],[],[0,0,0],True),([0,1],[1],[0,0,0],True),([0,2],[1],[0,0,0],False),([0,2,1],[1,1],[0,0,0],False),([0,3],[1],[0,0,0],True),([0,2],[math.nan],[0,0,0],True),([0,2],[1],[0,0,1],True),([False,2],[1],[0,0,0],True)]:
        with case.assertRaises(ValueError):call(states,rewards,values,done)


def weighted_returns(states,rewards,values,gamma,lam):
    # Independent exact Fraction enumeration of the finite n-step mixture.
    g=Fraction(gamma);l=Fraction(lam);out=[]
    for t in range(len(rewards)):
        remaining=len(rewards)-t;total=Fraction(0)
        for n in range(1,remaining+1):
            target=sum(g**k*Fraction(rewards[t+k]) for k in range(n))
            if n<remaining:target+=g**n*Fraction(values[states[t+n]])
            weight=l**(n-1) if n==remaining else (1-l)*l**(n-1)
            total+=weight*target
        out.append(float(total))
    return out


class MonteCarlo(unittest.TestCase):
    def test_discounted_sum(self):
        for gamma in [0,.5,.9,1]:
            r=[1,-2,3,4];close(self,monte_carlo.returns(r,gamma),[sum(gamma**k*x for k,x in enumerate(r[t:])) for t in range(4)])

    def test_first_means_first_in_time(self):
        path=([0,1,0,2],[0,1.6,2]);r=monte_carlo.estimate([path])
        close(self,r['values'],[3.06,3.4,0]);self.assertEqual(r['counts'],[1,1,0])

    def test_every_visit_counts_repeats(self):
        r=monte_carlo.estimate([([0,1,0,2],[0,1.6,2])],mode='every')
        close(self,r['values'],[2.53,3.4,0]);self.assertEqual(r['counts'],[2,1,0])

    def test_seen_set_resets_per_episode(self):
        r=monte_carlo.estimate([([0,2],[2]),([0,2],[4])])
        close(self,r['values'],[3,0,0]);self.assertEqual(r['counts'],[2,0,0])

    def test_no_samples_report_zero_counts(self):
        self.assertEqual(monte_carlo.estimate([])['counts'],[0,0,0])

    def test_incomplete_episode_is_rejected(self):
        with self.assertRaises(RuntimeError):monte_carlo.sample_episode(monte_carlo.Arcade(0),max_steps=1)
        with self.assertRaises(ValueError):monte_carlo.estimate([([0,1],[0])])

    def test_sampled_estimates_and_independent_stream(self):
        r=monte_carlo.demo()
        for row in r['trained'].values():
            self.assertGreaterEqual(row['counts'][0],5000)
            for x,y in zip(row['values'],[360/79,400/79,0]):self.assertLess(abs(x-y),.15)
        self.assertLess(abs(r['heldout_entry_mean']-360/79),.2)
        self.assertEqual(monte_carlo.sample_episode(monte_carlo.Arcade(31)),monte_carlo.sample_episode(monte_carlo.Arcade(31)))

    def test_bad_parameters(self):
        for g in [-.1,1.1,math.nan,True]:
            with self.assertRaises(ValueError):monte_carlo.returns([1],g)
        with self.assertRaises(ValueError):monte_carlo.estimate([],mode='last')
        with self.assertRaises(ValueError):monte_carlo.sample_episode(monte_carlo.Arcade(0),policy=[1])


class TDPrediction(unittest.TestCase):
    def test_two_episode_propagation(self):
        a=td_prediction.replay([0,1,2],[0,4],[0,0,0]);b=td_prediction.replay([0,1,2],[0,4],a['values'])
        close(self,a['values'],[0,2,0]);close(self,b['values'],[.9,3,0])

    def test_target_uses_pre_update_values(self):
        v,row=td_prediction.step([2,0,0],0,1,0,False,alpha=.5)
        self.assertAlmostEqual(row['target'],2.8);self.assertAlmostEqual(row['delta'],.8);close(self,v,[2.4,0,0])

    def test_cutoff_bootstraps_terminal_does_not(self):
        _,a=td_prediction.step([0,4,0],0,0,1,False);_,b=td_prediction.step([0,4,0],0,0,2,True)
        self.assertEqual((a['target'],b['target']),(3.6,0))

    def test_terminal_reward_retained(self):
        v,row=td_prediction.step([1,2,0],1,-3,2,True,alpha=1)
        self.assertEqual(v,[1,-3,0]);self.assertEqual(row['target'],-3)

    def test_zero_discount_and_step_size(self):
        v,row=td_prediction.step([2,5,0],0,1,1,False,gamma=0,alpha=0)
        self.assertEqual(v,[2,5,0]);self.assertEqual(row['target'],1)

    def test_learning_fixed_policy_and_counts(self):
        r=td_prediction.train();self.assertGreater(r['counts'][0],5000);self.assertEqual(r['counts'][2],0)
        for x,y in zip(r['values'],[360/79,400/79,0]):self.assertLess(abs(x-y),.2)
        self.assertEqual(td_prediction.train(15),td_prediction.train(15))

    def test_invalid_sequences(self):
        invalid_sequences(self,lambda s,r,v,d:td_prediction.replay(s,r,v,terminated=d))

    def test_no_input_mutation_and_bad_rates(self):
        initial=[1,2,0];td_prediction.replay([0,1,2],[0,4],initial);self.assertEqual(initial,[1,2,0])
        for a in [math.nan,-1,2]:
            with self.assertRaises(ValueError):td_prediction.step(initial,0,0,1,False,alpha=a)


class Sarsa(unittest.TestCase):
    def test_sampled_action_not_max(self):
        q=[[2.,5.],[4.,1.],[0.,0.]];out,row=sarsa.step(q,0,1,0,1,1,False)
        self.assertEqual(row['target'],.9);self.assertAlmostEqual(out[0][1],2.95)
        self.assertEqual(q,[[2,5],[4,1],[0,0]])

    def test_terminal_requires_no_action(self):
        q=[[0,0],[4,1],[0,0]];out,row=sarsa.step(q,0,1,3,2,None,True)
        self.assertEqual(row['target'],3);self.assertEqual(out[0][1],1.5)
        with self.assertRaises(ValueError):sarsa.step(q,0,1,3,2,0,True)
        with self.assertRaises(ValueError):sarsa.step(q,0,1,3,1,None,False)

    def test_random_ties_and_exploration(self):
        rng=random.Random(5);q=[[1,1],[4,1],[0,0]]
        self.assertEqual({sarsa.choose(q,0,0,rng) for _ in range(50)},{0,1})
        self.assertEqual({sarsa.choose(q,1,0,rng) for _ in range(50)},{0})
        count=sum(sarsa.choose(q,1,.2,rng)==1 for _ in range(10000));self.assertTrue(850<count<1150)

    def test_actual_training_counts(self):
        r=sarsa.train();self.assertEqual(r['greedy'],[1,1]);self.assertEqual(r['cutoffs'],0)
        self.assertTrue(all(n>0 for row in r['counts'][:2] for n in row));close(self,[r['q'][0][0],r['q'][1][0]],[2,4])

    def test_carried_action_reused(self):
        # A chooser that alternates actions exposes accidental resampling at the next step.
        from unittest.mock import patch
        calls=[]
        def choice(q,s,epsilon,rng):calls.append(s);return 1 if s==0 else 0
        with patch.object(sarsa,'choose',side_effect=choice):r=sarsa.train(1)
        self.assertEqual(calls,[0,1]);self.assertEqual(r['counts'],[[0,1],[1,0],[0,0]])

    def test_cutoffs_reported_and_seed_reproducible(self):
        self.assertEqual(sarsa.train(20,seed=17),sarsa.train(20,seed=17))
        r=sarsa.train(20,max_steps=1);self.assertGreater(r['cutoffs'],0);self.assertEqual(sum(map(sum,r['counts'])),20)

    def test_fixed_epsilon_oracle_satisfies_bellman(self):
        v=sarsa.demo()['fixed_behavior_reference'];g=.9;p=.1
        self.assertAlmostEqual(v[0],2*p+(1-p)*g*v[1])
        self.assertAlmostEqual(v[1],4*p+(1-p)*(1.6+.4*g*(v[0]+v[1])))
        self.assertLess(v[0],360/79)

    def test_validation(self):
        for q in [[],[[0,0]]*2,[[0,0],[0,0],[1,0]],[[math.nan,0],[0,0],[0,0]]]:
            with self.assertRaises(ValueError):sarsa.choose(q,0,.1,random.Random(0))
        for eps in [-.1,1.1,math.inf]:
            with self.assertRaises(ValueError):sarsa.train(1,epsilon=eps)


class NStep(unittest.TestCase):
    def test_fixed_targets_by_hand(self):
        s=[0,1,0,2];r=[0,1.6,2];v=[1,2,0]
        for n,want in [(1,[1.8,2.5,2]),(2,[2.25,3.4,2]),(3,[3.06,3.4,2]),(10,[3.06,3.4,2])]:
            close(self,[n_step.target(s,r,v,t,n) for t in range(3)],want)

    def test_updates_wait_and_flush_once(self):
        for n in [1,2,3,10]:
            rows=n_step.learn_episode([0,1,0,2],[0,1.6,2],[1,2,0],n)['trace']
            self.assertEqual([x['time'] for x in rows],[0,1,2])
            self.assertEqual([x['available'] for x in rows],[min(t+n,3) for t in range(3)])

    def test_online_targets_use_current_table(self):
        r=n_step.learn_episode([0,1,0,2],[0,1.6,2],[1,2,0],1)
        close(self,r['values'],[1.7,2.43,0]);self.assertAlmostEqual(r['trace'][1]['target'],2.86)

    def test_multistep_online_by_hand(self):
        close(self,n_step.learn_episode([0,1,0,2],[0,1.6,2],[1,2,0],2)['values'],[1.8125,2.7,0])
        close(self,n_step.learn_episode([0,1,0,2],[0,1.6,2],[1,2,0],3)['values'],[2.015,2.7,0])

    def test_cutoff_keeps_bootstrap_at_window_end(self):
        self.assertEqual(n_step.target([0,1],[0],[0,4,0],0,5,terminated=False),3.6)
        self.assertEqual(n_step.target([0,2],[0],[0,4,0],0,5,terminated=True),0)

    def test_gamma_endpoints(self):
        self.assertEqual(n_step.target([0,1,2],[1,4],[0,7,0],0,2,gamma=0),1)
        self.assertEqual(n_step.target([0,1,2],[1,4],[0,7,0],0,2,gamma=1),5)

    def test_invalid_sequences_and_n(self):
        invalid_sequences(self,lambda s,r,v,d:n_step.target(s,r,v,0,1,terminated=d))
        for n in [0,True,1.5]:
            with self.assertRaises(ValueError):n_step.target([0,2],[1],[0,0,0],0,n)

    def test_no_mutation_and_input_checked_once(self):
        from unittest.mock import patch
        v=[1,2,0]
        with patch.object(n_step,'sequence',wraps=n_step.sequence) as check:n_step.learn_episode([0,1,0,2],[0,1.6,2],v,2)
        self.assertEqual(check.call_count,1);self.assertEqual(v,[1,2,0])


class EligibilityTraces(unittest.TestCase):
    def test_accumulating_convolution(self):
        visits=[0,1,0,0];e=[0,0]
        for t,s in enumerate(visits):
            e=traces.trace_step(e,s)
            close(self,e,[sum(.72**(t-k) for k in range(t+1) if visits[k]==i) for i in range(2)])

    def test_replacing_last_visit(self):
        visits=[0,1,0,0];e=[0,0]
        for t,s in enumerate(visits):
            e=traces.trace_step(e,s,mode='replacing')
            close(self,e,[0 if i not in visits[:t+1] else .72**(t-max(k for k in range(t+1) if visits[k]==i)) for i in range(2)])

    def test_repeated_visit_difference(self):
        r=traces.demo()['results'];close(self,r['accumulating']['history'][-1]['trace'],[1.5184,.72]);close(self,r['replacing']['history'][-1]['trace'],[1,.72])

    def test_actual_td_updates(self):
        r=traces.demo()['results'];close(self,r['accumulating']['values'],[1.93007168,2.534544,0]);close(self,r['replacing']['values'],[1.8548,2.534544,0])

    def test_lambda_zero_matches_sequential_td(self):
        close(self,traces.demo()['lambda_zero']['values'],[1.7,2.43,0])

    def test_trace_resets_on_new_episode(self):
        r=traces.demo()['next_episode'];close(self,r['history'][0]['trace'],[0,1]);close(self,r['values'],[0,2,0])

    def test_undiscounted_trace_counts(self):
        e=[0,0]
        for s in [0,1,0]:e=traces.trace_step(e,s,gamma=1,lam=1)
        self.assertEqual(e,[2,1])

    def test_bad_traces_and_inputs(self):
        for e,s in [([-1,0],0),([math.nan,0],0),([],0),([0,0],2)]:
            with self.assertRaises(ValueError):traces.trace_step(e,s)
        with self.assertRaises(ValueError):traces.learn_episode([0,2],[1],[0,0,0],mode='dutch')
        with self.assertRaises(ValueError):traces.learn_episode([0,1],[1],[0,0,0])


class TDLambda(unittest.TestCase):
    def test_finite_weights_sum_and_endpoints(self):
        for n in [1,2,7]:
            for lam in [0,.1,.8,1]:self.assertAlmostEqual(sum(td_lambda.weights(n,lam)),1)
        self.assertEqual(td_lambda.weights(3,0),[1,0,0]);self.assertEqual(td_lambda.weights(3,1),[0,0,1])

    def test_targets_against_fraction_mixture(self):
        s=[0,1,0,2];r=[0,Fraction(8,5),2];v=[1,2,0]
        for g in [Fraction(0),Fraction(9,10),Fraction(1)]:
            for lam in [Fraction(0),Fraction(1,2),Fraction(4,5),Fraction(1)]:
                want=weighted_returns(s,r,v,g,lam)
                close(self,td_lambda.lambda_targets(s,[float(x) for x in r],v,float(g),float(lam)),want)

    def test_offline_equivalence_with_repeated_states(self):
        rng=random.Random(19)
        for _ in range(30):
            s=[rng.randrange(2) for _ in range(7)]+[2];r=[rng.uniform(-2,2) for _ in range(7)];v=[rng.random(),rng.random(),0]
            for lam in [0,.5,1]:close(self,td_lambda.forward_offline(s,r,v,lam=lam)['values'],td_lambda.backward(s,r,v,lam=lam)['values'])

    def test_offline_and_online_counterexample(self):
        row=td_lambda.demo()['rows'][2]
        self.assertNotAlmostEqual(row['forward']['values'][0],row['online']['values'][0])
        close(self,row['online']['values'],[1.93007168,2.534544,0])

    def test_lambda_zero_is_td0_online(self):
        row=td_lambda.demo()['rows'][0];close(self,row['online']['values'],[1.7,2.43,0]);close(self,row['forward']['values'],[1.9,2.25,0])

    def test_lambda_one_offline_every_visit_increments(self):
        row=td_lambda.demo()['rows'][-1];close(self,row['forward']['targets'],[3.06,3.4,2]);close(self,row['forward']['values'],[2.53,2.7,0])

    def test_no_mutation_and_zero_alpha(self):
        v=[1,2,0]
        for online in [False,True]:self.assertEqual(td_lambda.backward([0,1,0,2],[0,1.6,2],v,alpha=0,online=online)['values'],v)
        self.assertEqual(v,[1,2,0])

    def test_invalid_parameters_and_sequence(self):
        with self.assertRaises(ValueError):td_lambda.weights(0,.5)
        with self.assertRaises(ValueError):td_lambda.lambda_targets([0,1],[1],[0,0,0])
        with self.assertRaises(ValueError):td_lambda.backward([0,2],[1],[0,0,0],online=1)
        for lam in [-.1,1.1,math.nan]:
            with self.assertRaises(ValueError):td_lambda.lambda_targets([0,2],[1],[0,0,0],lam=lam)


if __name__=='__main__':unittest.main()
