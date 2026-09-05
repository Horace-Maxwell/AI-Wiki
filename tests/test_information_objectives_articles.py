"""Independent probability, high-precision, and gradient checks for information objectives."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
import itertools
import math
import unittest
from test_sample_articles import example


def simplex_grid(denominator):
    return [(F(a, denominator), F(b, denominator), F(denominator-a-b, denominator))
            for a in range(denominator+1) for b in range(denominator-a+1)]


def dec(value):
    if isinstance(value, F):
        return D(value.numerator)/D(value.denominator)
    return D(str(value))


class InformationObjectiveChecks(unittest.TestCase):
    def test_empirical_cross_entropy_from_sequence_likelihood(self):
        ce = example('cross-entropy')['cross_entropy']
        q = (F(1, 2), F(1, 3), F(1, 6))
        p = (F(1, 2), F(1, 4), F(1, 4))
        with localcontext() as ctx:
            ctx.prec = 70
            population = float(-sum(dec(pi)*dec(qi).ln() for pi, qi in zip(p, q)))
            for n in range(1, 6):
                weighted_losses = []
                for sequence in itertools.product(range(3), repeat=n):
                    likelihood = math.prod((q[i] for i in sequence), start=F(1))
                    sample_weight = math.prod((p[i] for i in sequence), start=F(1))
                    empirical = [F(sequence.count(i), n) for i in range(3)]
                    exact_loss = -dec(likelihood).ln()/n
                    computed = ce([float(v) for v in empirical], [float(v) for v in q])
                    self.assertAlmostEqual(computed, float(exact_loss), places=13)
                    weighted_losses.append(float(sample_weight)*computed)
                self.assertAlmostEqual(math.fsum(weighted_losses), population, places=13)

    def test_logits_against_decimal_normalizer_with_extreme_shifts(self):
        logits_ce = example('cross-entropy')['cross_entropy_logits']
        cases = [([.5, .25, .25], [2., -1., 0.]),
                 ([.5, .25, .25], [1e12+2, 1e12-1, 1e12]),
                 ([0., 1.], [1000., -1000.]),
                 ([.2, .8], [-1000., -1001.])]
        with localcontext() as ctx:
            ctx.prec = 80
            for target, logits in cases:
                normalizer = sum(dec(z).exp() for z in logits).ln() if max(logits) < 1e6 else None
                # For a huge common shift, remove it exactly in Decimal first.
                if normalizer is None:
                    m = max(dec(z) for z in logits)
                    expected = sum(dec(w)*(sum((dec(z)-m).exp() for z in logits).ln()
                                             -(dec(v)-m)) for w, v in zip(target, logits))
                else:
                    expected = sum(dec(w)*(normalizer-dec(v)) for w, v in zip(target, logits))
                self.assertAlmostEqual(logits_ce(target, logits), float(expected), delta=2e-12)
        with self.assertRaises(ValueError):
            logits_ce([.5, .5], [1e308, -1e308])

    def test_soft_target_gradient_and_shift_invariance(self):
        loss = example('cross-entropy')['cross_entropy_logits']
        p, z = [.2, .5, .3], [math.log(2), 0., -math.log(2)]
        q = [4/7, 2/7, 1/7]
        for i in range(3):
            left, right = z.copy(), z.copy()
            left[i] -= 1e-6; right[i] += 1e-6
            numeric = (loss(p, right)-loss(p, left))/(2e-6)
            self.assertAlmostEqual(numeric, q[i]-p[i], delta=3e-10)
        self.assertAlmostEqual(loss(p, [2., -1., 0.]),
                               loss(p, [1e12+2, 1e12-1, 1e12]), places=13)
        self.assertAlmostEqual(sum(qi-pi for qi, pi in zip(q, p)), 0, places=14)

    def test_cross_entropy_minimum_soft_labels_and_support(self):
        ns = example('cross-entropy')
        ce, loss = ns['cross_entropy'], ns['cross_entropy_logits']
        p = [.5, .25, .25]
        minimum = ce(p, p)
        self.assertAlmostEqual(minimum, 1.5*math.log(2), places=14)
        for q in simplex_grid(20):
            self.assertGreaterEqual(ce(p, [float(v) for v in q]), minimum-1e-14)
        self.assertEqual(ce([1, 0], [1, 0]), 0)
        self.assertEqual(ce([0, 1], [1, 0]), math.inf)
        self.assertAlmostEqual(ce([.5, .5], [.99, .01]), 2.307610260920796, places=14)
        self.assertAlmostEqual(ce([.99, .01], [.99, .01]), .056001534354847345, places=14)
        for p_bad in ([], [-.1, 1.1], [.2, .2], [math.nan, 1], [math.inf, 0]):
            with self.assertRaises(ValueError): ce(p_bad, [.5, .5])
        with self.assertRaises(ValueError): ce([1], [.5, .5])
        with self.assertRaises(ValueError): loss([1], [math.inf])
        with self.assertRaises(ValueError): loss([1], [1, 2])

    def test_kl_on_rational_grid_against_decimal_log_ratios(self):
        kl = example('kl-divergence')['kl_divergence']
        with localcontext() as ctx:
            ctx.prec = 80
            for p, q in itertools.product(simplex_grid(4), repeat=2):
                computed = kl([float(v) for v in p], [float(v) for v in q])
                if any(pi and not qi for pi, qi in zip(p, q)):
                    self.assertEqual(computed, math.inf)
                else:
                    expected = sum(dec(pi)*(dec(pi)/dec(qi)).ln()
                                   for pi, qi in zip(p, q) if pi)
                    self.assertAlmostEqual(computed, float(expected), delta=3e-15)
                    self.assertGreaterEqual(computed, -1e-15)
        # A positive supported mass divided by a subnormal mass would overflow.
        value = kl([1., 0.], [5e-324, 1.])
        self.assertTrue(math.isfinite(value))
        self.assertAlmostEqual(value, -math.log(5e-324), places=12)

    def test_kl_identity_asymmetry_and_triangle_counterexample(self):
        kl = example('kl-divergence')['kl_divergence']
        ce = example('cross-entropy')['cross_entropy']
        for p, q in itertools.product(simplex_grid(4), repeat=2):
            p, q = [float(v) for v in p], [float(v) for v in q]
            h, d = ce(p, p), kl(p, q)
            if math.isfinite(d): self.assertAlmostEqual(ce(p, q), h+d, places=14)
            else: self.assertEqual(ce(p, q), math.inf)
        p, q = [.75, .25], [.5, .5]
        self.assertAlmostEqual(kl(p, q), .75*math.log(1.5)+.25*math.log(.5), places=14)
        self.assertNotAlmostEqual(kl(p, q), kl(q, p), places=3)
        a, b, c = [.1, .9], [.2, .8], [.4, .6]
        self.assertAlmostEqual(kl(a, c), .22628916118535888, places=14)
        self.assertAlmostEqual(kl(a, b)+kl(b, c), .12820623588418625, places=14)
        self.assertGreater(kl(a, c), kl(a, b)+kl(b, c))
        for bad in ([], [-1, 2], [.2, .2], [math.nan, 1]):
            with self.assertRaises(ValueError): kl(bad, [.5, .5])
        with self.assertRaises(ValueError): kl([1], [.5, .5])

    def test_joint_chain_rule_and_coarsening(self):
        kl = example('kl-divergence')['kl_divergence']
        for offset in range(1, 5):
            rawp = [offset, 3, 4, 2, 7, 1]
            rawq = [2, 5, offset, 6, 3, 4]
            p = [F(v, sum(rawp)) for v in rawp]
            q = [F(v, sum(rawq)) for v in rawq]
            px = [p[2*i]+p[2*i+1] for i in range(3)]
            qx = [q[2*i]+q[2*i+1] for i in range(3)]
            joint = kl([float(v) for v in p], [float(v) for v in q])
            marginal = kl([float(v) for v in px], [float(v) for v in qx])
            conditional = sum(float(px[i])*kl([float(p[2*i+j]/px[i]) for j in range(2)],
                                              [float(q[2*i+j]/qx[i]) for j in range(2)])
                              for i in range(3))
            self.assertAlmostEqual(joint, marginal+conditional, places=14)
            self.assertLessEqual(marginal, joint+1e-14)
            self.assertEqual(kl([1], [1]), 0)

    def test_piecewise_density_integrals_and_coordinate_scaling(self):
        kl = example('kl-divergence')['kl_divergence']
        # Exact masses of constant densities on common intervals.
        widths, pdensity, qdensity = [F(1, 2), F(1, 2)], [F(2), F(0)], [F(1), F(1)]
        p = [width*density for width, density in zip(widths, pdensity)]
        q = [width*density for width, density in zip(widths, qdensity)]
        h = -sum(float(w*f)*math.log(float(f)) for w, f in zip(widths, pdensity) if f)
        cross = -sum(float(w*f)*math.log(float(g)) for w, f, g in zip(widths, pdensity, qdensity) if f)
        divergence = kl([float(v) for v in p], [float(v) for v in q])
        self.assertAlmostEqual(h, -math.log(2), places=14)
        self.assertEqual(cross, 0)
        self.assertAlmostEqual(cross-h, divergence, places=14)
        self.assertEqual(kl([float(v) for v in q], [float(v) for v in p]), math.inf)
        for scale in (F(1, 1000), F(3), F(1000)):
            scaled_widths = [v*scale for v in widths]
            scaled_p = [v/scale for v in pdensity]
            scaled_q = [v/scale for v in qdensity]
            transformed_h = -sum(float(w*f)*math.log(float(f))
                                 for w, f in zip(scaled_widths, scaled_p) if f)
            transformed_kl = sum(float(w*f)*math.log(float(f/g))
                                 for w, f, g in zip(scaled_widths, scaled_p, scaled_q) if f)
            self.assertAlmostEqual(transformed_h, h+math.log(float(scale)), places=13)
            self.assertAlmostEqual(transformed_kl, divergence, places=14)
        self.assertAlmostEqual(-float(F(1, 4)*4)*math.log(4), -math.log(4), places=14)


if __name__ == '__main__':
    unittest.main()
