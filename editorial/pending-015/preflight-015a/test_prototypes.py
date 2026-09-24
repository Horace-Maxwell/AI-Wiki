"""Independent exact, finite-difference and boundary checks for four 015a programs."""
import math
import random
import unittest
from fractions import Fraction
import numpy as np
import double
import dueling
import prioritized
import categorical


def constant_network(values):
    p = double.network(0)
    for value in p.values():
        value[...] = 0.
    p['b3'][:] = values
    return p


class Double(unittest.TestCase):
    def test_selection_and_evaluation_are_separate(self):
        a, b = constant_network([5, 4]), constant_network([1, 3])
        y = double.double_targets(a, b, [2.], [[0.]], [False])
        self.assertAlmostEqual(y[0], 2.9)
        self.assertAlmostEqual(double.targets(b, [2.], [[0.]], [False])[0], 4.7)

    def test_equal_true_means_exact_bias(self):
        d = double.noise_example([0, 0])
        self.assertEqual(d['exact_averages'], ['1/2', '0', '1/2'])
        # Four selecting-network outcomes: maxima -1,1,1,1.
        self.assertEqual(d['single_mean'], sum([-1, 1, 1, 1]) / 4)

    def test_unequal_means_can_underestimate(self):
        d = double.noise_example([0, Fraction(1, 2)])
        self.assertEqual(d['exact_averages'], ['7/8', '3/8', '7/8'])
        self.assertLess(d['independent_double_mean'], d['true_max'])
        self.assertEqual(d['independent_double_mean'], .75 * .5)

    def test_terminal_nan_does_not_evaluate_next_state(self):
        a, b = double.network(1), double.network(2)
        np.testing.assert_array_equal(double.double_targets(a, b, [2.], [[np.nan]], [True]), [2.])

    def test_ties_choose_lowest_online_index(self):
        a, b = constant_network([4, 4]), constant_network([1, 9])
        self.assertAlmostEqual(double.double_targets(a, b, [0.], [[0.]], [False], 1.)[0], 1.)

    def test_same_network_reduces_to_dqn(self):
        p = double.network(6)
        xs = double.encode(range(4))
        np.testing.assert_array_equal(double.double_targets(p, p, [0.] * 4, xs, [False] * 4),
                                      double.targets(p, [0.] * 4, xs, [False] * 4))

    def test_bootstrap_does_not_modify_parameters(self):
        a, b = double.network(1), double.network(2)
        old = [double.copy_network(x) for x in [a, b]]
        double.double_targets(a, b, [0., 1.], [[0.], [1.]], [False, False])
        for p, before in zip([a, b], old):
            for k in p:
                np.testing.assert_array_equal(p[k], before[k])

    def test_neural_step_fixed_target_gradient(self):
        p, q = double.network(1), double.network(2)
        x, actions = double.encode([0, 1]), [0, 1]
        y = double.double_targets(p, q, [0., 1.], double.encode([1, 2]), [False, False])
        _, g = double.loss_gradient(p, x, actions, y)
        for k in p:
            for idx in np.ndindex(p[k].shape):
                old, h = p[k][idx], 1e-6
                p[k][idx] = old + h
                plus = double.loss_gradient(p, x, actions, y)[0]
                p[k][idx] = old - h
                minus = double.loss_gradient(p, x, actions, y)[0]
                p[k][idx] = old
                self.assertAlmostEqual(g[k][idx], (plus - minus) / (2 * h), delta=2e-9)

    def test_train_reproducibility_and_clock(self):
        r = double.train(0, steps=75)
        self.assertEqual(r, double.train(0, steps=75))
        self.assertEqual(r['updates'], 60)
        self.assertEqual(r['mode'], 'double')

    def test_input_domains(self):
        p = double.network()
        for gamma in [-.1, 1.1, math.nan]:
            with self.assertRaises(ValueError):
                double.double_targets(p, p, [0.], [[0.]], [False], gamma)
        with self.assertRaises(ValueError):
            double.double_targets(p, p, [0.], [[0.]], [0])
        with self.assertRaises(ValueError):
            double.train(mode='unknown')


class Dueling(unittest.TestCase):
    def test_all_parameter_gradients(self):
        p = dueling.network(8)
        x, a, y = [[-1., .2], [.3, .7], [.6, -.2]], [0, 1, 2], [.5, -.3, .9]
        _, g = dueling.loss_gradient(p, x, a, y)
        for k in p:
            for idx in np.ndindex(p[k].shape):
                old, h = p[k][idx], 1e-6
                p[k][idx] = old + h
                plus = dueling.loss_gradient(p, x, a, y)[0]
                p[k][idx] = old - h
                minus = dueling.loss_gradient(p, x, a, y)[0]
                p[k][idx] = old
                self.assertAlmostEqual(g[k][idx], (plus - minus) / (2 * h), delta=1e-9)

    def test_hand_aggregation(self):
        p = {k: np.zeros_like(v) for k, v in dueling.network().items()}
        p['bv'][:] = 2.
        p['ba'][:] = [1., 2., 3.]
        q, cache = dueling.forward(p, [[0., 0.]])
        np.testing.assert_array_equal(q, [[1., 2., 3.]])
        np.testing.assert_array_equal(cache[-1], [[-1., 0., 1.]])

    def test_value_is_mean_not_max(self):
        p = dueling.network(7)
        q, (_, _, v, _, centered) = dueling.forward(p, [[.3, -.7]])
        np.testing.assert_allclose(v.ravel(), q.mean(1), atol=1e-14)
        self.assertGreater(float(q.max() - v[0, 0]), .001)
        np.testing.assert_allclose(centered.mean(1), 0, atol=1e-14)

    def test_raw_advantage_shift_invariance(self):
        p = dueling.network(4)
        x = [[.3, .7], [-.3, -.7]]
        before = dueling.forward(p, x)[0]
        p['ba'] += 7.
        np.testing.assert_allclose(dueling.forward(p, x)[0], before, atol=2e-15, rtol=0)

    def test_advantage_gradient_sums_to_zero(self):
        p = dueling.network(3)
        _, g = dueling.loss_gradient(p, [[.3, .7]], [1], [2.])
        self.assertAlmostEqual(float(g['ba'].sum()), 0., delta=1e-14)
        np.testing.assert_allclose(g['wa'].sum(axis=1), 0, atol=1e-14)

    def test_single_action_cancels_advantage_branch(self):
        p = dueling.network(2, actions=1)
        q, (_, _, v, _, centered) = dueling.forward(p, [[.1, .8]])
        np.testing.assert_array_equal(q, v)
        np.testing.assert_array_equal(centered, [[0.]])
        _, g = dueling.loss_gradient(p, [[.1, .8]], [0], [1.])
        np.testing.assert_array_equal(g['wa'], np.zeros((6, 1)))
        np.testing.assert_array_equal(g['ba'], [0.])

    def test_shared_encoder_receives_gradient(self):
        p = dueling.network(0)
        _, g = dueling.loss_gradient(p, [[.2, -.8]], [2], [3.])
        self.assertGreater(float(np.linalg.norm(g['w'])), .01)
        self.assertGreater(float(np.linalg.norm(g['wv'])), .01)
        self.assertGreater(float(np.linalg.norm(g['wa'])), .01)

    def test_supervised_fit_reports_actual_scope(self):
        r = dueling.demo()
        self.assertLess(r['final_loss'], 1e-7)
        self.assertEqual(r['parameter_count'], 46)
        np.testing.assert_allclose(r['predictions'], r['fixed_targets'], atol=3e-4, rtol=0)
        self.assertIn('no environment interaction', r['scope'])

    def test_action_and_shape_domains(self):
        p = dueling.network()
        for actions in [[True], [1.], [-1], [3]]:
            with self.assertRaises(ValueError):
                dueling.loss_gradient(p, [[0., 0.]], actions, [1.])
        with self.assertRaises(ValueError):
            dueling.forward(p, [[0.]])

    def test_invalid_action_count(self):
        for n in [0, -1, True, 2.5]:
            with self.assertRaises(ValueError):
                dueling.network(actions=n)


class Prioritized(unittest.TestCase):

    def test_raw_priority_overflow_rejected_before_alpha_zero(self):
        replay = prioritized.PrioritizedReplay(2, alpha=0., epsilon=1e308)
        replay.add('old', 0.)
        snapshot = (replay.rows.copy(), replay.raw.copy(), replay.tree.nodes.copy(), replay.size, replay.cursor)
        with self.assertRaises(ValueError):
            replay.add('new', 1e308)
        self.assertEqual((replay.rows, replay.raw, replay.tree.nodes, replay.size, replay.cursor), snapshot)

    def test_raw_priority_update_overflow_is_atomic(self):
        replay = prioritized.PrioritizedReplay(2, alpha=0., epsilon=1e308)
        replay.add('old', 0.)
        snapshot = (replay.raw.copy(), replay.tree.nodes.copy())
        with self.assertRaises(ValueError):
            replay.update_errors([0], [1e308])
        self.assertEqual((replay.raw, replay.tree.nodes), snapshot)

    def test_prefix_boundaries_and_padding(self):
        t = prioritized.SumTree(3)
        t.set_many([0, 1, 2], [1., 2., 4.])
        self.assertEqual(t.total, 7.)
        self.assertEqual([t.find(x) for x in [0., .999, 1., 2.999, 3., 6.999]], [0, 0, 1, 1, 2, 2])
        for x in [-1., 7., math.nan]:
            with self.assertRaises(ValueError):
                t.find(x)

    def test_zero_leaves_are_skipped(self):
        t = prioritized.SumTree(5)
        t.set_many([0, 1, 2, 3, 4], [0., 2., 0., 0., 3.])
        self.assertEqual([t.find(x) for x in [0., 1.999, 2., 4.999]], [1, 1, 4, 4])

    def test_duplicate_updates_last_wins(self):
        t = prioritized.SumTree(3)
        t.set_many([0, 1, 2], [1., 2., 4.])
        t.set_many([1, 1], [3., 7.])
        self.assertEqual(t.total, 12.)
        self.assertEqual(t.nodes[t.base:t.base + 3], [1., 7., 4.])

    def test_random_tree_against_flat_prefix_oracle(self):
        rng = random.Random(5)
        t = prioritized.SumTree(7)
        flat = [1.] * 7
        t.set_many(range(7), flat)
        for _ in range(50):
            i, value = rng.randrange(7), rng.randrange(1, 20)
            flat[i] = value
            t.set_many([i], [value])
            self.assertEqual(t.total, sum(flat))
            value = rng.random() * sum(flat)
            total = 0.
            for expected, weight in enumerate(flat):
                total += weight
                if value < total:
                    break
            self.assertEqual(t.find(value), expected)

    def test_alpha_zero_and_epsilon_keep_support(self):
        r = prioritized.PrioritizedReplay(3, alpha=0, epsilon=.1)
        for i, e in enumerate([0., 2., -100.]):
            r.add(i, e)
        self.assertEqual(r.probabilities(), [1 / 3] * 3)
        self.assertEqual(r.weights(), [1.] * 3)

    def test_importance_expectation_exact(self):
        r = prioritized.demo()['initial']
        ps = [Fraction(1, 7), Fraction(2, 7), Fraction(4, 7)]
        g = [-2, 1, 4]
        self.assertEqual(sum(p * (1 / (3 * p)) * v for p, v in zip(ps, g)), 1)
        self.assertAlmostEqual(r['corrected_gradient'], 1.)
        self.assertAlmostEqual(r['prioritized_gradient'], 16 / 7)
        self.assertAlmostEqual(r['max_normalized_gradient'], 3 / 7)

    def test_ring_overwrite_and_new_current_max(self):
        r = prioritized.PrioritizedReplay(2)
        r.add('old', .9)
        r.add('new', 3.9)
        r.add('latest')
        self.assertEqual(r.rows, ['latest', 'new'])
        self.assertEqual(r.raw, [4., 4.])
        self.assertEqual(r.probabilities(), [.5, .5])

    def test_sampling_reproducible_and_valid_size(self):
        r = prioritized.PrioritizedReplay(100)
        r.add('only', 0.)
        a = r.sample(10, random.Random(7))
        self.assertEqual(a, r.sample(10, random.Random(7)))
        self.assertTrue(all(row[:2] == (0, 'only') for row in a))

    def test_invalid_updates_atomic_including_overflow(self):
        t = prioritized.SumTree(2)
        t.set_many([0, 1], [1., 2.])
        before = t.nodes.copy()
        for ids, values in [([0, 2], [2., 3.]), ([0, 1], [math.nan, 2.]), ([0, 1], [1e308, 1e308])]:
            with self.assertRaises(ValueError):
                t.set_many(ids, values)
            self.assertEqual(t.nodes, before)

    def test_underflowed_probability_rejected(self):
        r = prioritized.PrioritizedReplay(2, epsilon=1e-300)
        r.add(0, 0.)
        r.add(1, 1e300)
        with self.assertRaises(ValueError):
            r.probabilities()


class Categorical(unittest.TestCase):
    def test_identity_at_exact_atoms(self):
        z, p = [-2., -1., 0., 1., 2.], [.1, .2, .3, .15, .25]
        np.testing.assert_allclose(categorical.project(z, p, 0., 1.), p, atol=1e-15)

    def test_terminal_collapses_with_unit_mass(self):
        z, p = [-2., -1., 0., 1., 2.], [.1, .2, .3, .15, .25]
        np.testing.assert_allclose(categorical.project(z, p, 0., .9, True), [0, 0, 1, 0, 0], atol=1e-15)
        np.testing.assert_allclose(categorical.project(z, p, .5, .9, True), [0, 0, .5, .5, 0], atol=1e-15)

    def test_split_mass_and_variance(self):
        out = categorical.project([-2, -1, 0, 1, 2], [.5, 0, 0, 0, .5], .5, .5)
        np.testing.assert_array_equal(out, [0., .25, .25, .25, .25])
        self.assertEqual(categorical.statistics([-2, -1, 0, 1, 2], out), dict(mean=.5, variance=1.25))

    def test_clipping_can_change_mean(self):
        z, p = [-2, -1, 0, 1, 2], [.5, 0, 0, 0, .5]
        np.testing.assert_array_equal(categorical.project(z, p, 3., .5), [0., 0., 0., 0., 1.])
        np.testing.assert_array_equal(categorical.project(z, p, -3., .5), [1., 0., 0., 0., 0.])

    def test_projection_against_triangular_basis_oracle(self):
        rng = np.random.default_rng(6)
        z = np.linspace(-3, 3, 13)
        for _ in range(40):
            p = rng.dirichlet(np.ones(len(z)))
            reward, gamma = rng.uniform(-4, 4), rng.uniform(0, 1)
            shifted = np.clip(reward + gamma * z, z[0], z[-1])
            hats = np.maximum(1 - np.abs(z[:, None] - shifted[None, :]) / .5, 0.)
            expected = hats @ p
            actual = categorical.project(z, p, reward, gamma)
            np.testing.assert_allclose(actual, expected, atol=1e-14, rtol=0)
            self.assertAlmostEqual(float(actual.sum()), 1.)
            self.assertAlmostEqual(float(actual @ z), float(shifted @ p))

    def test_cross_entropy_gradient(self):
        logits, target = np.array([-2., .5, 1.]), np.array([.2, .3, .5])
        _, grad, _ = categorical.loss_gradient(logits, target)
        for i in range(3):
            h, old = 1e-6, logits[i]
            logits[i] = old + h
            plus = categorical.loss_gradient(logits, target)[0]
            logits[i] = old - h
            minus = categorical.loss_gradient(logits, target)[0]
            logits[i] = old
            self.assertAlmostEqual(grad[i], (plus - minus) / (2 * h), delta=2e-9)

    def test_equal_means_distinct_variances(self):
        r = categorical.demo()
        self.assertEqual(r['spread_stats'], dict(mean=0., variance=4.))
        self.assertEqual(r['point_stats'], dict(mean=0., variance=0.))
        self.assertLess(r['final_cross_entropy'], r['initial_cross_entropy'])
        self.assertGreaterEqual(r['final_cross_entropy'], math.log(4))

    def test_large_logits_without_probability_clipping(self):
        loss, gradient, p = categorical.loss_gradient([1000., -1000.], [0., 1.])
        self.assertEqual(loss, 2000.)
        np.testing.assert_array_equal(gradient, [1., -1.])
        self.assertEqual(float(p.sum()), 1.)
        with self.assertRaises(ValueError):
            categorical.loss_gradient([1e308, -1e308], [.5, .5])

    def test_nonuniform_tiny_support_rejected(self):
        with self.assertRaises(ValueError):
            categorical.project([0., 1e-14, 3e-14], [.2, .3, .5], 0., 1.)

    def test_invalid_distributions(self):
        for z, p in [([0], [1]), ([0, 0], [.5, .5]), ([0, 1], [.2, .3]), ([0, 1], [-.1, 1.1]), ([0, 1], [math.nan, 1.])]:
            with self.assertRaises(ValueError):
                categorical.project(z, p, 0., .9)
        with self.assertRaises(ValueError):
            categorical.project([0, 1], [.5, .5], 0., .9, 1)


if __name__ == '__main__':
    unittest.main()
