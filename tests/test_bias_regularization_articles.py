"""Independent distribution, optimality and spectral checks for learning theory."""
from fractions import Fraction as F
from itertools import product
from math import comb
from pathlib import Path
import json
import random
import unittest
from test_sample_articles import example


class BiasRegularizationChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bias = example('bias-variance')
        cls.reg = example('regularization')

    def test_binomial_weighted_oracle_and_training_dependence(self):
        # A count distribution is independent of the article's ordered enumeration.
        for n,mu,a in product(range(1,7),[F(-2),F(0),F(1,2)],[F(0),F(1,3),F(1)]):
            r = self.bias['experiment'](n,mu,a)
            outcomes = [(F(comb(n,k),2**n),a*(mu+F(2*k-n,n))) for k in range(n+1)]
            mean = sum(p*v for p,v in outcomes)
            var = sum(p*(v-mean)**2 for p,v in outcomes)
            self.assertEqual(r['mean'],mean)
            self.assertEqual(r['variance'],var)
            self.assertEqual(r['bias2'],(a-1)**2*mu**2)
            self.assertEqual(r['variance'],a*a/n)
            self.assertEqual(r['test'],1+(a-1)**2*mu**2+a*a/n)
            self.assertEqual(r['train'],1-F(1,n)+(1-a)**2*(mu*mu+F(1,n)))
            self.assertEqual(r['test']-r['train'],2*a/n)

    def test_oracle_optimum_by_completed_square(self):
        for n,mu in product(range(1,6),[F(0),F(1,2),F(4),F(-3)]):
            a0 = mu*mu/(mu*mu+F(1,n))
            best = self.bias['experiment'](n,mu,a0)['test']
            for a in [F(0),F(1,7),F(1,3),F(3,4),F(1)]:
                value = self.bias['experiment'](n,mu,a)['test']
                self.assertEqual(value-best,(mu*mu+F(1,n))*(a-a0)**2)
                self.assertGreaterEqual(value,best)

    def test_general_conditional_identity_and_seed_total_variance(self):
        # Unequal input probabilities, heteroskedastic outputs and a random seed.
        fit_weights = [F(1,4),F(3,4)]
        rows = [(F(2,5),F(3),F(1),[[F(1),F(3)],[F(4),F(6)]]),
                (F(3,5),F(-1),F(2),[[F(-4),F(-2)],[F(0),F(2)]])]
        risk = decomposed = F(0)
        for px,f,noise,fits in rows:
            m = sum(p*sum(v)/2 for p,v in zip(fit_weights,fits))
            var = sum(p*(v-m)**2/2 for p,vals in zip(fit_weights,fits) for v in vals)
            seedvar = sum(p*sum((v-sum(vals)/2)**2 for v in vals)/2
                          for p,vals in zip(fit_weights,fits))
            datavar = sum(p*(sum(vals)/2-m)**2 for p,vals in zip(fit_weights,fits))
            self.assertEqual(var,seedvar+datavar)
            decomposed += px*(noise**2+(m-f)**2+var)
            risk += sum(px*p*(f+sign*noise-v)**2/4
                        for p,vals in zip(fit_weights,fits) for v in vals for sign in [-1,1])
        self.assertEqual(risk,decomposed)

    def test_bias_input_boundaries(self):
        run = self.bias['experiment']
        for args in [(0,0,0),(13,0,0),(True,0,0),(2,.5,1),(2,1,-1),(2,1,F(3,2))]:
            with self.assertRaises(ValueError):run(*args)
        self.assertEqual(run(1,0,1)['train'],0)
        self.assertEqual(run(1,0,1)['test'],2)

    def test_illustration_against_enumerated_distribution(self):
        rows = json.loads((Path(__file__).resolve().parents[1]/'src/data/bias-illustration.json').read_text())
        self.assertEqual(len(rows),3)
        for row in rows:
            values = {key:F(*pair) for key,pair in row.items()}
            calculated = self.bias['experiment'](2,F(1,2),values['shrink'])
            for key in ['noise','bias2','variance','test']:
                self.assertEqual(values[key],calculated[key])

    def test_penalty_optimality_by_kkt_and_objective_perturbations(self):
        rng = random.Random(938)
        for _ in range(30):
            z = [F(rng.randint(-6,6),2) for _ in range(3)]
            h = [F(rng.randint(1,8),3) for _ in range(3)]
            lam = F(rng.randint(0,9),3)
            for kind in ['l1','l2']:
                w = self.reg['penalized'](z,h,lam,kind)
                for v,c,target in zip(w,h,z):
                    grad = c*(v-target)
                    if kind=='l2':self.assertEqual(grad+lam*v,0)
                    elif v==0:self.assertLessEqual(abs(grad),lam)
                    else:self.assertEqual(grad+lam*(1 if v>0 else -1),0)
                def obj(values):
                    data = sum(c*(v-target)**2 for v,c,target in zip(values,h,z))/2
                    penalty = sum(v*v for v in values)/2 if kind=='l2' else sum(abs(v) for v in values)
                    return data+lam*penalty
                for delta in product([F(-1),F(0),F(1,7)],repeat=3):
                    self.assertGreaterEqual(obj([v+d for v,d in zip(w,delta)]),obj(w))

    def test_penalty_monotonicity_on_nonconvex_discrete_candidates(self):
        # This tests the global-minimum argument without using a convex solver.
        candidates = [(F(12),F(0)),(F(3),F(1)),(F(6),F(2)),(F(1),F(3)),(F(0),F(9))]
        previous = None
        for lam in [F(0),F(1,10),F(1,2),F(1),F(2),F(5),F(10)]:
            best = min(L+lam*R for L,R in candidates)
            choices = [(L,R) for L,R in candidates if L+lam*R==best]
            if previous:
                for old,new in product(previous,choices):
                    self.assertGreaterEqual(new[0],old[0])
                    self.assertLessEqual(new[1],old[1])
            for L,R in choices:
                self.assertEqual(L,min(a for a,b in candidates if b<=R))
            previous = choices

    def test_actual_steps_against_closed_spectral_filters_and_mismatch(self):
        run = self.reg['early_steps']
        for eta,t in product([F(1,16),F(1,8),F(1,4)],range(9)):
            z,h = [F(3),F(-2),F(0)],[F(1),F(4),F(2)]
            actual = run(z,h,eta,t)
            closed = tuple((1-(1-eta*c)**t)*v for v,c in zip(z,h))
            self.assertEqual(actual,closed)
        w = run([3,1],[1,4],F(1,8),2)
        self.assertEqual(w,(F(45,64),F(3,4)))
        self.assertEqual([c*(z/v-1) for c,z,v in zip([1,4],[3,1],w)],[F(49,15),F(4,3)])

    def test_unit_changes_and_adaptive_decay_are_not_scalar_invariants(self):
        fit = self.reg['penalized']
        z,h = [F(3),F(-2)],[F(1),F(4)]
        for c in [F(2),F(10)]:
            # u=w/c changes curvature by c^2 and L1/L2 coefficients by c/c^2.
            for kind,power in [('l1',1),('l2',2)]:
                w = fit(z,h,2,kind)
                u = fit([v/c for v in z],[c*c*v for v in h],2*c**power,kind)
                self.assertEqual(tuple(c*v for v in u),w)
        eta,lam = F(1,10),F(1,2)
        coupled = tuple(1-eta*lam*m for m in [1,2])
        decoupled = (1-eta*lam,)*2
        self.assertEqual(coupled,(F(19,20),F(9,10)))
        self.assertEqual(decoupled,(F(19,20),F(19,20)))
        self.assertNotEqual(coupled,decoupled)

    def test_regularizer_input_contract_and_threshold_boundary(self):
        fit,run = self.reg['penalized'],self.reg['early_steps']
        for args in [([],[],1,'l2'),([1],[0],1,'l2'),([1],[1,2],1,'l1'),([1],[1],-1,'l2'),([1],[1],1,'other'),([1.],[1],1,'l2')]:
            with self.assertRaises(ValueError):fit(*args)
        for eta,t in [(0,1),(F(1,2),1),(F(1,8),-1),(F(1,8),True)]:
            with self.assertRaises(ValueError):run([3,1],[1,4],eta,t)
        self.assertEqual(fit([3,1],[1,4],4,'l1'),(0,0))
        self.assertEqual(fit([3,1],[1,4],4,'l2'),(F(3,5),F(1,2)))


if __name__=='__main__':unittest.main()
