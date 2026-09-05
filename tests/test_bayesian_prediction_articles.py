"""Independent kernel, integration and urn checks for Bayesian prediction articles."""
from fractions import Fraction as F
import itertools
import math
import unittest
from test_sample_articles import example


def simpson(f,lo,hi,n=1600):
    step=(hi-lo)/n
    return step/3*(f(lo)+f(hi)+sum((4 if j%2 else 2)*f(lo+j*step) for j in range(1,n)))


def beta_density_integer(p,a,b):
    return F(math.factorial(a+b-1),math.factorial(a-1)*math.factorial(b-1))*p**(a-1)*(1-p)**(b-1)


def dirichlet_density_integer(p,alpha):
    normalizer=F(math.factorial(sum(alpha)-1),math.prod(math.factorial(x-1) for x in alpha))
    return normalizer*math.prod(x**(a-1) for x,a in zip(p,alpha))


class BayesianPredictionArticleChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.conjugate=example('conjugate-priors')
        cls.predictive=example('posterior-predictive')

    def test_beta_update_against_normalized_density_ratios(self):
        update=self.conjugate['beta_update']
        for a,b,s,f in [(2,2,3,1),(3,2,0,4),(1,4,2,0),(2,3,0,0)]:
            aa,bb=map(int,update(a,b,s,f))
            ratios=[]
            for p in [F(1,7),F(1,3),F(1,2),F(4,5)]:
                unnormalized=beta_density_integer(p,a,b)*p**s*(1-p)**f
                ratios.append(unnormalized/beta_density_integer(p,aa,bb))
            self.assertTrue(all(r==ratios[0] for r in ratios))
            integral=simpson(lambda p: float(beta_density_integer(p,a,b))*p**s*(1-p)**f,0,1)
            self.assertAlmostEqual(integral,float(ratios[0]),places=10)
        old=F(99,100**2*101);new=F(198,101**2*102)
        self.assertGreater(new,old)
        self.assertEqual(new/old,F(20000,10302))

    def test_dirichlet_updates_match_density_product(self):
        alpha=(1,2,1);counts=(2,0,3)
        updated=tuple(map(int,self.conjugate['dirichlet_update'](alpha,counts)))
        ratios=[]
        for p in [(F(1,3),)*3,(F(1,4),F(1,4),F(1,2)),(F(1,5),F(3,5),F(1,5))]:
            kernel=dirichlet_density_integer(p,alpha)*math.prod(x**n for x,n in zip(p,counts))
            ratios.append(kernel/dirichlet_density_integer(p,updated))
        self.assertTrue(all(value==ratios[0] for value in ratios))
        self.assertEqual(updated,(3,2,4))
        self.assertEqual(F(updated[1],sum(updated)),F(2,9))

    def test_gamma_poisson_exposure_update_by_direct_integration(self):
        update=self.conjugate['gamma_poisson_update']
        counts=(1,4);exposures=(1,2)
        a,b=update(2,1,counts,exposures)
        # Prior Gamma(2, rate=1) density lambda*exp(-lambda), multiplied by
        # the two original Poisson PMFs, with no posterior expression inserted.
        def joint(rate):
            prior=rate*math.exp(-rate)
            likelihood=math.prod(math.exp(-t*rate)*(t*rate)**y/math.factorial(y)
                                 for y,t in zip(counts,exposures))
            return prior*likelihood
        evidence=simpson(joint,0,20,8000)
        mean=simpson(lambda x:x*joint(x),0,20,8000)/evidence
        second=simpson(lambda x:x*x*joint(x),0,20,8000)/evidence
        self.assertAlmostEqual(mean,float(a/b),places=10)
        self.assertAlmostEqual(second-mean**2,float(a/b**2),places=10)
        # Rescale hours to half-hours: lambda_new=lambda_old/2 and Gamma rate doubles.
        scaled=update(2,2,counts,(2,4))
        self.assertEqual(scaled,(7,8))
        self.assertEqual(scaled[0]/scaled[1],(a/b)/2)

    def test_sequential_updates_and_input_domains(self):
        beta=self.conjugate['beta_update'];gamma=self.conjugate['gamma_poisson_update']
        self.assertEqual(beta(*beta(2,2,1,1),2,0),beta(2,2,3,1))
        self.assertEqual(gamma(*gamma(2,1,(1,),(1,)),(4,),(2,)),gamma(2,1,(1,4),(1,2)))
        self.assertEqual(gamma(2,1,(),()),(2,1))
        self.assertEqual(beta(F(1,2),F(1,2),0,1),(F(1,2),F(3,2)))
        for args in [(0,2,1,1),(2,-1,1,1),(2,2,-1,0),(2,2,True,0),(2.,2,1,1)]:
            with self.assertRaises(ValueError):beta(*args)
        for args in [(2,1,(1,),(0,)),(2,1,(1,2),(1,)),(2,1,(1.5,),(1,))]:
            with self.assertRaises(ValueError):gamma(*args)
        with self.assertRaises(ValueError):self.conjugate['dirichlet_update']((1,),(1,))
        with self.assertRaises(ValueError):self.conjugate['dirichlet_update']((1,2),(1,))

    def test_predictive_pmf_against_direct_mixture_integration(self):
        pmf=self.predictive['predictive_pmf']
        for m in range(7):
            mass=pmf(m,5,3)
            for k,probability in enumerate(mass):
                integrand=lambda p: math.comb(m,k)*p**k*(1-p)**(m-k)*105*p**4*(1-p)**2
                self.assertAlmostEqual(simpson(integrand,0,1),float(probability),places=10)
        self.assertEqual(pmf(4,5,3),[F(x,66) for x in (3,10,18,21,14)])

    def test_predictive_recurrence_against_exhaustive_urn_paths(self):
        pmf=self.predictive['predictive_pmf']
        for a,b in [(F(1),F(1)),(F(1,2),F(3,2)),(F(5),F(3))]:
            for m in range(7):
                mass=[F(0)]*(m+1)
                for bits in itertools.product((0,1),repeat=m):
                    probability=F(1);successes=0
                    for i,bit in enumerate(bits):
                        probability *= (a+successes)/(a+b+i) if bit else (b+i-successes)/(a+b+i)
                        successes += bit
                    mass[successes]+=probability
                self.assertEqual(mass,pmf(m,a,b))
                mean=sum(k*p for k,p in enumerate(mass))
                variance=sum((k-mean)**2*p for k,p in enumerate(mass))
                self.assertEqual(self.predictive['predictive_moments'](m,a,b),(mean,variance))

    def test_future_dependence_and_discrete_interval(self):
        # Integrate P(B1=B2=1 | p)=p^2 under the Beta(5,3) posterior.
        joint=simpson(lambda p:p*p*105*p**4*(1-p)**2,0,1)
        covariance=joint-(5/8)**2
        self.assertAlmostEqual(covariance,5/192,places=10)
        self.assertAlmostEqual(covariance/(15/64),1/9,places=10)
        mu=F(5,8)
        plugin=[F(math.comb(4,k))*mu**k*(1-mu)**(4-k) for k in range(5)]
        var=sum((k-4*mu)**2*p for k,p in enumerate(plugin))
        self.assertEqual(var,F(15,16))
        pmf=self.predictive['predictive_pmf'];quantile=self.predictive['quantile']
        mass=pmf(4,5,3)
        self.assertEqual((quantile(mass,F(1,20)),quantile(mass,F(19,20))),(1,4))
        self.assertEqual(sum(mass[1:]),F(21,22))
        self.assertGreater(sum(mass[1:]),F(9,10))
        self.assertEqual(pmf(1,5,3),[1-mu,mu])

    def test_predictive_empty_sample_and_invalid_inputs(self):
        pmf=self.predictive['predictive_pmf'];moments=self.predictive['predictive_moments']
        self.assertEqual(pmf(0,2,3),[1]);self.assertEqual(moments(0,2,3),(0,0))
        for args in [(-1,2,3),(True,2,3),(2001,2,3),(4,0,3),(4,2,-3),(4,2.,3)]:
            with self.assertRaises(ValueError):pmf(*args)
        with self.assertRaises(ValueError):self.predictive['quantile'](pmf(4,2,3),F(3,2))


if __name__=='__main__':unittest.main()
