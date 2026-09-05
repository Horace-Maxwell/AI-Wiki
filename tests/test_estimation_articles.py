"""Independent finite-sample and integral checks for authored MLE/MAP examples."""
from fractions import Fraction as F
import itertools
import math
import random
import unittest
from test_sample_articles import example


def simpson(f,a,b,n=600):
    step=(b-a)/n
    return step/3*(f(a)+f(b)+sum((4 if i%2 else 2)*f(a+i*step) for i in range(1,n)))


class EstimationArticleChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mle=example('maximum-likelihood')
        cls.map=example('map-estimation')

    def test_bernoulli_maximum_and_sampling_moments_by_exact_sequences(self):
        mle=self.mle['bernoulli_mle']
        for n in range(1,8):
            for p in [F(0),F(1,4),F(1,2),F(3,4),F(1)]:
                first=F(0);centered=F(0)
                for bits in itertools.product((0,1),repeat=n):
                    estimate=mle(sum(bits),n)
                    mass=math.prod(p if bit else 1-p for bit in bits)
                    first+=mass*estimate
                    centered+=mass*(estimate-p)**2
                    selected=math.prod(estimate if bit else 1-estimate for bit in bits)
                    for candidate in [F(k,8) for k in range(9)]:
                        self.assertGreaterEqual(selected,math.prod(candidate if bit else 1-candidate for bit in bits))
                self.assertEqual(first,p)
                self.assertEqual(centered,p*(1-p)/n)
        winners,value=self.mle['grid_bernoulli_mle'](1,2,[F(1,4),F(3,4)])
        self.assertEqual(winners,[F(1,4),F(3,4)])
        self.assertEqual(value,F(3,16))

    def test_gaussian_fit_against_direct_likelihood_and_first_derivatives(self):
        mle=self.mle['gaussian_mle'];rng=random.Random(741)
        for n in range(2,8):
            for _ in range(12):
                data=[F(rng.randrange(-9,10),3) for _ in range(n)]
                if len(set(data))==1:continue
                mean,variance=mle(data)
                def loglik(mu,v):
                    return sum(-math.log(2*math.pi*float(v))/2-float((x-mu)**2/v)/2 for x in data)
                optimum=loglik(mean,variance)
                for shift,scale in itertools.product([F(-2),F(-1,3),F(0),F(1,3),F(2)],[F(1,4),F(1,2),F(1),F(2),F(4)]):
                    self.assertGreaterEqual(optimum+1e-12,loglik(mean+shift,variance*scale))
                self.assertEqual(sum((x-mean)/variance for x in data),0)
                self.assertEqual(sum((x-mean)**2 for x in data)-n*variance,0)
        for data in [[],[2],[2,2],[F(1,3)]*4,[1.,2.]]:
            with self.assertRaises(ValueError):mle(data)
        for args in [(0,0),(2,1),(-1,2),(True,2),(1,2.)]:
            with self.assertRaises(ValueError):self.mle['bernoulli_mle'](*args)

    def test_normal_variance_bias_by_independent_joint_density_integration(self):
        mle=self.mle['gaussian_mle']
        # For independent N(0,1) observations, integrate the estimator against the
        # product density, rather than substituting a variance identity.
        def outer(x):
            def inner(y):
                if x==y:return 0.0  # zero-scatter algebraic extension on a null set
                variance=mle([F(x),F(y)])[1]
                return float(variance)*math.exp(-(x*x+y*y)/2)/(2*math.pi)
            return simpson(inner,-8,8,160)
        self.assertAlmostEqual(simpson(outer,-8,8,160),.5,places=10)

    def test_beta_mode_classification_against_density_shapes(self):
        mode=self.map['beta_mode_report']
        for a,b in [(2,2),(2,5),(5,3),(F(3,2),4)]:
            kind,points=mode(a,b);self.assertEqual(kind,'interior');p=points[0]
            kernel=lambda x:float(x)**float(a-1)*(1-float(x))**float(b-1)
            for x in [F(i,200) for i in range(1,200)]:
                self.assertGreaterEqual(kernel(p)+1e-14,kernel(x))
        self.assertEqual(mode(1,1),('flat',()))
        self.assertEqual(mode(1,4),('finite-boundary',(0,)))
        self.assertEqual(mode(4,1),('finite-boundary',(1,)))
        self.assertEqual(mode(F(1,2),2),('unbounded-boundary',(0,)))
        self.assertEqual(mode(2,F(1,2)),('unbounded-boundary',(1,)))
        self.assertEqual(mode(F(1,2),F(1,2)),('unbounded-boundary',(0,1)))
        for a,b in [(F(1,2),F(1,2)),(F(1,2),2)]:
            kernel=lambda x:x**float(a-1)*(1-x)**float(b-1)
            self.assertGreater(kernel(1e-8),kernel(1e-4))
        arcsine=lambda x:1/math.sqrt(x*(1-x))
        self.assertLess(arcsine(.5),arcsine(.4))
        for a,b in [(0,2),(-1,2),(2,0),(2.,3)]:
            with self.assertRaises(ValueError):mode(a,b)

    def test_beta_posterior_moments_and_prediction_by_polynomial_integration(self):
        a,b=self.map['beta_posterior'](3,4,2,2)
        self.assertEqual((a,b),(5,3))
        kernel=lambda p:p**4*(1-p)**2
        normalizer=simpson(kernel,0,1,1000)
        self.assertAlmostEqual(normalizer,1/105,places=12)
        mean=simpson(lambda p:p*kernel(p),0,1,1000)/normalizer
        second=simpson(lambda p:p*p*kernel(p),0,1,1000)/normalizer
        self.assertAlmostEqual(mean,5/8,places=10)
        self.assertAlmostEqual(second,5/12,places=10)
        self.assertGreater(second,mean**2)
        self.assertNotAlmostEqual(second,(2/3)**2,places=6)
        for prior in [(1,1),(2,3),(F(1,2),F(1,2))]:
            self.assertEqual(self.map['beta_posterior'](0,0,*prior),prior)

    def test_posterior_coordinate_mode_by_transformed_density(self):
        density=lambda p:105*p**4*(1-p)**2
        logistic=lambda eta:1/(1+math.exp(-eta))
        transformed=lambda eta:density(logistic(eta))*logistic(eta)*(1-logistic(eta))
        eta_new=math.log(5/3);eta_old=math.log(2)
        for eta in [i/20 for i in range(-100,101)]:
            self.assertGreaterEqual(transformed(eta_new)+1e-14,transformed(eta))
        self.assertGreater(transformed(eta_new),transformed(eta_old))
        eps=1e-5
        self.assertAlmostEqual((transformed(eta_new+eps)-transformed(eta_new-eps))/(2*eps),0,places=8)
        self.assertGreater(density(2/3),density(5/8))

    def test_gaussian_map_against_completed_square_and_objective_scaling(self):
        fit=self.map['gaussian_location_map'];rng=random.Random(742)
        for n in range(0,7):
            for _ in range(12):
                data=[F(rng.randrange(-5,6)) for _ in range(n)]
                noise=F(rng.randrange(1,5));prior=F(rng.randrange(1,5));prior_mean=F(rng.randrange(-2,3))
                point,variance=fit(data,noise,prior,prior_mean)
                objective=lambda w:sum((y-w)**2/(2*noise) for y in data)+(w-prior_mean)**2/(2*prior)
                for delta in [F(-2),F(-1,3),F(0),F(1,4),F(3)]:
                    self.assertEqual(objective(point+delta)-objective(point),delta**2/(2*variance))
                if n:
                    zero_point,_=fit(data,noise,prior)
                    penalty=noise/(n*prior)
                    averaged=lambda w:sum((y-w)**2 for y in data)/(2*n)+penalty*w*w/2
                    for delta in [F(-1),F(0),F(1)]:
                        self.assertEqual(averaged(zero_point+delta),noise/n*(sum((y-zero_point-delta)**2/(2*noise) for y in data)+(zero_point+delta)**2/(2*prior)))
        self.assertEqual(fit([2,4],1,1),(2,F(1,3)))
        for v,t in [(0,1),(1,0),(-1,1),(1,-1)]:
            with self.assertRaises(ValueError):fit([2,4],v,t)


if __name__=='__main__':unittest.main()
