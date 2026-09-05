"""Independent integration and finite sample checks for the two inference articles."""
from fractions import Fraction
import itertools
import math
import unittest
from test_sample_articles import example


def simpson(f, low, high, panels=200):
    step = (high-low)/panels
    # Endpoint values come from an independent polynomial, or use an interior-only
    # density with shapes > 1 and the exact zero limits supplied by the caller.
    total = f(low)+f(high)
    total += sum((4 if i % 2 else 2)*f(low+i*step) for i in range(1,panels))
    return total*step/3


class ProbabilityInferenceArticleChecks(unittest.TestCase):
    def test_beta_against_polynomial_integrals(self):
        logpdf = example('beta-dirichlet')['beta_logpdf']
        for a,b in [(2,2),(2,3),(3,4),(4,3),(5,2)]:
            coefficients = [Fraction((-1)**j*math.comb(b-1,j),a+j) for j in range(b)]
            exact_normalizer = sum(coefficients)
            integral = simpson(lambda x: 0 if x in (0,1) else math.exp(logpdf(x,a,b)),0,1,1000)
            self.assertAlmostEqual(integral,1,places=10)
            for x in [Fraction(1,5),Fraction(1,2),Fraction(3,4)]:
                exact_density = x**(a-1)*(1-x)**(b-1)/exact_normalizer
                self.assertAlmostEqual(math.exp(logpdf(float(x),a,b)),float(exact_density),places=11)
        bounded = simpson(lambda x: math.exp(logpdf(x,2,2)),0.25,0.75)
        self.assertAlmostEqual(bounded,11/16,places=12)

    def test_dirichlet_moments_by_triangle_quadrature(self):
        module = example('beta-dirichlet')
        logpdf = module['dirichlet_logpdf']
        mean,cov = module['dirichlet_moments']((2,3,4))
        # Independent simplex integral: x=u, y=(1-u)v, z=(1-u)(1-v),
        # Jacobian 1-u. The polynomial density is 3360*x*y**2*z**3.
        def integral(powers):
            def outer(u):
                def inner(v):
                    x,y,z = u,(1-u)*v,(1-u)*(1-v)
                    density = 3360*x*y*y*z*z*z
                    return density*(1-u)*math.prod(t**power for t,power in zip((x,y,z),powers))
                return simpson(inner,0,1,120)
            return simpson(outer,0,1,120)
        self.assertAlmostEqual(integral((0,0,0)),1,places=6)
        point = (0.2,0.3,0.5)
        self.assertAlmostEqual(math.exp(logpdf(point,(2,3,4))),3360*.2*.3**2*.5**3,places=11)
        for i in range(3):
            powers=[0]*3;powers[i]+=1
            self.assertAlmostEqual(integral(powers),mean[i],places=6)
            for j in range(3):
                second=powers.copy();second[j]+=1
                self.assertAlmostEqual(integral(second)-mean[i]*mean[j],cov[i][j],places=6)
            self.assertAlmostEqual(sum(cov[i]),0,places=15)
        same_mean,shrunken=module['dirichlet_moments']((20,30,50))
        old_mean,old=module['dirichlet_moments']((2,3,5))
        self.assertEqual(same_mean,old_mean)
        self.assertAlmostEqual(shrunken[0][0]/old[0][0],11/101,places=14)

    def test_dirichlet_domain_and_two_coordinate_law(self):
        module=example('beta-dirichlet');density=module['dirichlet_logpdf']
        for p in [.05,.2,.5,.8,.95]:
            self.assertAlmostEqual(math.exp(density((p,1-p),(2,2))),6*p*(1-p),places=12)
        for coords,alpha in [((0,1),(2,2)),((.2,.7),(2,3)),((.2,.3,.5),(2,3)),
                             ((.2,.8),(0,1)),((.2,.8),(2,float('inf'))),
                             ((float('nan'),.8),(2,3)),((.2,.8),(10001,3))]:
            with self.assertRaises(ValueError):density(coords,alpha)
        self.assertAlmostEqual(math.exp(density((.2,.3,.5),(1,1,1))),2,places=14)

    def test_likelihood_count_by_exhaustive_sequence_enumeration(self):
        loglik=example('likelihood')['bernoulli_loglik']
        for n in range(1,8):
            for p in [Fraction(1,5),Fraction(1,2),Fraction(4,5)]:
                masses=[Fraction(0) for _ in range(n+1)]
                for sequence in itertools.product((0,1),repeat=n):
                    probability=math.prod(p if result else 1-p for result in sequence)
                    h=sum(sequence);masses[h]+=probability
                    self.assertAlmostEqual(math.exp(loglik(h,n,float(p))),float(probability),places=13)
                self.assertEqual(sum(masses),1)
                for h,probability in enumerate(masses):
                    self.assertAlmostEqual(math.exp(loglik(h,n,float(p),counted=True)),float(probability),places=12)
        ratio=math.exp(loglik(3,4,.6)-loglik(3,4,.5))
        self.assertAlmostEqual(ratio,float(Fraction(864,10000)/Fraction(1,16)),places=13)

    def test_likelihood_parameter_relabeling_and_prior_difference(self):
        loglik=example('likelihood')['bernoulli_loglik']
        for p in [.01,.2,.6,.95]:
            eta=math.log(p/(1-p));recovered=1/(1+math.exp(-eta))
            self.assertAlmostEqual(loglik(3,4,p),loglik(3,4,recovered),places=12)
            self.assertNotAlmostEqual(loglik(3,4,p)+math.log(p*(1-p)),loglik(3,4,p),places=6)
        # For one success: independently normalize two polynomial prior*likelihood products.
        posterior_uniform=lambda p: 2*p
        posterior_beta12=lambda p: 6*p*(1-p)
        self.assertAlmostEqual(simpson(posterior_uniform,.5,1),.75,places=14)
        self.assertAlmostEqual(simpson(posterior_beta12,.5,1),.5,places=14)

    def test_likelihood_boundaries_and_support(self):
        module=example('likelihood');bern=module['bernoulli_loglik'];uniform=module['uniform_loglik']
        for n in [0,1,9]:
            self.assertEqual(bern(0,n,0),0)
            self.assertEqual(bern(n,n,1),0)
        self.assertEqual(bern(1,3,0),-math.inf)
        self.assertEqual(bern(1,3,1),-math.inf)
        for args in [(2,1,.5),(0,1,float('nan')),(0,1,-.01),(0,1_000_001,.5),(True,2,.5)]:
            with self.assertRaises(ValueError):bern(*args)
        self.assertEqual(uniform((.2,.8),.7),-math.inf)
        self.assertAlmostEqual(math.exp(uniform((.2,.8),.8)),25/16,places=13)
        self.assertEqual(uniform((.2,.8),.8,closed=False),-math.inf)
        for theta in [.81,.9,1.,2.]:
            self.assertAlmostEqual(math.exp(uniform((.2,.8),theta)),1/theta**2,places=12)
        self.assertGreater(uniform((0,0),.01),uniform((0,0),.1))
        for data,theta in [((),1),((-.1,),1),((float('nan'),),1),((.1,),0)]:
            with self.assertRaises(ValueError):uniform(data,theta)


if __name__=='__main__':
    unittest.main()
