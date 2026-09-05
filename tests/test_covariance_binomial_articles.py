"""Independent exact-probability checks for the covariance and Bernoulli articles."""
from fractions import Fraction as F
import itertools
import math
import random
import unittest
from test_sample_articles import example


class CovarianceBinomialArticleChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.covariance = example('covariance-correlation')
        cls.binomial = example('bernoulli-binomial')

    def test_covariance_against_independent_pair_differences(self):
        summary = self.covariance['joint_summary']
        rng = random.Random(621)
        for n in range(1,8):
            for _ in range(12):
                weights = [rng.randrange(1,5) for _ in range(n)]
                total = sum(weights)
                points = [(F(rng.randrange(-8,9),3), F(rng.randrange(-8,9),2), F(w,total)) for w in weights]
                result = summary(points)
                pair_cov = sum(p*q*(x-a)*(y-b)/2 for x,y,p in points for a,b,q in points)
                pair_vx = sum(p*q*(x-a)**2/2 for x,y,p in points for a,b,q in points)
                pair_vy = sum(p*q*(y-b)**2/2 for x,y,p in points for a,b,q in points)
                self.assertEqual(result['covariance'], pair_cov)
                self.assertEqual(result['variance'], (pair_vx,pair_vy))
                self.assertGreaterEqual(pair_vx*pair_vy-pair_cov**2, 0)
                for a,b in [(1,2),(-3,1),(0,4)]:
                    projection_variance = sum(p*(a*x+b*y-a*result['mean'][0]-b*result['mean'][1])**2 for x,y,p in points)
                    self.assertEqual(projection_variance, a*a*pair_vx+2*a*b*pair_cov+b*b*pair_vy)
                transformed = summary([(-2*x+7,3*y-5,p) for x,y,p in points])
                self.assertEqual(transformed['covariance'], -6*pair_cov)
                if result['r'] is not None:
                    self.assertAlmostEqual(transformed['r'], -result['r'], places=14)
                    self.assertLessEqual(abs(result['r']),1)

    def test_unbiased_sample_covariance_by_enumerating_sampling_law(self):
        sample = self.covariance['sample_summary']
        support = [(0,0),(1,2),(2,1)]
        for n in (2,3,4):
            samples = list(itertools.product(support, repeat=n))
            expected_corrected = sum(sample(rows,1)['covariance'] for rows in samples)/len(samples)
            expected_empirical = sum(sample(rows,0)['covariance'] for rows in samples)/len(samples)
            self.assertEqual(expected_corrected,F(1,3))
            self.assertEqual(expected_empirical,F(n-1,3*n))

    def test_covariance_interpretation_counterexamples_and_boundaries(self):
        summary = self.covariance['joint_summary']; sample = self.covariance['sample_summary']
        nonlinear = [(-1,1,F(1,3)),(0,0,F(1,3)),(1,1,F(1,3))]
        self.assertEqual(summary(nonlinear)['r'],0)
        px0 = sum(p for x,y,p in nonlinear if x==0)
        py0 = sum(p for x,y,p in nonlinear if y==0)
        p00 = sum(p for x,y,p in nonlinear if x==0 and y==0)
        self.assertNotEqual(p00,px0*py0)
        self.assertEqual(p00/py0,1)
        self.assertEqual(sample([(0,0),(1,3),(2,2)])['covariance'],F(2,3))
        common = [(z+u,z+v,F(1,8)) for z,u,v in itertools.product((-1,1),repeat=3)]
        self.assertEqual(summary(common)['covariance'],1)
        self.assertEqual(summary(common)['r'],.5)
        self.assertEqual(sample([(-1,-2),(0,0),(1,2)])['r'],1)
        self.assertIsNone(sample([(2,3),(2,4)])['r'])
        self.assertEqual(sample([(2,3),(2,4)])['covariance'],0)
        for points in [[],[(0,0,F(-1))],[(0,0,F(1,2))],[(0.,1,F(1))]]:
            with self.assertRaises(ValueError):summary(points)
        for rows,ddof in [([],0),([(1,2)],1),([(1,2)],2),([(1,2)],True),([(1,2,3)],0)]:
            with self.assertRaises(ValueError):sample(rows,ddof)

    def test_binomial_recurrence_against_all_ordered_sequences(self):
        pmf = self.binomial['binomial_pmf']; ordered = self.binomial['ordered_probability']
        for n in range(9):
            for p in [F(0),F(1),F(1,4),F(1,2),F(2,3)]:
                enumerated = [F(0)]*(n+1)
                for bits in itertools.product((0,1),repeat=n):
                    independent_product = math.prod(p if bit else 1-p for bit in bits)
                    self.assertEqual(ordered(bits,p),independent_product)
                    enumerated[sum(bits)] += independent_product
                result = pmf(n,p)
                self.assertEqual(result,enumerated)
                self.assertEqual(sum(result),1)
                self.assertEqual(sum(k*mass for k,mass in enumerate(result)),n*p)
                self.assertEqual(sum((k-n*p)**2*mass for k,mass in enumerate(result)),n*p*(1-p))
                for k in range(n+1):
                    self.assertEqual(result[k],math.comb(n,k)*p**k*(1-p)**(n-k))
                self.assertEqual(result,pmf(n,1-p)[::-1])

    def test_heterogeneous_trials_against_full_joint_probability(self):
        count = self.binomial['count_pmf']; rng = random.Random(622)
        for n in range(8):
            for _ in range(8):
                probabilities = [F(rng.randrange(7),6) for _ in range(n)]
                expected = [F(0)]*(n+1)
                for bits in itertools.product((0,1),repeat=n):
                    expected[sum(bits)] += math.prod(p if bit else 1-p for bit,p in zip(bits,probabilities))
                actual = count(probabilities)
                self.assertEqual(actual,expected)
                mean = sum(probabilities)
                self.assertEqual(sum(k*q for k,q in enumerate(actual)),mean)
                self.assertEqual(sum((k-mean)**2*q for k,q in enumerate(actual)),sum(p*(1-p) for p in probabilities))

    def test_binomial_countermodels_and_input_contract(self):
        pmf = self.binomial['binomial_pmf']; ordered = self.binomial['ordered_probability']
        without_replacement = [F(0)]*3
        for subset in itertools.combinations(range(4),2):
            without_replacement[sum(i<2 for i in subset)] += F(1,6)
        self.assertEqual(without_replacement,[F(1,6),F(2,3),F(1,6)])
        self.assertNotEqual(without_replacement,pmf(2,F(1,2)))
        dependent = [F(1,2),F(0),F(1,2)]
        self.assertEqual(sum((k-1)**2*q for k,q in enumerate(dependent)),1)
        self.assertNotEqual(dependent,pmf(2,F(1,2)))
        for n,p in [(-1,F(1,2)),(1.5,F(1,2)),(True,F(1,2)),(2,F(-1,2)),(2,F(3,2)),(2,.5)]:
            with self.assertRaises(ValueError):pmf(n,p)
        for bits in [[2],[-1],[True],[1.]]:
            with self.assertRaises(ValueError):ordered(bits,F(1,2))
        self.assertEqual(ordered([],0),1)
        self.assertEqual(ordered([1],0),0)
        self.assertEqual(ordered([0],1),0)

if __name__=='__main__':unittest.main()
