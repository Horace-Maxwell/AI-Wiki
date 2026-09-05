"""Independent finite probability checks for the two limit-theorem articles."""
from fractions import Fraction as F
import itertools
import json
from pathlib import Path
import math
import unittest
from test_sample_articles import example

class LimitTheoremChecks(unittest.TestCase):
    def test_fair_tail_against_all_binary_sequences(self):
        tail=example('law-large-numbers')['fair_coin_tail']
        for n in range(1,13):
            for epsilon in [F(1,10),F(1,4),F(1,2),F(3,4)]:
                count=sum(abs(F(sum(bits),n)-F(1,2))>=epsilon for bits in itertools.product([0,1],repeat=n))
                exact,bound=tail(n,epsilon)
                self.assertEqual(exact,F(count,2**n));self.assertLessEqual(exact,bound)
        for n,e in [(0,F(1,10)),(2.5,F(1,10)),(2001,F(1,10)),(10,F(0))]:
            with self.assertRaises(ValueError):tail(n,e)

    def test_variance_reduction_and_chebyshev_on_exact_convolutions(self):
        law={-2:F(1,4),1:F(1,2),3:F(1,4)}
        mean=sum(x*p for x,p in law.items());variance=sum((x-mean)**2*p for x,p in law.items())
        sums={0:F(1)}
        for n in range(1,9):
            new={}
            for total,p in sums.items():
                for value,q in law.items():new[total+value]=new.get(total+value,F(0))+p*q
            sums=new
            actual_variance=sum((F(total,n)-mean)**2*p for total,p in sums.items())
            self.assertEqual(actual_variance,variance/n)
            for epsilon in [F(1,4),F(1,2),F(1)]:
                tail=sum(p for total,p in sums.items() if abs(F(total,n)-mean)>=epsilon)
                self.assertLessEqual(tail,variance/(n*epsilon**2))
        # Repeated copies of one random measurement retain its original variance.
        shared_variance=sum((x-mean)**2*p for x,p in law.items())
        self.assertEqual(shared_variance,variance)
        self.assertNotEqual(shared_variance,variance/8)

    def test_binomial_cdf_against_enumerated_weighted_sequences(self):
        compare=example('central-limit-theorem')['compare_binomial_cdf']
        for n in range(1,9):
            for p in [F(1,10),F(1,2),F(2,3)]:
                masses=[F(0)]*(n+1)
                for bits in itertools.product([0,1],repeat=n):
                    probability=math.prod(p if bit else 1-p for bit in bits)
                    masses[sum(bits)]+=probability
                for k in range(-1,n+1):
                    exact,normal=compare(n,p,k)
                    self.assertEqual(exact,sum(masses[:k+1]));self.assertTrue(0<=normal<=1)
                self.assertEqual(sum(k*q for k,q in enumerate(masses)),n*p)
                self.assertEqual(sum((k-n*p)**2*q for k,q in enumerate(masses)),n*p*(1-p))
        for n,p,k in [(0,F(1,2),0),(10,F(0),0),(10,F(1),0),(10,F(1,2),.5)]:
            with self.assertRaises(ValueError):compare(n,p,k)

    def test_figure_data_and_normal_mass_outside_count_support(self):
        compare=example('central-limit-theorem')['compare_binomial_cdf']
        rows=json.loads((Path(__file__).resolve().parents[1]/'src/data/limit-illustration.json').read_text())
        self.assertEqual(sum(len(row['values']) for row in rows),47)
        for row in rows:
            p=F(str(row['p']));n=row['n']
            for point in row['values']:
                k=point['k']
                exact=sum((F(math.comb(n,j))*p**j*(1-p)**(n-j) for j in range(max(k+1,0))),F(0))
                self.assertAlmostEqual(float(exact),point['exact'],places=14)
                direct,normal=compare(n,p,k)
                self.assertEqual(direct,exact)
                self.assertAlmostEqual(normal,point['normal'],places=14)
        exact,normal=compare(30,F(1,100),-1)
        self.assertEqual(exact,0)
        self.assertAlmostEqual(normal,.0710586734113155,places=14)

    def test_characteristic_function_limit_and_finite_sample_failure(self):
        compare=example('central-limit-theorem')['compare_binomial_cdf']
        for t in [.1,1.,2.,3.]:
            target=math.exp(-t*t/2)
            errors=[abs(math.cos(t/math.sqrt(n))**n-target) for n in [100,1000,10000]]
            self.assertGreater(errors[0],errors[1]);self.assertGreater(errors[1],errors[2]);self.assertLess(errors[-1],4e-5)
        exact,normal=compare(30,F(1,100),0)
        self.assertGreater(abs(float(exact)-normal),.09)
        exact,normal=compare(100,F(1,2),60)
        self.assertLess(abs(float(exact)-normal),.0003)

if __name__=='__main__':unittest.main()
