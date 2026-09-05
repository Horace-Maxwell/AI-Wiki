"""Independent optimality and numerical checks for two regression articles."""
from fractions import Fraction as F
import itertools
import math
import random
import unittest

from test_sample_articles import example


def exact_two_feature_lasso(x, y, penalty):
    """Enumerate active/sign patterns with exact rational linear solves, not CD."""
    n = len(y)
    means = [sum(F(row[j]) for row in x)/n for j in range(2)]
    mean_y = sum(map(F, y))/n
    xc = [[F(v)-m for v,m in zip(row,means)] for row in x]
    yc = [F(v)-mean_y for v in y]
    gram = [[sum(row[j]*row[k] for row in xc)/n for k in range(2)] for j in range(2)]
    corr = [sum(row[j]*v for row,v in zip(xc,yc))/n for j in range(2)]
    determinant = gram[0][0]*gram[1][1]-gram[0][1]**2
    if not determinant:
        return None
    for signs in itertools.product((-1,0,1), repeat=2):
        active = [j for j in range(2) if signs[j]]
        weights = [F(0),F(0)]
        rhs = [corr[j]-penalty*signs[j] for j in range(2)]
        if len(active) == 1:
            j = active[0]
            weights[j] = rhs[j]/gram[j][j]
        elif len(active) == 2:
            weights = [(rhs[0]*gram[1][1]-rhs[1]*gram[0][1])/determinant,
                       (rhs[1]*gram[0][0]-rhs[0]*gram[0][1])/determinant]
        if any(weights[j]*signs[j] <= 0 for j in active):
            continue
        residual_corr = [corr[j]-sum(gram[j][k]*weights[k] for k in range(2)) for j in range(2)]
        if any(abs(residual_corr[j]) > penalty for j in range(2) if not signs[j]):
            continue
        assert all(residual_corr[j] == penalty*signs[j] for j in active)
        intercept = mean_y-sum(m*w for m,w in zip(means,weights))
        residual = [F(v)-intercept-sum(F(a)*w for a,w in zip(row,weights)) for row,v in zip(x,y)]
        objective = sum(r*r for r in residual)/(2*n)+penalty*sum(map(abs,weights))
        return intercept,weights,objective
    raise AssertionError("no exact KKT sign pattern found")


class LassoLogisticChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lasso = example('lasso')
        cls.logistic = example('logistic-regression')

    def test_lasso_against_rational_sign_pattern_enumeration(self):
        rng = random.Random(26090516)
        checked = 0
        for _ in range(80):
            n = rng.randrange(4,9)
            x = [[rng.randrange(-3,4),rng.randrange(-3,4)] for _ in range(n)]
            y = [rng.randrange(-4,5) for _ in range(n)]
            penalty = F(rng.randrange(1,12),7)
            exact = exact_two_feature_lasso(x,y,penalty)
            if exact is None:
                continue
            b,w,value,violation,_ = self.lasso['lasso_coordinate'](x,y,float(penalty),tol=1e-11)
            self.assertAlmostEqual(b,float(exact[0]),places=8)
            for result,expected in zip(w,exact[1]):
                self.assertAlmostEqual(result,float(expected),places=8)
            self.assertAlmostEqual(value,float(exact[2]),places=10)
            # Reconstruct from the public output and raw data, not solver residuals.
            residual = [v-b-sum(a*c for a,c in zip(row,w)) for row,v in zip(x,y)]
            self.assertLess(abs(sum(residual)/n),1e-9)
            for j,coefficient in enumerate(w):
                correlation = sum(row[j]*r for row,r in zip(x,residual))/n
                if coefficient:
                    self.assertAlmostEqual(correlation,float(penalty)*math.copysign(1,coefficient),places=9)
                else:
                    self.assertLessEqual(abs(correlation),float(penalty)+1e-9)
            self.assertLessEqual(violation,1e-11)
            checked += 1
        self.assertGreaterEqual(checked,70)

    def test_lasso_duplicate_constant_columns_and_units(self):
        fit = self.lasso['lasso_coordinate']
        b,w,value,_,_ = fit([[-1,-1,7],[1,1,7]],[-2,2],.5)
        self.assertEqual(b,0)
        self.assertEqual(w[2],0)
        self.assertAlmostEqual(sum(w[:2]),1.5)
        self.assertAlmostEqual(value,7/8)
        # A distinct coefficient vector has identical predictions and L1 cost.
        alternate = [.75,.75,0]
        alternate_value = sum((v-sum(a*c for a,c in zip(row,alternate)))**2
                              for row,v in zip([[-1,-1,7],[1,1,7]],[-2,2]))/4+.5*sum(map(abs,alternate))
        self.assertEqual(alternate_value,value)
        self.assertEqual(fit([[4],[4],[4]],[1,2,6],.2)[:2],(3.0,[0.0]))
        # Changing a feature's units changes the effective penalty at fixed lambda.
        original = fit([[-1],[1]],[-2,2],.5)
        scaled = fit([[-10],[10]],[-2,2],.5)
        self.assertAlmostEqual(original[1][0],1.5)
        self.assertAlmostEqual(scaled[1][0],.195)
        self.assertNotAlmostEqual(original[1][0],10*scaled[1][0])

    def test_lasso_orthogonal_thresholds_and_validation(self):
        fit = self.lasso['lasso_coordinate']
        x = [(1,0),(-1,0),(0,1),(0,-1)]
        y = [3,-3,.5,-.5]
        for penalty,expected in ((.125,[2.75,.25]),(.25,[2.5,0]),(.5,[2,0]),(1.5,[0,0]),(2,[0,0])):
            self.assertEqual(fit(x,y,penalty)[1],expected)
        for bad in (0,-1,float('inf'),float('nan')):
            with self.assertRaises(ValueError): fit(x,y,bad)
        for bad_x,bad_y in (([],[]),([[]],[1]),([[1],[1,2]],[1,2]),([[math.nan]],[1])):
            with self.assertRaises(ValueError): fit(bad_x,bad_y,.1)
        with self.assertRaises(RuntimeError):
            fit([[0,0],[1,1],[2,3]],[0,2,1],.01,tol=1e-15,max_sweeps=1)

    def test_logistic_gradient_and_hessian_against_finite_differences(self):
        evaluate = self.logistic['value_gradient']
        rng = random.Random(26090517)
        eps = 1e-5
        for _ in range(12):
            a = [[1]+[rng.uniform(-2,2) for _ in range(2)] for _ in range(7)]
            y = [0,1,0,1,1,0,1]
            theta = [rng.uniform(-1,1) for _ in range(3)]
            penalty = rng.choice([0,.1,.7])
            _,gradient = evaluate(a,y,theta,penalty)
            probability = [1/(1+math.exp(-sum(v*t for v,t in zip(row,theta)))) for row in a]
            hessian = [[sum(row[j]*row[k]*p*(1-p) for row,p in zip(a,probability))/len(y)
                        +(penalty if j == k and j > 0 else 0) for k in range(3)] for j in range(3)]
            for j in range(3):
                plus = theta.copy(); minus = theta.copy()
                plus[j] += eps; minus[j] -= eps
                fp,gp = evaluate(a,y,plus,penalty)
                fm,gm = evaluate(a,y,minus,penalty)
                self.assertAlmostEqual(gradient[j],(fp-fm)/(2*eps),places=8)
                for k in range(3):
                    self.assertAlmostEqual(hessian[k][j],(gp[k]-gm[k])/(2*eps),places=8)
            direction = [rng.uniform(-1,1) for _ in range(3)]
            quadratic = sum(direction[j]*hessian[j][k]*direction[k] for j in range(3) for k in range(3))
            self.assertGreaterEqual(quadratic,-1e-12)

    def test_logistic_closed_group_solution_and_independent_bisection(self):
        evaluate = self.logistic['value_gradient']
        fit = self.logistic['fit_logistic']
        x = [[-1]]*4+[[1]]*4
        y = [0,0,0,1,0,1,1,1]
        plain,gradient = evaluate([[1]+row for row in x],y,[0,math.log(3)],0)
        exact_likelihood = (F(1,4)*F(3,4)**3)**2
        self.assertAlmostEqual(plain,-math.log(float(exact_likelihood))/8,places=14)
        self.assertLess(max(map(abs,gradient)),1e-14)
        for penalty in (.01,.1,.7,2):
            lo,hi = 0.0,math.log(3)
            for _ in range(80):
                mid = (lo+hi)/2
                if 1/(1+math.exp(-mid))-.75+penalty*mid > 0:
                    hi = mid
                else:
                    lo = mid
            theta,_,violation,_ = fit(x,y,penalty,tol=1e-11)
            self.assertAlmostEqual(theta[0],0,places=10)
            self.assertAlmostEqual(theta[1],(lo+hi)/2,places=9)
            self.assertLessEqual(violation,1e-11)
        baseline = fit([[],[],[],[]],[0,0,0,1],.1,tol=1e-11)
        self.assertAlmostEqual(baseline[0][0],-math.log(3),places=9)

    def test_logistic_lipschitz_step_decreases_actual_objective(self):
        evaluate = self.logistic['value_gradient']
        a = [[1,-2,1],[1,0,-1],[1,1,2],[1,3,0]]
        y = [0,1,0,1]
        penalty = .3
        bound = sum(v*v for row in a for v in row)/(4*len(y))+penalty
        theta = [2,-3,4]
        for _ in range(30):
            value,gradient = evaluate(a,y,theta,penalty)
            new_theta = [t-g/bound for t,g in zip(theta,gradient)]
            new_value,_ = evaluate(a,y,new_theta,penalty)
            self.assertLessEqual(new_value,value-sum(g*g for g in gradient)/(2*bound)+1e-12)
            theta = new_theta

    def test_logistic_separation_limits_and_extreme_logits(self):
        evaluate = self.logistic['value_gradient']
        losses = [evaluate([[1,-1],[1,1]],[0,1],[0,s],0)[0] for s in (0,1,2,5,10,30)]
        self.assertTrue(all(a > b > 0 for a,b in zip(losses,losses[1:])))
        self.assertLess(losses[-1],1e-12)
        quasi = evaluate([[1,-1],[1,1],[1,0],[1,0]],[0,1,0,1],[0,30],0)[0]
        self.assertGreater(quasi,math.log(2)/2)
        self.assertAlmostEqual(quasi,math.log(2)/2,places=12)
        # Positive finite curvature can coexist with absence of a finite MLE.
        p = 1/(1+math.exp(-10))
        self.assertGreater(p*(1-p),0)
        for z,y in itertools.product((-1000,1000),(0,1)):
            value = self.logistic['binary_loss'](z,y)
            self.assertTrue(math.isfinite(value))
            self.assertEqual(value,0 if (2*y-1)*z > 0 else 1000)
        self.assertEqual(self.logistic['sigmoid'](-1000),0)
        self.assertEqual(self.logistic['sigmoid'](1000),1)

    def test_logistic_public_input_rejections_and_iteration_cap(self):
        fit = self.logistic['fit_logistic']
        for x,y in (([],[]),([[0],[1]],[1,1]),([[0],[1]],[False,True]),
                    ([[0],[1,2]],[0,1]),([[0],[math.inf]],[0,1])):
            with self.assertRaises(ValueError): fit(x,y)
        for penalty in (0,-1,math.inf,math.nan):
            with self.assertRaises(ValueError): fit([[-1],[1]],[0,1],penalty)
        with self.assertRaises(RuntimeError):
            fit([[-1],[1]],[0,1],.1,tol=1e-15,max_steps=1)


if __name__ == '__main__':
    unittest.main()
