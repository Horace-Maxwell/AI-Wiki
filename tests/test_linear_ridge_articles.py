"""Exact optimality, sampling moments and penalty-geometry checks."""
import itertools
import random
import json
import unittest
from pathlib import Path
from fractions import Fraction as F
from test_sample_articles import example


class LinearRidgeChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.linear = example('linear-regression')
        cls.ridge = example('ridge-regression')

    def test_line_residual_geometry_and_global_objective_difference(self):
        rng = random.Random(814)
        fit = self.linear['fit_line']
        for n in range(2,12):
            x = [F(i) for i in range(n)]
            y = [F(rng.randint(-10,10),3) for _ in x]
            b,w = fit(x,y)
            r = [v-b-w*u for u,v in zip(x,y)]
            self.assertEqual(sum(r),0)
            self.assertEqual(sum(u*v for u,v in zip(x,r)),0)
            optimum = sum(v*v for v in r)
            for db,dw in itertools.product([F(-2),F(1,3),F(0),F(3)],repeat=2):
                actual = sum((v-b-db-(w+dw)*u)**2 for u,v in zip(x,y))
                self.assertEqual(actual-optimum,sum((db+dw*u)**2 for u in x))
                self.assertGreaterEqual(actual,optimum)

    def test_line_sampling_unbiasedness_and_covariance_by_all_noise_sequences(self):
        fit = self.linear['fit_line'];x = [0,1,2]
        fitted = [fit(x,[1+2*u+e for u,e in zip(x,noise)])
                  for noise in itertools.product([-1,1],repeat=3)]
        bmean = sum(b for b,w in fitted)/8;wmean = sum(w for b,w in fitted)/8
        self.assertEqual((bmean,wmean),(1,2))
        self.assertEqual(sum((w-wmean)**2 for b,w in fitted)/8,F(1,2))
        self.assertEqual(sum((b-bmean)**2 for b,w in fitted)/8,F(5,6))
        self.assertEqual(sum((b-bmean)*(w-wmean) for b,w in fitted)/8,F(-1,2))
        hetero = [fit(x,[1+2*u+(i+1)*e for i,(u,e) in enumerate(zip(x,noise))])[1]
                  for noise in itertools.product([-1,1],repeat=3)]
        self.assertEqual(sum((w-2)**2 for w in hetero)/8,F(5,2))

    def test_line_offsets_units_and_nonidentifiability(self):
        fit = self.linear['fit_line'];x,y = [1,2,3],[2,2,5]
        b,w = fit(x,y)
        self.assertEqual(fit([10**20+v for v in x],y),(b-w*10**20,w))
        self.assertEqual(fit([100*v for v in x],y),(b,w/100))
        self.assertEqual(fit(x,[v+7 for v in y]),(b+7,w))
        for a,c in [([],[]),([1],[2]),([2,2],[1,3]),([1,2],[1]),([1.,2.],[2,3])]:
            with self.assertRaises(ValueError):fit(a,c)

    def test_ridge_all_gradients_and_completed_square(self):
        rng = random.Random(626);fit = self.ridge['ridge_fit']
        for n,d in [(1,3),(2,5),(4,2),(5,5),(8,3)]:
            X = [[F(rng.randint(-3,3)) for _ in range(d)] for _ in range(n)]
            y = [F(rng.randint(-7,7)) for _ in range(n)]
            for lam in [F(1,3),F(2),F(7)]:
                b,w = fit(X,y,lam)
                r = [b+sum(a*c for a,c in zip(row,w))-v for row,v in zip(X,y)]
                self.assertEqual(sum(r),0)
                for j in range(d):
                    self.assertEqual(sum(row[j]*error for row,error in zip(X,r))+lam*w[j],0)
                base = (sum(e*e for e in r)+lam*sum(c*c for c in w))/2
                for _ in range(5):
                    delta = [F(rng.randint(-5,5),3) for _ in range(d)]
                    db = F(rng.randint(-3,3))
                    changed = [e+db+sum(a*c for a,c in zip(row,delta)) for row,e in zip(X,r)]
                    actual = (sum(e*e for e in changed)+lam*sum((a+c)**2 for a,c in zip(w,delta)))/2
                    expected = (sum((db+sum(a*c for a,c in zip(row,delta)))**2 for row in X)+lam*sum(c*c for c in delta))/2
                    self.assertEqual(actual-base,expected)
                    self.assertGreaterEqual(actual,base)

    def test_ridge_spectral_filter_and_sampling_variance(self):
        # Centered orthogonal columns have squared singular values 8 and 2.
        X = [[2,0],[-2,0],[0,1],[0,-1]];w0 = [F(3),F(-2)]
        fit = self.ridge['ridge_fit']
        for lam in [F(1),F(2),F(6)]:
            y = [sum(F(a)*b for a,b in zip(row,w0)) for row in X]
            b,w = fit(X,y,lam)
            self.assertEqual(b,0)
            self.assertEqual(w,(F(8,1)/(8+lam)*3,F(2,1)/(2+lam)*-2))
            samples = [fit(X,[v+e for v,e in zip(y,noise)],lam)[1]
                       for noise in itertools.product([-1,1],repeat=4)]
            for j,eigenvalue in enumerate([8,2]):
                center = sum(v[j] for v in samples)/16
                self.assertEqual(center,w[j])
                actual = sum((v[j]-center)**2 for v in samples)/16
                self.assertEqual(actual,F(eigenvalue)/(eigenvalue+lam)**2)

    def test_ridge_duplicate_features_and_equivalent_penalty(self):
        fit = self.ridge['ridge_fit'];y = [-2,2]
        for copies in range(1,6):
            for lam in [F(1),F(2),F(5)]:
                b,w = fit([[-1]*copies,[1]*copies],y,lam)
                self.assertEqual(len(set(w)),1)
                merged = fit([[-1],[1]],y,lam/copies)[1][0]
                self.assertEqual(sum(w),merged)
        self.assertNotEqual(sum(fit([[-1,-1],[1,1]],y,2)[1]),fit([[-1],[1]],y,2)[1][0])

    def test_ridge_translation_rescaling_and_input_contracts(self):
        fit = self.ridge['ridge_fit'];X = [[1,2],[3,1],[2,5]];y = [2,5,8]
        b,w = fit(X,y,2)
        self.assertEqual(fit([[a+10,c-3] for a,c in X],[v+7 for v in y],2),(b+7-10*w[0]+3*w[1],w))
        scaled = fit([[100*a,100*c] for a,c in X],y,20000)
        self.assertEqual(scaled,(b,tuple(c/100 for c in w)))
        self.assertEqual(fit(X,[9,9,9],2),(9,(0,0)))
        for data,target,lam in [([],[],1),([[]],[1],1),([[1],[2,3]],[1,2],1),([[1]],[],1),([[1]],[1],0),([[1]],[1],-1),([[1.]],[1],1)]:
            with self.assertRaises(ValueError):fit(data,target,lam)

    def test_regression_figure_values_against_exact_fits(self):
        data = json.loads((Path(__file__).resolve().parents[1]/'src/data/regression-illustration.json').read_text())
        line = data['line']
        xs,ys = zip(*line['training'])
        self.assertEqual(self.linear['fit_line'](xs,ys),(line['intercept'],line['slope']))
        self.assertEqual(sum(ys)/len(ys),line['baseline'])
        self.assertEqual(line['heldout'],[4,5])
        self.assertEqual(len(data['ridge']),33)
        for row in data['ridge']:
            lam = F(str(row['penalty']))
            if lam==0:
                self.assertEqual((row['single'],row['duplicated']),(2,2))
                continue
            single = self.ridge['ridge_fit']([[-1],[1]],[-2,2],lam)[1][0]
            duplicated = sum(self.ridge['ridge_fit']([[-1,-1],[1,1]],[-2,2],lam)[1])
            self.assertAlmostEqual(row['single'],float(single),places=15)
            self.assertAlmostEqual(row['duplicated'],float(duplicated),places=15)


if __name__=='__main__':unittest.main()
