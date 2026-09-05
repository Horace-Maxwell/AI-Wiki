"""Check authored matrix examples against independent constructions and identities."""
from fractions import Fraction
import itertools
import math
import random
import unittest
from test_sample_articles import example


def transpose(a): return list(map(list,zip(*a)))
def mm(a,b): return [[sum(x*y for x,y in zip(row,col)) for col in zip(*b)] for row in a]
def mv(a,v): return [sum(x*y for x,y in zip(row,v)) for row in a]
def norm(v): return math.hypot(*v)
def exact_det(a):
    total=Fraction(0);n=len(a)
    for order in itertools.permutations(range(n)):
        inversions=sum(order[i]>order[j] for i in range(n) for j in range(i+1,n))
        total+=(-1)**inversions*math.prod(a[i][order[i]] for i in range(n))
    return total

class MatrixArticleChecks(unittest.TestCase):
    def test_orthogonality_preserves_inner_products(self):
        check=example('orthogonal-matrices')['check_orthogonal']; rng=random.Random(410)
        for _ in range(100):
            angle=rng.uniform(-math.pi,math.pi);c,s=math.cos(angle),math.sin(angle)
            reflection=rng.choice([-1,1]);q=[[c,-s*reflection],[s,c*reflection]]
            self.assertTrue(check(q)[0])
            x=[rng.uniform(-3,3) for _ in range(2)];y=[rng.uniform(-3,3) for _ in range(2)]
            self.assertAlmostEqual(sum(a*b for a,b in zip(mv(q,x),mv(q,y))),sum(a*b for a,b in zip(x,y)),places=12)
        with self.assertRaises(ValueError):check([[1,0],[0,1],[0,0]])
        self.assertFalse(check([[1.01,0],[0,1]])[0])

    def test_elimination_against_permutation_definition(self):
        determinant=example('determinants')['determinant'];rng=random.Random(411)
        for n in range(1,6):
            for _ in range(20):
                a=[[Fraction(rng.randrange(-3,4),rng.choice([1,2,3])) for _ in range(n)] for _ in range(n)]
                self.assertEqual(determinant(a),exact_det(a))
                self.assertEqual(determinant(transpose(a)),determinant(a))
                if n>1:
                    swapped=[a[1],a[0]]+a[2:]
                    self.assertEqual(determinant(swapped),-determinant(a))

    def test_power_iteration_on_known_rotated_modes(self):
        power=example('eigenvalues')['power_iteration'];rng=random.Random(412)
        for _ in range(60):
            angle=rng.uniform(-math.pi,math.pi);c,s=math.cos(angle),math.sin(angle)
            dominant=rng.choice([-4.,4.]);q=[[c,-s],[s,c]]
            a=mm(mm(q,[[dominant,0],[0,1.]]),transpose(q))
            start=[c-.3*s,s+.3*c]
            value,v,residual=power(a,start)
            self.assertAlmostEqual(value,dominant,places=10)
            self.assertLessEqual(norm([x-value*y for x,y in zip(mv(a,v),v)]),1e-10)
        with self.assertRaises(ValueError):power([[1.]], [0.])

    def test_spectral_pairs_trace_and_determinant(self):
        eigen=example('spectral-theorem')['symmetric_eigen2'];rng=random.Random(413)
        for _ in range(120):
            a,b,d=[rng.uniform(-5,5) for _ in range(3)];values,q=eigen(a,b,d)
            matrix=[[a,b],[b,d]]
            self.assertAlmostEqual(sum(values),a+d,places=12)
            self.assertAlmostEqual(math.prod(values),a*d-b*b,places=11)
            for k,value in enumerate(values):
                vector=[row[k] for row in q]
                self.assertLess(norm([x-value*y for x,y in zip(mv(matrix,vector),vector)]),1e-11)
            restored=mm(mm(q,[[values[0],0],[0,values[1]]]),transpose(q))
            self.assertLess(max(abs(x-y) for r,s in zip(matrix,restored) for x,y in zip(r,s)),1e-11)

    def test_tall_svd_by_exact_gram_invariants(self):
        svd=example('svd')['svd_two_columns'];rng=random.Random(414)
        for _ in range(120):
            m=rng.randrange(2,9);a=[[rng.randrange(-4,5) for _ in range(2)] for _ in range(m)]
            gram=mm(transpose(a),a)
            determinant=gram[0][0]*gram[1][1]-gram[0][1]**2
            if determinant==0:
                with self.assertRaises(ValueError):svd(a)
                continue
            u,values,vt=svd(a)
            self.assertAlmostEqual(sum(s*s for s in values),gram[0][0]+gram[1][1],places=9)
            self.assertAlmostEqual(math.prod(values)**2,determinant,places=8)
            for basis in [mm(transpose(u),u),mm(vt,transpose(vt))]:
                for i in range(2):
                    for j in range(2):self.assertAlmostEqual(basis[i][j],float(i==j),places=10)
            restored=mm([[row[k]*values[k] for k in range(2)] for row in u],vt)
            self.assertLess(max(abs(x-y) for r,s in zip(a,restored) for x,y in zip(r,s)),1e-10)
            rank1=[[row[0]*values[0]*vt[0][j] for j in range(2)] for row in u]
            self.assertAlmostEqual(sum((x-y)**2 for r,s in zip(a,rank1) for x,y in zip(r,s)),values[1]**2,places=9)

    def test_rank_one_pseudoinverse_conditions_and_minimum_norm(self):
        pinv=example('pseudoinverse')['rank_one_pinv'];rng=random.Random(415)
        for _ in range(100):
            u=[rng.randrange(-3,4) for _ in range(rng.randrange(1,5))]
            v=[rng.randrange(-3,4) for _ in range(rng.randrange(1,5))]
            a,b=pinv(u,v)
            self.assertEqual(mm(mm(a,b),a),a);self.assertEqual(mm(mm(b,a),b),b)
            self.assertEqual(transpose(mm(a,b)),mm(a,b));self.assertEqual(transpose(mm(b,a)),mm(b,a))
            target=[rng.randrange(-3,4) for _ in u];x=mv(b,target)
            residual=[p-y for p,y in zip(mv(a,x),target)]
            self.assertEqual(mv(transpose(a),residual),[0]*len(v))
            if len(v)==2 and any(v):
                null=[-v[1],v[0]]
                self.assertEqual(mv(a,null),[0]*len(u))
                self.assertLessEqual(sum(t*t for t in x),sum((t+n)**2 for t,n in zip(x,null)))

    def test_quadratic_gradients_and_skew_invariance(self):
        q=example('quadratic-forms')['quadratic_value_gradient'];rng=random.Random(416)
        for _ in range(60):
            n=rng.randrange(1,5);a=[[rng.uniform(-2,2) for _ in range(n)] for _ in range(n)]
            x=[rng.uniform(-1,1) for _ in range(n)];value,g=q(a,x)
            sym=[[(a[i][j]+a[j][i])/2 for j in range(n)] for i in range(n)]
            self.assertAlmostEqual(q(sym,x)[0],value,places=12)
            self.assertAlmostEqual(q(a,[-3*t for t in x])[0],9*value,places=10)
            for i in range(n):
                plus=x.copy();minus=x.copy();plus[i]+=1e-5;minus[i]-=1e-5
                self.assertAlmostEqual(g[i],(q(a,plus)[0]-q(a,minus)[0])/2e-5,places=8)

    def test_cholesky_recovers_constructed_positive_factors(self):
        cholesky=example('positive-definite')['cholesky'];rng=random.Random(417)
        for n in range(1,7):
            for _ in range(8):
                lower=[[0]*n for _ in range(n)]
                for i in range(n):
                    for j in range(i+1):lower[i][j]=rng.randrange(1,5) if i==j else rng.randrange(-2,3)
                a=mm(lower,transpose(lower));computed=cholesky(a)
                self.assertLess(max(abs(x-y) for r,s in zip(lower,computed) for x,y in zip(r,s)),1e-10)
                for size in range(1,n+1):self.assertGreater(exact_det([r[:size] for r in a[:size]]),0)
        with self.assertRaises(ValueError):cholesky([[1.,.1],[.100001,1.]])

if __name__=='__main__':unittest.main()
