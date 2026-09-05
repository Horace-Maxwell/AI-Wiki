"""Independent exact-enumeration and high-precision distribution checks."""
from collections import defaultdict
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
import itertools
import math
import unittest
from test_sample_articles import example


def enumerated_counts(n, p):
    result = defaultdict(F)
    for sequence in itertools.product(range(len(p)), repeat=n):
        counts = tuple(sequence.count(i) for i in range(len(p)))
        result[counts] += math.prod((p[i] for i in sequence), start=F(1))
    return result


def decimal_poisson(mu, limit):
    term = (-mu).exp()
    values = [term]
    for k in range(1, limit + 1):
        term *= mu / k
        values.append(term)
    return values


class CountProcessArticleChecks(unittest.TestCase):
    def test_multinomial_against_all_ordered_sequences(self):
        pmf = example('categorical-multinomial')['multinomial_pmf']
        for a in range(5):
            for b in range(5-a):
                p = (F(a, 4), F(b, 4), F(4-a-b, 4))
                for n in range(7):
                    distribution = enumerated_counts(n, p)
                    self.assertEqual(sum(distribution.values()), 1)
                    for counts, probability in distribution.items():
                        self.assertEqual(pmf(n, counts, p), probability)

    def test_count_moments_and_relabeling_from_enumeration(self):
        pmf = example('categorical-multinomial')['multinomial_pmf']
        n, p = 4, (F(1, 2), F(1, 3), F(1, 6))
        distribution = enumerated_counts(n, p)
        mean = [sum(c[i]*w for c, w in distribution.items()) for i in range(3)]
        self.assertEqual(mean, [n*x for x in p])
        covariance = [[sum((c[i]-mean[i])*(c[j]-mean[j])*w
                           for c, w in distribution.items())
                       for j in range(3)] for i in range(3)]
        for i in range(3):
            self.assertEqual(sum(covariance[i]), 0)
            for j in range(3):
                self.assertEqual(covariance[i][j], n*((p[i] if i == j else 0)-p[i]*p[j]))
        for omitted in range(3):
            i, j = [v for v in range(3) if v != omitted]
            determinant = covariance[i][i]*covariance[j][j]-covariance[i][j]**2
            self.assertEqual(determinant, n**2*math.prod(p))
            self.assertGreater(determinant, 0)
        for permutation in itertools.permutations(range(3)):
            for counts, probability in distribution.items():
                self.assertEqual(pmf(n, [counts[i] for i in permutation],
                                     [p[i] for i in permutation]), probability)
        # Joining the last two categories must produce the binomial marginal.
        for first_count in range(n+1):
            mass = sum(w for c, w in distribution.items() if c[0] == first_count)
            self.assertEqual(mass, F(math.comb(n, first_count), 2**n))

    def test_multinomial_support_and_parameter_contract(self):
        pmf = example('categorical-multinomial')['multinomial_pmf']
        self.assertEqual(pmf(0, (0,), (1,)), 1)
        self.assertEqual(pmf(100, (100, 0), (1, 0)), 1)
        self.assertEqual(pmf(100, (99, 1), (1, 0)), 0)
        self.assertEqual(pmf(2, (-1, 3), (F(1, 2), F(1, 2))), 0)
        self.assertEqual(pmf(2, (1, 2), (F(1, 2), F(1, 2))), 0)
        for args in [(-1, (0,), (1,)), (1, (1,), (0,)), (1, (), ()),
                     (1, (1,), (-1,)), (1, (1.0,), (1,)), (True, (1,), (1,))]:
            with self.assertRaises(ValueError):
                pmf(*args)
        with self.assertRaises(TypeError):
            pmf(1, (1, 0), (.5, .5))

    def test_poisson_logmass_against_decimal_recurrence(self):
        logpmf = example('exponential-poisson')['poisson_logpmf']
        with localcontext() as ctx:
            ctx.prec = 80
            for mu in (D('0.125'), D(2), D(20), D(100)):
                for k, probability in enumerate(decimal_poisson(mu, 180)):
                    self.assertAlmostEqual(logpmf(k, float(mu)), float(probability.ln()), delta=2e-11)
        self.assertEqual(logpmf(-1, 2), -math.inf)
        self.assertEqual(logpmf(0, 0), 0)
        self.assertEqual(logpmf(1, 0), -math.inf)
        for args in [(1.2, 1), (True, 1), (1, -1), (1, math.nan),
                     (1, math.inf), (1, 1_000_001), (1_000_001, 1)]:
            with self.assertRaises(ValueError):
                logpmf(*args)

    def test_poisson_finite_sum_with_independent_tail_bound(self):
        logpmf = example('exponential-poisson')['poisson_logpmf']
        with localcontext() as ctx:
            ctx.prec = 80
            for mean, cutoff in ((1, 10), (5, 30), (20, 60)):
                mu = D(mean)
                values = decimal_poisson(mu, 500)
                tail = sum(values[cutoff+1:])
                # Successive omitted ratios are <= mu/(cutoff+2).
                bound = values[cutoff+1]/(1-mu/D(cutoff+2))
                self.assertLessEqual(tail, bound)
                self.assertGreaterEqual(tail, values[cutoff+1])
                result = math.fsum(math.exp(logpmf(k, mean)) for k in range(cutoff+1))
                self.assertAlmostEqual(result, float(sum(values[:cutoff+1])), delta=5e-14)
                self.assertGreaterEqual(result, 1-float(bound)-5e-14)
                self.assertLessEqual(result, 1+5e-14)

    def test_exponential_cdf_against_quadrature_and_decimal(self):
        cdf = example('exponential-poisson')['exponential_cdf']
        # Composite Simpson integration is independent of the CDF implementation.
        for rate, end in ((5., .1), (.25, 2.), (2., 1.)):
            steps = 4000
            h = end/steps
            density = lambda x: rate*math.exp(-rate*x)
            integral = h/3*(density(0)+density(end)+math.fsum(
                (4 if i % 2 else 2)*density(i*h) for i in range(1, steps)))
            self.assertAlmostEqual(cdf(end, rate), integral, delta=2e-14)
        with localcontext() as ctx:
            ctx.prec = 80
            for x in (D('1e-15'), D('0.1'), D(3)):
                exact = 1-(-D(5)*x).exp()
                self.assertTrue(math.isclose(cdf(float(x), 5), float(exact),
                                             rel_tol=2e-15, abs_tol=1e-30))
        self.assertEqual(cdf(-math.inf, 2), 0)
        self.assertEqual(cdf(math.inf, 2), 1)

    def test_exponential_memorylessness_units_and_quantile_boundaries(self):
        ns = example('exponential-poisson')
        cdf, quantile = ns['exponential_cdf'], ns['exponential_quantile']
        for rate, s, t in itertools.product((.25, 1., 2.), (0., .25, 1.), (0., .1, .5)):
            conditional_survival = (1-cdf(s+t, rate))/(1-cdf(s, rate))
            self.assertAlmostEqual(conditional_survival, 1-cdf(t, rate), delta=5e-15)
            self.assertAlmostEqual(cdf(t, rate), cdf(t/60, rate*60), places=14)
        self.assertAlmostEqual(quantile(.5, 2), math.log(2)/2)
        self.assertEqual(quantile(1, 2), math.inf)
        self.assertEqual(quantile(0, 2), 0)
        for rate in (0, -1, math.inf, math.nan):
            with self.assertRaises(ValueError): cdf(1, rate)
            with self.assertRaises(ValueError): quantile(.5, rate)
        for q in (-.1, 1.1, math.nan):
            with self.assertRaises(ValueError): quantile(q, 2)
        with self.assertRaises(ValueError): cdf(math.nan, 2)

    def test_counterexample_mixture_has_mean_two_variance_three(self):
        with localcontext() as ctx:
            ctx.prec = 80
            mixed = [(a+b)/2 for a, b in zip(decimal_poisson(D(1), 200),
                                             decimal_poisson(D(3), 200))]
            mean = sum(D(k)*p for k, p in enumerate(mixed))
            variance = sum((D(k)-mean)**2*p for k, p in enumerate(mixed))
            self.assertAlmostEqual(float(mean), 2, places=14)
            self.assertAlmostEqual(float(variance), 3, places=14)
            # Repeating one count across two windows gives variance 8, not 4.
            single = decimal_poisson(D(2), 200)
            repeated_variance = sum((D(2*k)-4)**2*p for k, p in enumerate(single))
            self.assertAlmostEqual(float(repeated_variance), 8, places=14)


if __name__ == '__main__':
    unittest.main()
