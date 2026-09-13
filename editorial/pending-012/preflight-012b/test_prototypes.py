"""Independent mathematics, gradients and boundary tests for original 012b prototypes."""
import unittest
import numpy as np
from numpy.testing import assert_allclose as close
import vqvae as v
import gan as g
import gan_training as t
import wgan as w


def finite_difference(fn, p, h=1e-6):
    p = np.asarray(p, float)
    answer = np.zeros_like(p)
    for i in range(p.size):
        delta = np.zeros_like(p)
        delta[i] = h
        answer[i] = (fn(p+delta)-fn(p-delta))/(2*h)
    return answer


class VQVAE(unittest.TestCase):
    def test_hand_forward(self):
        o = v.forward(v.INITIAL)
        close(o['ze'], [-.94, -.78, -.62, .66, .82, .98])
        close(o['quantized'], [-1, -1, -1, 1, 1, 1])
        self.assertAlmostEqual(o['reconstruction'], .018333333333333333)
        self.assertAlmostEqual(o['codebook'], .057466666666666667)

    def test_surrogate_value(self):
        for beta in [0., .25, 1.]:
            self.assertAlmostEqual(v.surrogate(v.INITIAL, v.INITIAL, beta=beta),
                                   v.objective(v.INITIAL, beta=beta)[0])

    def test_all_seven_gradients(self):
        for p in [v.INITIAL, np.array([.6, -.1, .8, .2, -.9, .1, 1.2])]:
            close(v.objective(p)[1], finite_difference(lambda x: v.surrogate(x, p), p), atol=2e-9)

    def test_true_hard_derivative_differs(self):
        hard = finite_difference(lambda p: v.forward(p)['reconstruction'], v.INITIAL)
        close(hard[:2], 0., atol=1e-12)
        self.assertGreater(np.linalg.norm(v.objective(v.INITIAL, beta=0)[1][:2]), .01)

    def test_codebook_scatter(self):
        _, grad = v.objective(v.INITIAL)
        close(grad[4:], [-.22, 0., .18])

    def test_no_reconstruction_codebook_gradient(self):
        p = v.INITIAL.copy(); p[2:4] = [3., -2.]
        close(v.objective(p)[1][4:], v.objective(v.INITIAL)[1][4:])

    def test_commitment_only_encoder(self):
        delta = v.objective(v.INITIAL, beta=1)[1]-v.objective(v.INITIAL, beta=0)[1]
        close(delta[2:], 0.)
        self.assertGreater(np.linalg.norm(delta[:2]), .1)

    def test_tie_uses_first(self):
        p = v.INITIAL.copy(); p[:2] = [0., -.5]
        close(v.forward(p)['codes'], 0)

    def test_duplicate_batch_mean(self):
        close(v.objective(v.INITIAL, np.tile(v.DATA, 2))[1], v.objective(v.INITIAL)[1])

    def test_unused_code_stays(self):
        p, _ = v.train()
        self.assertEqual(p[5], 0.)

    def test_training_reconstruction(self):
        p, h = v.train()
        self.assertLess(h[-1][2], h[0][2])
        close(v.forward(p)['codes'], [0, 0, 0, 2, 2, 2])

    def test_prior_entropy(self):
        p, entropy = v.code_prior([0, 0, 2, 2])
        close(p, [.5, 0, .5]); self.assertAlmostEqual(entropy, 2.)
        self.assertAlmostEqual(v.code_prior([0, 1, 2])[1], 3.)
        self.assertAlmostEqual(v.code_prior([1, 1])[1], 1.)

    def test_uniform_kl(self):
        q = np.array([0., 0., 1.]); p = np.ones(3)/3
        self.assertAlmostEqual(float(np.sum(q[q > 0]*np.log(q[q > 0]/p[q > 0]))), np.log(3))

    def test_invalid_inputs(self):
        for p, x, b in [(np.zeros(6), v.DATA, .25), (v.INITIAL, [], .25),
                        (v.INITIAL, [np.nan], .25), (v.INITIAL, [5.], .25),
                        (v.INITIAL, v.DATA, -1.)]:
            with self.assertRaises(ValueError): v.objective(p, x, b)

    def test_invalid_codes(self):
        for k in [[], [0., 1.], [-1], [3], [True], [[1]]]:
            with self.assertRaises(ValueError): v.code_prior(k)

    def test_step_controls(self):
        close(v.train(0)[0], v.INITIAL)
        for steps in [-1, 2001, .5, True]:
            with self.assertRaises(ValueError): v.train(steps)


class GAN(unittest.TestCase):
    def test_optimal_discriminator(self):
        close(g.optimal_discriminator([.75, .25, 0], [.25, .75, 0]), [.75, .25, .5])

    def test_stationary_optimum(self):
        p, q = np.array([.7, .3]), np.array([.2, .8])
        d = g.optimal_discriminator(p, q)
        fn = lambda x: float(p@np.log(x)+q@np.log1p(-x))
        close(finite_difference(fn, d), 0., atol=1e-9)
        self.assertGreater(fn(d), fn(np.array([.5, .5])))

    def test_js_identity_random(self):
        rng = np.random.default_rng(71)
        for _ in range(12):
            p, q = rng.dirichlet(np.ones(5), size=2)
            value, js = g.finite_game(p, q)
            self.assertAlmostEqual(value, -np.log(4)+2*js)

    def test_disjoint_and_matching(self):
        close(g.finite_game([1, 0], [0, 1]), [0., np.log(2)])
        close(g.finite_game([.3, .7], [.3, .7]), [-np.log(4), 0.])

    def test_zero_mass_stable(self):
        value, js = g.finite_game([1, 0, 0], [1e-18, 1-1e-18, 0])
        self.assertTrue(np.isfinite([value, js]).all())

    def test_discriminator_all_parameters(self):
        generator, d = np.array([.6, -.2]), np.array([.4, -.3, .1])
        close(g.discriminator_objective(generator, d)[1],
              finite_difference(lambda a: g.discriminator_objective(generator, a)[0], d), atol=2e-9)

    def test_generator_all_parameters(self):
        generator, d = np.array([.6, -.2]), np.array([.4, -.3, .1])
        for mode in ['minimax', 'non-saturating']:
            close(g.generator_objective(generator, d, mode)[1],
                  finite_difference(lambda a: g.generator_objective(a, d, mode)[0], generator), atol=2e-9)

    def test_quadrature_moments(self):
        z, weights = g.quadrature()
        close([weights.sum(), weights@z, weights@z**2, weights@z**4], [1, 0, 1/3, 1/5], atol=1e-14)

    def test_quadrature_convergence(self):
        generator, d = [.7, -.2], [.4, -.3, .1]
        for fn in [g.discriminator_objective, g.generator_objective]:
            a, da = fn(generator, d, order=32); b, db = fn(generator, d, order=64)
            close(a, b, atol=1e-12); close(da, db, atol=1e-12)

    def test_zero_discriminator_is_uninformative(self):
        generator, d = [.4, -.4], [0., 0., 0.]
        close(g.generator_objective(generator, d)[1], 0.)
        self.assertGreater(np.linalg.norm(g.discriminator_objective(generator, d)[1]), .1)

    def test_matching_equilibrium(self):
        close(g.discriminator_objective([1.2, .5], [0., 0., 0.])[1], 0., atol=1e-15)
        close(g.generator_objective([1.2, .5], [0., 0., 0.])[1], 0.)

    def test_training_in_restricted_family(self):
        generator, d, h = g.train()
        close(generator, [1.2, .5], atol=1e-7)
        close(h[-1][1:3], [.5, .48], atol=1e-7)
        self.assertGreater(abs(h[0][1]-.5), .8)

    def test_probability_boundaries(self):
        for p in [[], [.2, .2], [-1, 2], [np.nan], [[1]], np.ones(129)/129]:
            with self.assertRaises(ValueError): g.finite_game(p, p)
        with self.assertRaises(ValueError): g.finite_game([1.], [.5, .5])

    def test_parameter_boundaries(self):
        for generator, d in [([1], [0, 0, 0]), ([1, 0], [np.nan, 0, 0]), ([11, 0], [0, 0, 0])]:
            with self.assertRaises(ValueError): g.generator_objective(generator, d)
        with self.assertRaises(ValueError): g.generator_objective([1, 0], [0, 0, 0], 'wrong')

    def test_iteration_and_quadrature_controls(self):
        for n in [True, -1, 4001, .5]:
            with self.assertRaises(ValueError): g.train(n)
        for n in [True, 3, 129, .5]:
            with self.assertRaises(ValueError): g.quadrature(n)

    def test_zero_steps(self):
        generator, d, h = g.train(0)
        close(generator, [.4, -.4]); close(d, 0.); self.assertEqual(len(h), 1)


class Training(unittest.TestCase):
    def test_mode_quality_is_not_coverage(self):
        a = t.mode_diagnostics([.5, .5, 0], [1, 0, 0], [.9, .6, .1])
        self.assertEqual(a['valid_mass'], 1.)
        self.assertEqual(a['population_coverage'], .5)
        self.assertEqual(a['expected_sample_coverage'], .5)

    def test_frozen_discriminator_best_response(self):
        a = t.mode_diagnostics([.5, .5], [.5, .5], [.9, .6])
        close(a['best_response'], [1, 0])
        self.assertAlmostEqual(a['best_response_loss'], -np.log(.9))
        self.assertLess(a['best_response_loss'], a['non_saturating_loss'])

    def test_finite_sample_misses_rare_mode(self):
        a = t.mode_diagnostics([.5, .5], [.99, .01], [.9, .6])
        self.assertEqual(a['population_coverage'], 1.)
        self.assertAlmostEqual(a['miss_probability'][1], .99**16)
        self.assertGreater(a['miss_probability'][1], .85)
        self.assertLess(a['expected_sample_coverage'], .58)

    def test_mode_diagnostic_boundaries(self):
        for p, q, d, n in [([1], [1], [1], 16), ([1], [1], [.5], True),
                            ([1], [.5], [.5], 16), ([1], [1], [np.nan], 16)]:
            with self.assertRaises(ValueError): t.mode_diagnostics(p, q, d, n)

    def test_game_gradient(self):
        p = np.array([.7, -.3])
        close(finite_difference(lambda x: x[0]*x[1], p), [p[1], p[0]], atol=1e-10)

    def test_simultaneous_hand(self):
        close(t.trajectory('simultaneous', 1)[-1], [1., .1])

    def test_alternating_hand(self):
        close(t.trajectory('alternating', 1, initial=(1., 1.))[-1], [.9, 1.09])

    def test_damped_hand(self):
        close(t.trajectory('damped', 1, initial=(1., 1.))[-1], [.9, 1.])

    def test_simultaneous_growth(self):
        a = t.trajectory('simultaneous', 50)
        close(np.sum(a*a, axis=1), 1.01**np.arange(51), atol=1e-13)

    def test_alternating_invariant(self):
        for rate in [.1, .7, 1.5]:
            a = t.trajectory('alternating', 100, rate=rate, initial=(1., .3))
            energy = a[:, 0]**2+a[:, 1]**2-rate*a[:, 0]*a[:, 1]
            close(energy, energy[0], atol=1e-13)

    def test_alternating_no_contraction(self):
        m = t.update_matrix('alternating', .1)
        self.assertAlmostEqual(np.linalg.det(m), 1.)
        close(abs(np.linalg.eigvals(m)), [1, 1])

    def test_large_step_unstable(self):
        for method in ['alternating', 'damped']:
            self.assertGreater(max(abs(np.linalg.eigvals(t.update_matrix(method, 2.5)))), 1.)

    def test_damped_eigenvalues(self):
        m = t.update_matrix('damped')
        close(sorted(abs(np.linalg.eigvals(m))), [np.sqrt(.91)]*2)
        self.assertLess(np.linalg.norm(t.trajectory('damped')[-1]), .02)

    def test_damping_zero(self):
        close(t.trajectory('damped', damping=0), t.trajectory('simultaneous'))

    def test_matrix_power(self):
        for method in ['simultaneous', 'alternating', 'damped']:
            close(t.trajectory(method, 30)[-1], np.linalg.matrix_power(t.update_matrix(method), 30)@np.array([1, 0]), atol=1e-14)

    def test_zero_equilibrium(self):
        for method in ['simultaneous', 'alternating', 'damped']:
            close(t.trajectory(method, initial=(0., 0.)), 0.)

    def test_logit_gradients(self):
        for x in [-12., 0., 12.]:
            out = t.logit_losses(x)
            for loss, derivative in [(0, 2), (1, 3)]:
                actual = (t.logit_losses(x+1e-5)[loss]-t.logit_losses(x-1e-5)[loss])/2e-5
                close(actual, out[derivative], atol=1e-10)

    def test_extreme_logit_stability(self):
        out = t.logit_losses(100.)
        close(out[3], -np.exp(-100), atol=0., rtol=1e-12)
        out = t.logit_losses(-12.)
        self.assertGreater(abs(out[3]/out[2]), 100000)

    def test_invalid_parameters(self):
        for method, rate, damping in [('bad', .1, 1), ('damped', 0, 1), ('damped', .1, -1)]:
            with self.assertRaises(ValueError): t.update_matrix(method, rate, damping)
        for x in [np.nan, 101.]:
            with self.assertRaises(ValueError): t.logit_losses(x)

    def test_invalid_states_and_steps(self):
        for steps in [True, -1, 1001, .1]:
            with self.assertRaises(ValueError): t.trajectory('damped', steps)
        for initial in [(1,), (np.inf, 0), (11, 0)]:
            with self.assertRaises(ValueError): t.trajectory('damped', initial=initial)


class Wasserstein(unittest.TestCase):
    def test_point_masses(self):
        close(w.transport([0], [1], [2], [1])[0], 2.)
        close(w.dual_certificate([0], [1], [2], [1])['dual'], 2.)

    def test_independent_coupling(self):
        cost, coupling = w.transport([0, 2], [.25, .75], [1, 3], [.5, .5])
        close(coupling, [[.25, 0.], [.25, .5]])
        self.assertAlmostEqual(cost, 1.)

    def test_marginals(self):
        _, c = w.transport([-2, 0, 3], [.2, .5, .3], [-1, 4], [.6, .4])
        close(c.sum(1), [.2, .5, .3]); close(c.sum(0), [.6, .4])

    def test_random_primal_dual(self):
        rng = np.random.default_rng(92)
        for _ in range(20):
            x, y = rng.uniform(-3, 3, (2, 6)); p, q = rng.dirichlet(np.ones(6), size=2)
            primal, _ = w.transport(x, p, y, q); d = w.dual_certificate(x, p, y, q)
            close([d['cdf_cost'], d['dual']], primal, atol=2e-14)

    def test_lipschitz_certificate(self):
        d = w.dual_certificate([-3, 1], [.2, .8], [0, 2], [.7, .3])
        distances = abs(d['grid'][:, None]-d['grid'])
        self.assertTrue(np.all(abs(d['potential'][:, None]-d['potential']) <= distances+1e-14))

    def test_weak_linear_critic(self):
        x, p, y, q = np.array([-1, 1]), np.array([.5, .5]), np.array([0]), np.array([1])
        self.assertEqual(x@p-y@q, 0)
        self.assertAlmostEqual(w.transport(x, p, y, q)[0], 1.)

    def test_duplicate_and_zero_mass(self):
        close(w.measure([1, -1, 1, 4], [.2, .5, .3, 0])[1], [.5, .5, 0])
        self.assertAlmostEqual(w.transport([1, -1, 1], [.2, .5, .3], [0], [1])[0], 1.)

    def test_equal_distributions(self):
        cost, _ = w.transport([1, 0], [.7, .3], [0, 1], [.3, .7])
        self.assertEqual(cost, 0.)

    def test_symmetry_scaling_shift(self):
        x, y, p = np.array([-2., 1.]), np.array([-1., 3.]), [.4, .6]
        cost = w.transport(x, p, y, p)[0]
        close(w.transport(y, p, x, p)[0], cost)
        close(w.transport(2*x+1, p, 2*y+1, p)[0], 2*cost)

    def test_triangle(self):
        a, b, c = [-2, 1], [-1, 3], [0, 2]
        p = [.3, .7]
        self.assertLessEqual(w.transport(a, p, c, p)[0], w.transport(a, p, b, p)[0]+w.transport(b, p, c, p)[0]+1e-14)

    def test_soft_counterexample(self):
        result = w.soft_linear_critic()
        close([result['weight'], result['gap'], result['penalized'], result['true_w1']], [-1.1, 2.2, 2.1, 2.])

    def test_soft_optimum_stationary(self):
        theta, penalty = 1.3, 4.
        optimum = w.soft_linear_critic(theta, penalty)['weight']
        objective = lambda x: -x[0]*theta-penalty*(abs(x[0])-1)**2
        close(finite_difference(objective, [optimum]), 0., atol=1e-9)
        self.assertGreater(objective([optimum]), objective([-1.]))

    def test_soft_large_lambda_limit(self):
        low, high = w.soft_linear_critic(2., 1.), w.soft_linear_critic(2., 100.)
        self.assertLess(high['gap']-2, low['gap']-2)
        self.assertGreater(abs(high['weight']), 1.)

    def test_linear_training_constraints_and_lag(self):
        h = np.asarray(w.train_linear())
        self.assertTrue(np.all(abs(h[:, 2]) <= 1))
        close(h[:, 4], abs(h[:, 1]))
        self.assertLess(h[:, 3].min(), 0.)
        close(w.train_linear(1)[-1][1:3], [1.975, -.5])

    def test_measure_boundaries(self):
        for x, p in [([], []), ([0], [.9]), ([np.nan], [1]), ([11], [1]), ([0, 1], [-1, 2])]:
            with self.assertRaises(ValueError): w.measure(x, p)

    def test_control_boundaries(self):
        for theta, penalty in [(0, 10), (1, 0), (np.nan, 1)]:
            with self.assertRaises(ValueError): w.soft_linear_critic(theta, penalty)
        for steps in [True, -1, 1001, .1]:
            with self.assertRaises(ValueError): w.train_linear(steps)


if __name__ == '__main__':
    unittest.main()
