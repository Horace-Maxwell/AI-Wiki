"""Independent change-of-variable, gradient, routing and boundary checks."""
import math
import unittest
import numpy as np
from numpy.testing import assert_allclose as close
import normalizing_flows as n
import realnvp as r
import stylegan as s


def fd(fn, p, h=1e-6):
    answer = np.zeros_like(p, dtype=float)
    for index in np.ndindex(p.shape):
        step = np.zeros_like(p, dtype=float)
        step[index] = h
        answer[index] = (fn(p+step)-fn(p-step))/(2*h)
    return answer


class NormalizingFlows(unittest.TestCase):
    def test_roundtrip(self):
        z = np.linspace(-2, 2, 19)
        close((np.arcsinh(n.generate(z, [.2, -.3]))-.2)*np.exp(.3), z, atol=1e-14)

    def test_density_at_origin(self):
        self.assertAlmostEqual(n.log_density([0], [0, 0])[0], -.5*np.log(2*np.pi))

    def test_density_as_cdf_derivative(self):
        x = np.array([-3., -.4, 0, .8, 4])
        numerical = (n.cdf(x+1e-5, [.3, -.4])-n.cdf(x-1e-5, [.3, -.4]))/2e-5
        close(numerical, np.exp(n.log_density(x, [.3, -.4])), rtol=1e-7, atol=1e-11)

    def test_mass_by_independent_quadrature(self):
        nodes, weights = np.polynomial.legendre.leggauss(300)
        # Integrate in data space, and compare against an independent Gaussian CDF.
        mass = 12*np.dot(weights, np.exp(n.log_density(12*nodes, [.3, -.4])))
        target = np.diff(n.cdf([-12, 12], [.3, -.4]))[0]
        self.assertAlmostEqual(mass, target, places=11)

    def test_all_parameter_gradients(self):
        x, p = np.array([-2., -.1, .3, 1.2]), np.array([.2, -.3])
        close(n.objective(x, p)[1], fd(lambda q: n.objective(x, q)[0], p), atol=1e-9)

    def test_analytic_mle_stationary(self):
        x = np.array([-2., -.1, .3, 1.2])
        close(n.objective(x, n.maximum_likelihood(x))[1], [0, 0], atol=1e-14)

    def test_fitting_matches_mle(self):
        result = n.demo()
        close(result['fit'], result['analytic_mle'], atol=1e-12)
        self.assertLess(result['final_nll'], result['initial_nll'])

    def test_affine_negative_determinant(self):
        value = n.affine_log_density([1, 2], [[-2, 0], [0, .5]], [0, 0])
        self.assertAlmostEqual(value, -.5*(.25+16)-np.log(2*np.pi))

    def test_affine_volume_expansion(self):
        self.assertAlmostEqual(n.affine_log_density([0, 0], [[2, 0], [0, 3]], [0, 0]), -np.log(2*np.pi)-np.log(6))

    def test_square_requires_both_preimages(self):
        x = np.array([.2, 1., 4.])
        single = np.exp(-x/2)/np.sqrt(2*np.pi)/(2*np.sqrt(x))
        close(n.square_density(x), 2*single)

    def test_square_density_cdf(self):
        x, h = 1.3, 1e-5
        derivative = (math.erf(np.sqrt((x+h)/2))-math.erf(np.sqrt((x-h)/2)))/(2*h)
        self.assertAlmostEqual(n.square_density([x])[0], derivative, places=10)

    def test_invalid_and_degenerate_inputs(self):
        for x in ([], [[1]], [np.nan], [1e5]):
            with self.subTest(x=x), self.assertRaises(ValueError):
                n.log_density(x, [0, 0])
        for p in ([0], [0, np.inf], [3, 0], [0, -3]):
            with self.subTest(p=p), self.assertRaises(ValueError):
                n.log_density([0], p)
        with self.assertRaises(ValueError): n.maximum_likelihood([1, 1])
        with self.assertRaises(ValueError): n.generate([10], [0, 1])
        with self.assertRaises(ValueError): n.square_density([0])
        with self.assertRaises(ValueError): n.affine_log_density([0, 0], [[1, 2], [2, 4]], [0, 0])


class RealNVP(unittest.TestCase):
    def setUp(self):
        self.x = np.array([[-.7, .2], [.4, -.3], [1.1, .8]])
        self.p = np.random.default_rng(81).normal(0, .12, (4, 5))

    def test_identity(self):
        y, ld, _ = r.transform(self.x, np.zeros((4, 5)))
        close(y, self.x)
        close(ld, 0)

    def test_single_layer_hand_calculation(self):
        p = np.zeros((4, 5)); p[0] = [0, np.arctanh(.5), .2, .3, -.1]
        y, ld, _ = r.transform([[2, 3]], p)
        close(y, [[2, 3*np.exp(.4)+1.3]])
        close(ld, [.4])

    def test_roundtrip_and_inverse_logdet(self):
        z, ld, _ = r.transform(self.x, self.p)
        restored, inverse_ld, _ = r.transform(z, self.p, inverse=True)
        close(restored, self.x, atol=1e-14)
        close(ld+inverse_ld, 0, atol=1e-14)

    def test_jacobian_determinant_by_differences(self):
        x = self.x[0]
        jac = np.column_stack([(r.transform([x+1e-6*d], self.p)[0][0]-r.transform([x-1e-6*d], self.p)[0][0])/2e-6 for d in np.eye(2)])
        self.assertAlmostEqual(np.linalg.slogdet(jac)[1], r.transform([x], self.p)[1][0], places=8)

    def test_all_twenty_parameter_gradients(self):
        close(r.objective(self.x, self.p)[1], fd(lambda q: r.objective(self.x, q)[0], self.p), atol=2e-9, rtol=1e-7)

    def test_duplicate_batch_mean(self):
        loss, grad = r.objective(self.x, self.p)
        repeated_loss, repeated_grad = r.objective(np.tile(self.x, (2, 1)), self.p)
        self.assertAlmostEqual(loss, repeated_loss)
        close(grad, repeated_grad, atol=1e-14)

    def test_additive_layers_preserve_volume(self):
        self.p[:, :2] = 0
        y, ld, _ = r.transform(self.x, self.p)
        close(ld, 0)
        self.assertGreater(np.linalg.norm(y-self.x), .01)

    def test_alternating_masks_modify_both_coordinates(self):
        p = np.zeros((4, 5)); p[:, 4] = [.1, .2, .3, .4]
        close(r.transform([[0, 0]], p)[0], [[.6, .4]])

    def test_identity_nll(self):
        expected = .5*np.mean(np.sum(self.x**2, axis=1))+np.log(2*np.pi)
        self.assertAlmostEqual(r.objective(self.x, np.zeros((4, 5)))[0], expected)

    def test_training_and_heldout_are_distinct(self):
        result = r.demo()
        self.assertLess(result['training_nll'][-1], result['training_nll'][0]-.3)
        # Preserve the observed generalization failure instead of selecting away bad seeds.
        self.assertGreater(result['heldout_nll_final'], result['heldout_nll_initial'])
        self.assertLess(result['roundtrip_error'], 1e-12)

    def test_finite_limits_and_shapes(self):
        for x in ([], [1, 2], [[np.nan, 0]], [[17, 0]]):
            with self.subTest(x=x), self.assertRaises(ValueError): r.transform(x, self.p)
        for p in (np.zeros(20), np.full((4, 5), np.inf), np.full((4, 5), 4)):
            with self.subTest(shape=np.shape(p)), self.assertRaises(ValueError): r.transform(self.x, p)
        for steps in (-1, 3000, 2.5):
            with self.subTest(steps=steps), self.assertRaises(ValueError): r.fit(self.x, steps)


class StyledGenerator(unittest.TestCase):
    def setUp(self):
        self.p = s.initial()
        self.za = np.array([[-.6, .4], [.3, -.8], [.7, .5]])
        self.zb = np.flip(self.za, axis=0).copy()
        self.noises = s.noise(21, 3)

    def test_all_sixty_one_parameter_gradients(self):
        target = s.forward(s.initial(11), self.za, self.zb, self.noises)[0]
        close(s.objective(self.p, self.za, self.zb, self.noises, target)[1],
              fd(lambda q: s.objective(q, self.za, self.zb, self.noises, target)[0], self.p), atol=3e-8, rtol=3e-6)

    def test_adain_means_and_variance_with_epsilon(self):
        x = np.array([[[1., 2., 3., 5.], [1., 1., 1., 1.]]])
        style = np.array([[2., -3., .4, -.2]])
        y, _ = s.adain(x, style)
        close(y.mean(axis=2), style[:, 2:])
        close(y.var(axis=2), style[:, :2]**2*x.var(axis=2)/(x.var(axis=2)+s.EPS))

    def test_adain_input_gradient(self):
        x = np.array([[[1., 2., 4.], [-1., .2, .4]]])
        style = np.array([[1.2, -.7, .3, .5]])
        dy = np.array([[[.4, .5, -.2], [1., .3, -.6]]])
        _, cache = s.adain(x, style)
        close(s.adain_backward(dy, cache)[0], fd(lambda q: np.sum(s.adain(q, style)[0]*dy), x), atol=1e-9)

    def test_constant_feature_style_scale_gradient_zero(self):
        y, cache = s.adain(np.ones((1, 2, 4)), np.array([[2, 3, .1, .2]]))
        close(y, np.tile(np.array([[[.1], [.2]]]), (1, 1, 4)))
        close(s.adain_backward(np.ones_like(y), cache)[1][:, :2], 0)

    def test_mixing_preserves_first_stage(self):
        pure, a = s.forward(self.p, self.za, self.za, self.noises)
        mixed, b = s.forward(self.p, self.za, self.zb, self.noises)
        close(a['first'], b['first'])
        self.assertGreater(np.linalg.norm(pure-mixed), 1e-4)

    def test_zero_truncation_removes_latent_not_noise(self):
        one = s.forward(self.p, self.za, self.za, self.noises, psi=0)[0]
        two = s.forward(self.p, self.zb, self.zb, self.noises, psi=0)[0]
        close(one, two)
        other_noise = s.forward(self.p, self.za, self.za, s.noise(22, 3), psi=0)[0]
        self.assertGreater(np.linalg.norm(one-other_noise), .01)

    def test_unit_truncation_ignores_anchor(self):
        close(s.forward(self.p, self.za, self.zb, self.noises)[0], s.forward(self.p, self.za, self.zb, self.noises, anchor=[2, -1])[0])

    def test_zero_gains_remove_noise(self):
        self.p[50:54] = 0
        close(s.forward(self.p, self.za, self.zb, self.noises)[0], s.forward(self.p, self.za, self.zb, s.noise(22, 3))[0])

    def test_learned_constant_gradient_nonzero(self):
        target = np.zeros((3, 8))
        self.assertGreater(np.linalg.norm(s.objective(self.p, self.za, self.zb, self.noises, target)[1][6:14]), .01)

    def test_deterministic_supervised_fit(self):
        result = s.demo()
        self.assertLess(result['supervised_mse_half'][-1], result['supervised_mse_half'][0]/10)

    def test_demodulation_iid_variance(self):
        weights = np.arange(1, 13).reshape(2, 2, 3)/10
        style = np.array([2., -.5])
        mod = weights*style[None, :, None]
        result = s.demodulated_weights(weights, style)
        variance = np.sum(mod**2, axis=(1, 2))
        close(np.sum(result**2, axis=(1, 2)), variance/(variance+s.EPS))

    def test_demodulation_correlated_counterexample(self):
        result = s.demodulated_weights(np.ones((2, 2, 3)), [1, 1])
        # Six perfectly correlated unit-variance inputs: Var(sum w_i X)=(sum w_i)^2.
        close(np.sum(result, axis=(1, 2))**2, [36/(6+s.EPS)]*2)
        self.assertGreater(float(np.sum(result[0])**2), 5.9)

    def test_zero_style_demodulation(self):
        close(s.demodulated_weights(np.ones((2, 2, 3)), [0, 0]), 0)

    def test_invalid_shapes_noise_and_truncation(self):
        with self.assertRaises(ValueError): s.unpack(np.zeros(60))
        with self.assertRaises(ValueError): s.unpack(np.full(61, np.nan))
        for psi in (-1, 2, np.nan):
            with self.subTest(psi=psi), self.assertRaises(ValueError): s.forward(self.p, self.za, self.zb, self.noises, psi=psi)
        with self.assertRaises(ValueError): s.forward(self.p, self.za, self.zb, (np.zeros((3, 4)), self.noises[1]))
        with self.assertRaises(ValueError): s.forward(self.p, self.za, self.zb, self.noises, anchor=[np.nan, 0])
        with self.assertRaises(ValueError): s.objective(self.p, self.za, self.zb, self.noises, np.zeros((3, 7)))


if __name__ == '__main__':
    unittest.main(verbosity=2)
