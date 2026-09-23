"""Independent numerical and boundary checks for original 014j prototypes."""
import itertools
import math
import random
import unittest
from dataclasses import FrozenInstanceError
from fractions import Fraction
import numpy as np
import dqn
import replay
import target


class DQN(unittest.TestCase):
    def test_all_parameter_gradients(self):
        p = dqn.network(19)
        x = np.array([[-.7], [.2], [.9]])
        a, y = [0, 1, 0], [.4, -.3, .8]
        _, g = dqn.loss_gradient(p, x, a, y)
        for k, values in p.items():
            for index in np.ndindex(values.shape):
                old, eps = values[index], 1e-6
                values[index] = old + eps
                plus = dqn.loss_gradient(p, x, a, y)[0]
                values[index] = old - eps
                minus = dqn.loss_gradient(p, x, a, y)[0]
                values[index] = old
                self.assertAlmostEqual(g[k][index], (plus - minus) / (2 * eps), delta=2e-9)

    def test_hand_loss_and_selected_output(self):
        p = {k: np.zeros_like(v) for k, v in dqn.network().items()}
        p['b3'][:] = [.2, .8]
        loss, g = dqn.loss_gradient(p, [[0.], [1.]], [0, 0], [.6, .2])
        self.assertAlmostEqual(loss, .04)
        np.testing.assert_allclose(g['b3'], [-.2, 0.], atol=1e-15)
        self.assertEqual(g['w3'][:, 1].tolist(), [0.] * 8)

    def test_tanh_network_is_nonlinear(self):
        p = dqn.network(3)
        q = dqn.forward(p, [[0.], [.5], [1.]])[0]
        self.assertGreater(float(np.max(np.abs(q[1] - (q[0] + q[2]) / 2))), 1e-4)

    def test_terminal_nan_and_live_bootstrap(self):
        p = dqn.network()
        for value in p.values():
            value[...] = 0.
        p['b3'][:] = [2., 3.]
        y = dqn.targets(p, [1., 1.], [[np.nan], [0.]], [True, False], .9)
        np.testing.assert_allclose(y, [1., 3.7])
        # The second row can be a collection truncation: no terminal flag.
        np.testing.assert_allclose(dqn.targets(p, [1.], [[0.]], [False], 0), [1.])

    def test_exact_model_and_optimal_returns(self):
        v = [Fraction(0)] * 5
        for state in reversed(range(4)):
            right = Fraction(1) if state == 3 else Fraction(9, 10) * v[state + 1]
            v[state] = max(Fraction(1, 5), right)
            self.assertEqual(dqn.transition(state, 0), (.2, 0, True))
            self.assertEqual(dqn.transition(state, 1), (1., 0, True) if state == 3 else (0., state + 1, False))
        self.assertEqual(v[0], Fraction(729, 1000))

    def test_descent_with_fixed_targets(self):
        p = dqn.network(2)
        x, a, y = [[-.5], [.5]], [0, 1], [.4, .8]
        old, g = dqn.loss_gradient(p, x, a, y)
        for k in p:
            p[k] -= .01 * g[k]
        self.assertLess(dqn.loss_gradient(p, x, a, y)[0], old)

    def test_copy_timing_and_reproducibility(self):
        one = dqn.train(5, steps=95, period=7)
        self.assertEqual(one, dqn.train(5, steps=95, period=7))
        self.assertEqual(one['updates'], 80)
        self.assertEqual(one['target_copies'], 11)

    def test_training_seed_zero_evaluation(self):
        run = dqn.train(0)
        self.assertEqual(run['policy'], [1, 1, 1, 1])
        self.assertAlmostEqual(run['greedy_return'], .729)
        self.assertLess(run['max_q_error'], .06)

    def test_batch_validation(self):
        p = dqn.network()
        for a in [[True], [0.0], [2], [-1], []]:
            with self.assertRaises(ValueError):
                dqn.loss_gradient(p, [[0.]], a, [1.])
        with self.assertRaises(ValueError):
            dqn.loss_gradient(p, [[0.]], [0], [float('nan')])
        with self.assertRaises(ValueError):
            dqn.targets(p, [0.], [[0.]], [0])

    def test_model_input_validation(self):
        for s, a in [(4, 0), (0, 2), (True, 0), (0, .0), (-1, 1)]:
            with self.assertRaises(ValueError):
                dqn.transition(s, a)
        for n in [0, -1, True, 1.2]:
            with self.assertRaises(ValueError):
                dqn.train(steps=n)


def row(i):
    return replay.Transition(i, i, 0, float(i), i + 1, False)


class Replay(unittest.TestCase):
    def test_wraparound_against_list_oracle(self):
        for capacity in [1, 2, 7]:
            b = replay.Replay(capacity)
            expected = []
            for i in range(31):
                b.add(row(i))
                expected = (expected + [i])[-capacity:]
                self.assertEqual([r.identity for r in b.chronological()], expected)
                self.assertEqual(b.size, len(expected))

    def test_partial_buffer_only_valid_entries(self):
        b = replay.Replay(50)
        b.add(row(8))
        self.assertEqual([r.identity for r in b.sample(30, random.Random(1))], [8] * 30)

    def test_uniform_index_contract_exhaustive(self):
        b = replay.Replay(3)
        for i in range(5):
            b.add(row(i))
        class Enumerated:
            def __init__(self, values):
                self.values = iter(values)
            def randrange(self, stop):
                self.stop = stop
                return next(self.values)
        outcomes = []
        for indices in itertools.product(range(3), repeat=3):
            rng = Enumerated(indices)
            outcomes.append(tuple(r.identity for r in b.sample(3, rng)))
            self.assertEqual(rng.stop, 3)
        self.assertEqual(len(set(outcomes)), 27)
        self.assertEqual(sum(len(set(r)) < 3 for r in outcomes), 21)

    def test_without_replacement(self):
        b = replay.Replay(3)
        for i in range(3):
            b.add(row(i))
        self.assertEqual(sorted(r.identity for r in b.sample(3, random.Random(2), False)), [0, 1, 2])
        with self.assertRaises(ValueError):
            b.sample(4, random.Random(), False)

    def test_seed_reproducibility(self):
        b = replay.Replay(5)
        for i in range(5):
            b.add(row(i))
        self.assertEqual(b.sample(20, random.Random(9)), b.sample(20, random.Random(9)))

    def test_immutable_feedback(self):
        r = row(2)
        with self.assertRaises(FrozenInstanceError):
            r.reward = 900

    def test_terminal_and_truncation_distinct(self):
        r = replay.Transition(0, 0, 1, 1., 2, False, True)
        b = replay.Replay(1)
        b.add(r)
        kept = b.sample(1, random.Random())[0]
        self.assertFalse(kept.terminated)
        self.assertTrue(kept.truncated)

    def test_capacity_and_batch_bounds(self):
        for c in [0, -2, True, 2.2]:
            with self.assertRaises(ValueError):
                replay.Replay(c)
        b = replay.Replay(3)
        with self.assertRaises(ValueError):
            b.sample(1, random.Random())
        b.add(row(0))
        for n in [0, -1, True, .1]:
            with self.assertRaises(ValueError):
                b.sample(n, random.Random())

    def test_transition_validation(self):
        with self.assertRaises(ValueError):
            replay.Transition(0, 0, 0, math.inf, 1, False)
        with self.assertRaises(ValueError):
            replay.Transition(0, 0, 0, 0., 1, 0)
        with self.assertRaises(ValueError):
            replay.Replay(3).add([1, 2, 3])

    def test_finite_cache_changes_distribution(self):
        result = replay.demo()
        self.assertEqual(result['kept_reward_mean'], 3.)
        self.assertEqual(result['all_five_reward_mean'], 2.)
        self.assertEqual(sum(result['counts'].values()), 12000)
        self.assertAlmostEqual(result['duplicate_probability'], float(Fraction(7, 9)))


class Target(unittest.TestCase):
    def test_deep_copy_is_independent(self):
        p = target.network(0)
        q = target.copy_network(p)
        for k in p:
            self.assertFalse(np.shares_memory(p[k], q[k]))
            before = q[k].copy()
            p[k] += 1
            np.testing.assert_array_equal(q[k], before)

    def test_hard_copy_exact(self):
        p, q = target.network(1), target.network(2)
        target.update_target(q, p)
        for k in p:
            np.testing.assert_array_equal(q[k], p[k])
            self.assertFalse(np.shares_memory(q[k], p[k]))

    def test_polyak_with_fraction_oracle(self):
        trace = target.scalar_trace([1., 2., 3., 4., 5., 6.])
        v = Fraction(0)
        for i, r in enumerate(trace, 1):
            self.assertEqual(r['soft_used'], float(v))
            v = Fraction(3, 4) * v + Fraction(i, 4)
            self.assertEqual(r['soft_next'], float(v))

    def test_update_order(self):
        rows = target.scalar_trace([1., 2., 3., 4., 5., 6.])
        self.assertEqual([r['hard_used'] for r in rows], [0., 0., 0., 3., 3., 3.])
        self.assertEqual([r['hard_next'] for r in rows], [0., 0., 3., 3., 3., 6.])

    def test_tau_zero_and_one(self):
        p, q = target.network(1), target.network(2)
        old = target.copy_network(q)
        target.update_target(q, p, 0)
        for k in q:
            np.testing.assert_array_equal(q[k], old[k])
        target.update_target(q, p, 1)
        for k in q:
            np.testing.assert_array_equal(q[k], p[k])

    def test_alias_rejected(self):
        p = target.network()
        with self.assertRaises(ValueError):
            target.update_target(dict(p), p)

    def test_invalid_update_is_atomic(self):
        p, q = target.network(1), target.network(2)
        q['b3'] = np.zeros(3)
        old = target.copy_network(q)
        with self.assertRaises(ValueError):
            target.update_target(q, p)
        for k in q:
            np.testing.assert_array_equal(q[k], old[k])
        for tau in [-.1, 1.1, math.nan]:
            with self.assertRaises(ValueError):
                target.update_target(q, p, tau)

    def test_target_fixed_during_online_step(self):
        result = target.demo()
        self.assertEqual(result['targets_before'], result['targets_after_online_step'])
        self.assertNotEqual(result['targets_before'][:-1], result['targets_after_copy'][:-1])
        self.assertEqual(result['terminal_target'], 1.)

    def test_target_evaluation_does_not_mutate(self):
        p = target.network(5)
        old = target.copy_network(p)
        y = target.targets(p, [0., 1.], [[.4], [math.nan]], [False, True])
        self.assertEqual(y[1], 1.)
        for k in p:
            np.testing.assert_array_equal(p[k], old[k])

    def test_variance_identity_and_gradient_sign(self):
        ys, q = [Fraction(1), Fraction(3)], Fraction(1)
        mean = sum(ys) / 2
        sampled = sum((y - q) ** 2 for y in ys) / 2
        variance = sum((y - mean) ** 2 for y in ys) / 2
        self.assertEqual(sampled, (mean - q) ** 2 + variance)
        result = target.demo()
        self.assertLess(result['half_squared_loss_after'], result['half_squared_loss_before'])


if __name__ == '__main__':
    unittest.main()
