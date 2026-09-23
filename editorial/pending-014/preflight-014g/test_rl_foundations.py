"""Independent hand/fraction/trajectory checks; imports bind actual MDX later."""
import itertools
import math
import random
import unittest
from fractions import Fraction
import numpy as np
import interaction
import returns
import values
import evaluation
import policy_iteration
import value_iteration


def rational_value(actions,gamma=Fraction(9,10)):
    # Independent two-equation elimination, with the terminal value fixed to zero.
    g=Fraction(gamma);a,b=actions[:2]
    if a==0:
        v0=Fraction(2)
        v1=Fraction(4) if b==0 else (Fraction(8,5)+Fraction(2,5)*g*v0)/(1-Fraction(2,5)*g)
    elif b==0:
        v1=Fraction(4);v0=g*v1
    else:
        v1=Fraction(8,5)/(1-Fraction(2,5)*g-Fraction(2,5)*g*g);v0=g*v1
    return np.array([float(v0),float(v1),0.0])


def check_model_validation(case,module):
    p,r=module.model()
    for bad in [p[:,:,:2],np.ones((2,2)),np.empty((0,2,0))]:
        with case.assertRaises(ValueError):module.validate(bad,r,.9)
    for val in [math.nan,math.inf,-.1]:
        bad=p.copy();bad[0,0,0]=val
        with case.assertRaises(ValueError):module.validate(bad,r,.9)
    with case.assertRaises(ValueError):module.validate(p,r[:2],.9)
    for g in [-.1,1,math.nan,math.inf]:
        with case.assertRaises(ValueError):module.validate(p,r,g)
    for policy in [[[.5,.5]]*2,[[1,0],[1,0],[0,0]],[[2,-1]]*3,[[math.nan,0]]*3]:
        with case.assertRaises(ValueError):module.policy_model(p,r,policy,.9)
    for actions in [[0,0],[0,0,2],[0.,0.,0.],[True,False,False]]:
        with case.assertRaises(ValueError):module.policy_matrix(actions,p)


class InteractionProblem(unittest.TestCase):
    def test_delayed_reward_by_hand(self):
        env=interaction.Arcade(1)
        a=interaction.rollout(env,[0,0]);b=interaction.rollout(env,[1,0])
        self.assertEqual((a['return_'],a['steps']),(2,1))
        self.assertEqual((b['return_'],b['steps']),(3.6,2))
        self.assertEqual(b['trace'],[[0,1,0.,1],[1,0,4.,2]])

    def test_environment_branches_and_terminal_guard(self):
        class Fixed:
            def __init__(self,u):self.u=u
            def random(self):return self.u
        for u,expected in [(.1,0),(.4,1),(.79,1),(.8,2)]:
            env=interaction.Arcade(1);env.reset();env.step(1);env.rng=Fixed(u)
            self.assertEqual(env.step(1),(expected,1.6,expected==2))
        with self.assertRaises(ValueError):env.step(0)

    def test_discounted_trace_reconstruction(self):
        r=interaction.rollout(interaction.Arcade(17),[1,1])
        expected=math.fsum(.9**i*row[2] for i,row in enumerate(r['trace']))
        self.assertAlmostEqual(r['return_'],expected)
        for left,right in zip(r['trace'],r['trace'][1:]):self.assertEqual(left[3],right[0])

    def test_truncation_is_not_termination(self):
        r=interaction.rollout(interaction.Arcade(3),[1,0],horizon=1)
        self.assertEqual((r['return_'],r['terminated'],r['truncated']),(0,False,True))

    def test_actual_learning_and_separate_evaluation(self):
        r=interaction.demo();self.assertEqual(r['training']['selected'],2)
        self.assertEqual(r['training']['counts'],[200]*3)
        self.assertGreater(r['training']['environment_steps'],600)
        self.assertEqual((r['training']['truncated_episodes'],r['heldout_truncated']),(0,0))
        self.assertAlmostEqual(r['model_reference'][2],float(Fraction(360,79)))
        self.assertLess(abs(r['heldout_seed_mean']-r['model_reference'][2]),.2)

    def test_same_seed_reproducible(self):
        policies=[[0,0],[1,0],[1,1]]
        self.assertEqual(interaction.search(interaction.Arcade(2),policies,10),interaction.search(interaction.Arcade(2),policies,10))

    def test_agent_uses_only_environment_interface(self):
        class InterfaceOnly:
            def reset(self):return 0
            def step(self,action):return 2,float(action),True
        r=interaction.search(InterfaceOnly(),[[0,0],[1,0]],3)
        self.assertEqual((r['means'],r['selected']),([0,1],1))

    def test_invalid_policy_budget_and_discount(self):
        for pi in [[],[0],[0,2],[True,0]]:
            with self.assertRaises(ValueError):interaction.rollout(interaction.Arcade(0),pi)
        for h in [0,1.5,True]:
            with self.assertRaises(ValueError):interaction.rollout(interaction.Arcade(0),[0,0],horizon=h)
        with self.assertRaises(ValueError):interaction.rollout(interaction.Arcade(0),[0,0],gamma=1)
        with self.assertRaises(ValueError):interaction.search(interaction.Arcade(0),[],2)


class RewardsReturns(unittest.TestCase):
    def test_recurrence_equals_independent_power_sum(self):
        for rewards_ in [[],[3],[-1,2,-3,4]]:
            for gamma in [0,.3,.9,1]:
                expected=math.fsum(gamma**i*r for i,r in enumerate(rewards_))+gamma**len(rewards_)*7
                self.assertAlmostEqual(returns.discounted(rewards_,gamma,7),expected)

    def test_discount_changes_preference(self):
        r=returns.demo()['discounts']
        self.assertGreater(r[0]['short'],r[0]['long'])
        self.assertLess(r[2]['short'],r[2]['long'])
        self.assertEqual(r[3]['long'],3)

    def test_episode_constant_shift_is_not_invariant(self):
        r=returns.demo();s=r['shifted_minus_one']
        self.assertEqual(s['short'],1);self.assertAlmostEqual(s['long'],-.28)
        self.assertGreater(s['short'],s['long'])
        self.assertLess(r['scaled_two']['short'],r['scaled_two']['long'])
        self.assertAlmostEqual(r['continuing_shift'],-10)

    def test_potential_telescoping_random_paths(self):
        rng=random.Random(12)
        for length in range(8):
            rewards_=[rng.uniform(-2,2) for _ in range(length)]
            potentials=[rng.uniform(-4,4) for _ in range(length+1)]
            for gamma in [0,.9,1]:
                r=returns.shape(rewards_,potentials,gamma)
                self.assertAlmostEqual(r['shaped']-r['original'],r['boundary'])

    def test_terminal_potential_boundary_matters(self):
        r=returns.demo()
        self.assertAlmostEqual(r['zero_terminal_potential']['shaped'],1.6)
        self.assertAlmostEqual(r['nonzero_terminal_potential']['shaped'],5.65)
        self.assertAlmostEqual(r['nonzero_terminal_potential']['boundary'],2.05)

    def test_cutoff_bootstrap(self):
        r=returns.demo();self.assertEqual(r['cutoff_with_bootstrap'],3.6);self.assertEqual(r['cutoff_without_bootstrap'],0)

    def test_tail_bound_tight_for_constant_rewards(self):
        for g in [0,.5,.9]:
            for h in [0,1,10]:
                self.assertAlmostEqual(returns.tail_bound(2,g,h),2/(1-g)-sum(2*g**i for i in range(h)))
        with self.assertRaises(ValueError):returns.tail_bound(1,1,4)

    def test_invalid_inputs(self):
        for g in [-1,1.1,math.nan]:
            with self.assertRaises(ValueError):returns.discounted([1],g)
        for rewards_ in [[math.inf],[math.nan]]:
            with self.assertRaises(ValueError):returns.discounted(rewards_,.9)
        with self.assertRaises(ValueError):returns.shape([1],[2],.9)
        with self.assertRaises(ValueError):returns.tail_bound(-1,.9,1)
        with self.assertRaises(ValueError):returns.tail_bound(1,.9,True)


class PoliciesValues(unittest.TestCase):
    def test_all_deterministic_policies_fraction_reference(self):
        P,r=values.model()
        for a in itertools.product(range(2),repeat=2):
            for g in [Fraction(0),Fraction(1,2),Fraction(9,10)]:
                v=values.exact_value(P,r,values.policy_matrix([*a,0],P),float(g))
                np.testing.assert_allclose(v,rational_value(a,g),rtol=0,atol=1e-12)

    def test_q_one_step_then_policy(self):
        r=values.demo();v=np.array(r['values']);q=np.array(r['action_values'])
        self.assertAlmostEqual(q[0,0],2);self.assertAlmostEqual(q[0,1],.9*v[1])
        self.assertAlmostEqual(q[1,1],1.6+.36*(v[0]+v[1]))
        np.testing.assert_allclose(r['state_value_from_q'],v,atol=1e-12)

    def test_occupancy_against_trajectory_distribution_sum(self):
        P,r=values.model();pi=np.array([[.5,.5],[.5,.5],[1,0]])
        kernel=np.zeros((3,3))
        for s in range(3):
            for a in range(2):kernel[s]+=pi[s,a]*P[s,a]
        distribution=np.array([1.,0,0]);expected=np.zeros(3)
        for t in range(500):expected+=.1*.9**t*distribution;distribution=distribution@kernel
        actual=values.discounted_occupancy(P,r,pi,[1,0,0],.9)
        np.testing.assert_allclose(actual,expected,atol=1e-13)
        self.assertAlmostEqual(actual.sum(),1)

    def test_occupancy_reconstructs_start_value(self):
        r=values.demo();self.assertAlmostEqual(r['occupancy_start_value'],r['values'][0])
        self.assertGreater(r['discounted_occupancy'][2],0)

    def test_statewise_mix_is_not_whole_policy_mix(self):
        r=values.demo()
        self.assertGreater(abs(r['half_mixture_of_whole_policies'][0]-r['values'][0]),.1)

    def test_action_and_environment_randomness_separate(self):
        P,r=values.model();pi=values.policy_matrix([1,1,0],P)
        kernel,_=values.policy_model(P,r,pi,.9)
        np.testing.assert_array_equal(pi.sum(axis=1),[1,1,1])
        np.testing.assert_allclose(kernel[1],[.4,.4,.2])

    def test_invalid_start_distribution(self):
        P,r=values.model();pi=values.policy_matrix([1,1,0],P)
        for start in [[1,0],[0,0,0],[2,-1,0],[math.nan,0,0]]:
            with self.assertRaises(ValueError):values.discounted_occupancy(P,r,pi,start,.9)

    def test_model_validation(self):check_model_validation(self,values)


class PolicyEvaluation(unittest.TestCase):
    def test_fixed_policy_both_orders_converge(self):
        P,r=evaluation.model();pi=evaluation.policy_matrix([1,1,0],P)
        for mode in ['synchronous','in-place']:
            v,trace=evaluation.iterative_evaluation(P,r,pi,mode=mode)
            np.testing.assert_allclose(v,rational_value([1,1]),rtol=0,atol=1e-9)
            self.assertLessEqual(trace[-1]['error_bound'],1e-9)

    def test_first_sweep_order_difference(self):
        P,r=evaluation.model();pi=evaluation.policy_matrix([1,1,0],P)
        _,sync=evaluation.iterative_evaluation(P,r,pi)
        _,inplace=evaluation.iterative_evaluation(P,r,pi,mode='in-place')
        np.testing.assert_allclose(sync[1]['value'],[0,1.6,0])
        np.testing.assert_allclose(sync[2]['value'],[1.44,2.176,0])
        np.testing.assert_allclose(inplace[2]['value'],[1.44,2.6944,0])

    def test_residual_certificate_at_every_record(self):
        P,r=evaluation.model();pi=evaluation.policy_matrix([1,1,0],P);exact=rational_value([1,1])
        for mode in ['synchronous','in-place']:
            _,trace=evaluation.iterative_evaluation(P,r,pi,mode=mode)
            for row in trace:self.assertLessEqual(np.max(np.abs(np.array(row['value'])-exact)),row['error_bound']+1e-13)

    def test_no_control_step_hidden_in_evaluation(self):
        P,r=evaluation.model();pi=evaluation.policy_matrix([0,0,0],P)
        v,_=evaluation.iterative_evaluation(P,r,pi)
        np.testing.assert_allclose(v,[2,4,0]);self.assertLess(v[0],rational_value([1,1])[0])

    def test_exact_initial_value_requires_no_sweep(self):
        P,r=evaluation.model();pi=evaluation.policy_matrix([0,0,0],P)
        _,trace=evaluation.iterative_evaluation(P,r,pi,initial=[2,4,0])
        self.assertEqual(len(trace),1)

    def test_tight_one_state_bound(self):
        P=np.ones((1,1,1));r=np.ones((1,1));pi=np.ones((1,1))
        _,trace=evaluation.iterative_evaluation(P,r,pi,gamma=.5,tolerance=1e-7)
        for row in trace:self.assertAlmostEqual(2-row['value'][0],row['error_bound'])

    def test_budget_exhaustion_not_success(self):
        P,r=evaluation.model();pi=evaluation.policy_matrix([1,1,0],P)
        with self.assertRaises(RuntimeError):evaluation.iterative_evaluation(P,r,pi,max_sweeps=1)

    def test_invalid_solver_options(self):
        P,r=evaluation.model();pi=evaluation.policy_matrix([1,1,0],P)
        for kwargs in [dict(tolerance=0),dict(tolerance=math.nan),dict(max_sweeps=True),dict(mode='other'),dict(initial=[0,0])]:
            with self.assertRaises(ValueError):evaluation.iterative_evaluation(P,r,pi,**kwargs)

    def test_model_validation(self):check_model_validation(self,evaluation)


class PolicyIteration(unittest.TestCase):
    def test_two_policy_improvements_are_needed(self):
        r=policy_iteration.demo()['result'];trace=r['trace']
        self.assertEqual([x['actions'] for x in trace],[[0,0,0],[1,0,0],[1,1,0]])
        self.assertEqual([x['changed'] for x in trace],[1,1,0])
        np.testing.assert_allclose([x['values'][0] for x in trace],[2,3.6,360/79])

    def test_exact_enumeration_oracle(self):
        P,r=policy_iteration.model();oracle=np.max([rational_value(a) for a in itertools.product(range(2),repeat=2)],axis=0)
        for a in itertools.product(range(2),repeat=2):
            result=policy_iteration.policy_iteration(P,r,initial=[*a,0])
            np.testing.assert_allclose(result['values'],oracle,atol=1e-12)

    def test_componentwise_improvement(self):
        trace=policy_iteration.demo()['result']['trace']
        for before,after in zip(trace,trace[1:]):self.assertTrue(np.all(np.array(after['values'])>=np.array(before['values'])-1e-12))

    def test_exact_ties_keep_incumbent(self):
        np.testing.assert_array_equal(policy_iteration.improve([[1,1],[2,2]],[1,0]),[1,0])

    def test_tolerance_can_accept_suboptimal_policy_with_bound(self):
        P=np.ones((1,2,1));r=np.array([[0.,5e-7]])
        result=policy_iteration.policy_iteration(P,r,tie_tolerance=1e-6)
        self.assertEqual(result['actions'],[0]);self.assertEqual(result['values'],[0])
        self.assertAlmostEqual(result['value_error_bound'],5e-6)

    def test_round_budget_and_invalid_tolerance(self):
        P,r=policy_iteration.model()
        with self.assertRaises(RuntimeError):policy_iteration.policy_iteration(P,r,max_rounds=1)
        with self.assertRaises(ValueError):policy_iteration.policy_iteration(P,r,max_rounds=0)
        for tol in [-1,math.nan]:
            with self.assertRaises(ValueError):policy_iteration.improve([[0,1]],[0],tol)

    def test_model_validation(self):check_model_validation(self,policy_iteration)


class ValueIteration(unittest.TestCase):
    def test_enumerated_optimum_and_policy(self):
        P,r=value_iteration.model();result=value_iteration.value_iteration(P,r)
        oracle=np.max([rational_value(a) for a in itertools.product(range(2),repeat=2)],axis=0)
        np.testing.assert_allclose(result['values'],oracle,rtol=0,atol=1e-9)
        self.assertEqual(result['actions'],[1,1,0])

    def test_initial_backups_by_hand(self):
        P,r=value_iteration.model();trace=value_iteration.value_iteration(P,r)['trace']
        np.testing.assert_allclose(trace[1]['values'],[2,4,0])
        np.testing.assert_allclose(trace[2]['values'],[3.6,4,0])
        np.testing.assert_allclose(trace[3]['values'],[3.6,4.336,0])

    def test_policy_stability_is_not_value_convergence(self):
        P,r=value_iteration.model();trace=value_iteration.value_iteration(P,r)['trace']
        self.assertEqual(trace[2]['greedy_actions'],trace[3]['greedy_actions'])
        self.assertGreater(trace[3]['residual'],.1)

    def test_error_and_greedy_policy_bounds_every_sweep(self):
        P,r=value_iteration.model();optimal=rational_value([1,1]);result=value_iteration.value_iteration(P,r)
        for row in result['trace']:
            self.assertLessEqual(np.max(np.abs(np.array(row['values'])-optimal)),row['value_error_bound']+1e-13)
            vpi=rational_value(row['greedy_actions'])
            self.assertLessEqual(np.max(optimal-vpi),2*.9*row['residual']/(1-.9)**2+1e-12)

    def test_zero_discount_is_immediate_reward(self):
        P,r=value_iteration.model();result=value_iteration.value_iteration(P,r,gamma=0)
        np.testing.assert_allclose(result['values'],[2,4,0]);self.assertEqual(result['actions'],[0,0,0])
        self.assertEqual(result['greedy_policy_loss_bound'],0)

    def test_arbitrary_initial_values_converge(self):
        P,r=value_iteration.model();initial=np.array([-9.,11,4]);saved=initial.copy()
        result=value_iteration.value_iteration(P,r,initial=initial)
        np.testing.assert_allclose(result['values'],rational_value([1,1]),atol=1e-9)
        np.testing.assert_array_equal(initial,saved)

    def test_budget_and_invalid_controls(self):
        P,r=value_iteration.model()
        with self.assertRaises(RuntimeError):value_iteration.value_iteration(P,r,max_sweeps=1)
        for kwargs in [dict(tolerance=0),dict(tolerance=math.inf),dict(max_sweeps=True),dict(initial=[0,math.nan,0])]:
            with self.assertRaises(ValueError):value_iteration.value_iteration(P,r,**kwargs)

    def test_model_validation(self):check_model_validation(self,value_iteration)


if __name__=='__main__':unittest.main()
