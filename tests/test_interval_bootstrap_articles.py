"""Independent enumeration, score inversion and conditional moment checks."""
import itertools
import math
import unittest
from collections import Counter
from fractions import Fraction as F
from statistics import NormalDist
from test_sample_articles import example


class IntervalBootstrapChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ci = example('confidence-intervals')
        cls.boot = example('bootstrap')

    def test_wilson_boundary_and_score_inversion(self):
        interval = self.ci['wilson']
        for alpha in [.01,.05,.1,.5]:
            z = NormalDist().inv_cdf(1-alpha/2)
            for n in [1,2,20,100,500]:
                self.assertAlmostEqual(interval(0,n,alpha)[1],z*z/(n+z*z))
                self.assertAlmostEqual(interval(n,n,alpha)[0],n/(n+z*z))
                for k in range(n+1):
                    lo,hi = interval(k,n,alpha)
                    self.assertTrue(0<=lo<=hi<=1)
                    reflected = interval(n-k,n,alpha)
                    self.assertAlmostEqual(lo,1-reflected[1])
                    self.assertAlmostEqual(hi,1-reflected[0])
                    for p in [.001,.01,.05,.1,.3,.5,.8,.99,.999]:
                        score = n*(k/n-p)**2/(p*(1-p))
                        self.assertEqual(lo<=p<=hi,score<=z*z)

    def test_coverage_against_ordered_bernoulli_sequences(self):
        # The oracle counts all ordered outcomes and tests the score directly.
        z2 = NormalDist().inv_cdf(.975)**2
        for n in range(1,9):
            for p in [F(1,20),F(1,3),F(1,2),F(4,5)]:
                weight = F(0)
                for bits in itertools.product([0,1],repeat=n):
                    k = sum(bits)
                    score = F(n)*(F(k,n)-p)**2/(p*(1-p))
                    if score<=z2:
                        weight += math.prod(p if b else 1-p for b in bits)
                self.assertEqual(self.ci['coverage'](n,p),weight)
        expected = sum(F(math.comb(20,k))*F(1,20)**k*F(19,20)**(20-k) for k in [0,1,2])
        self.assertEqual(self.ci['coverage'](20,F(1,20)),expected)
        self.assertLess(expected,F(95,100))

    def test_interval_invalid_inputs_and_known_sigma_coverage(self):
        for k,n,a in [(0,0,.05),(1,501,.05),(-1,10,.05),(11,10,.05),(0,10,0),(0,10,math.nan),(0,10,math.inf),(0,2.5,.05)]:
            with self.assertRaises(ValueError):self.ci['wilson'](k,n,a)
        for p in [F(-1),F(2),.5]:
            with self.assertRaises(ValueError):self.ci['coverage'](20,p)
        for alpha in [.01,.05,.1]:
            z = NormalDist().inv_cdf(1-alpha/2)
            for mu,sigma,n in [(0,1,1),(4,3,25),(-8,2,100)]:
                law = NormalDist(mu,sigma/math.sqrt(n))
                self.assertAlmostEqual(law.cdf(mu+z*sigma/math.sqrt(n))-law.cdf(mu-z*sigma/math.sqrt(n)),1-alpha)

    def test_bootstrap_distribution_against_weighted_convolution(self):
        for raw in [[1,2,6],[1,1,6],[-2,0,3,4],[7]]:
            data = tuple(map(F,raw));n = len(data)
            sums = {F(0):F(1)}
            law = {x:F(count,n) for x,count in Counter(data).items()}
            for _ in range(n):
                nxt = {}
                for s,p in sums.items():
                    for x,q in law.items():nxt[s+x] = nxt.get(s+x,F(0))+p*q
                sums = nxt
            values = self.boot['exact_resamples'](data,self.boot['mean'])
            distribution = {v:F(count,len(values)) for v,count in Counter(values).items()}
            self.assertEqual(distribution,{s/n:p for s,p in sums.items()})
            center = sum(data)/n
            self.assertEqual(sum(v*p for v,p in distribution.items()),center)
            self.assertEqual(sum((v-center)**2*p for v,p in distribution.items()),sum((x-center)**2 for x in data)/(n*n))

    def test_maximum_atom_and_uniform_percentile_failure(self):
        for n in range(1,7):
            data = tuple(F(k,n+1) for k in range(1,n+1))
            values = self.boot['exact_resamples'](data,max)
            self.assertEqual(F(values.count(max(data)),len(values)),1-F(n-1,n)**n)
            self.assertLess(self.boot['quantile'](values,F(39,40)),1)
        # Exact endpoint-error survival approaches exp(-t), with no atom at zero.
        for t in [.1,1,2]:
            for n in [1000,10000]:
                self.assertLess(abs((1-t/n)**n-math.exp(-t)),.0004)

    def test_quantiles_duplicates_and_invalid_inputs(self):
        q = self.boot['quantile'];values = [F(1),F(1),F(6)]
        for probability,expected in [(F(0),1),(F(1,3),1),(F(2,3),1),(F(3,4),6),(F(1),6)]:
            self.assertEqual(q(values,probability),expected)
        for data in [[],[F(1)]*7,[1,2,3]]:
            with self.assertRaises(ValueError):self.boot['exact_resamples'](data,max)
        for data,B in [([],10),([F(1)],1),([F(1)],2_000_001),([F(1)],2.5)]:
            with self.assertRaises(ValueError):self.boot['sampled_means'](data,B)
        for values,probability in [([],F(1,2)),([F(1)],F(-1)),([F(1)],F(2))]:
            with self.assertRaises(ValueError):q(values,probability)

    def test_seeded_monte_carlo_matches_exact_variance(self):
        data = tuple(map(F,[1,2,6]));draw = self.boot['sampled_means']
        self.assertEqual(draw(data,100,9),draw(data,100,9))
        for seed in [7,13]:
            values = draw(data,4000,seed)
            center = sum(values)/len(values)
            variance = sum((v-center)**2 for v in values)/(len(values)-1)
            self.assertLess(abs(center-3),F(1,10))
            self.assertLess(abs(variance-F(14,9)),F(1,10))


if __name__=='__main__':unittest.main()
