import contextlib
from fractions import Fraction as F
import io
from math import cos,pi,sqrt
from pathlib import Path
import re
import unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'spectral-clustering.mdx').read_text()


def bridge_graph(a=F(3),b=F(1,10)):
    W=[[F(0) for _ in range(6)] for _ in range(6)]
    for group in ((0,1,2),(3,4,5)):
        for i in group:
            for j in group:
                if i != j:W[i][j]=a
    W[2][3]=W[3][2]=b
    return W


def escape_cost(W,A):
    """Conditional one-step random-walk escape from both blocks."""
    n=len(W); degree=[sum(map(F,row)) for row in W]
    A=set(A);B=set(range(n))-A
    def escape(group,other):
        vol=sum(degree[i] for i in group)
        return sum((degree[i]/vol*sum((F(W[i][j])/degree[i] for j in other),F(0))
                    for i in group),F(0))
    return escape(A,B)+escape(B,A)


class SpectralArticles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.code=re.findall(r'```python\n(.*?)\n```',article_text('en'),re.S)[0]
        ns={'__name__':'article_example'};exec(cls.code,ns)
        cls.fit=staticmethod(ns['spectral_bisection'])

    def test_bilingual_program_and_stdout(self):
        self.assertEqual(self.code,re.findall(r'```python\n(.*?)\n```',article_text('zh'),re.S)[0])
        out=io.StringIO()
        with contextlib.redirect_stdout(out):exec(self.code,{'__name__':'__main__'})
        for lang in ('en','zh'):
            expected=re.findall(r'```text\n(.*?)\n```',article_text(lang),re.S)[0]
            self.assertEqual(out.getvalue().strip(),expected.strip())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',article_text(lang)),
                             ['intuition','theory','implementation','limitations','exercises','research'])

    def test_analytic_path_spectra_and_vectors(self):
        for n in range(2,9):
            W=[[int(abs(i-j)==1) for j in range(n)] for i in range(n)]
            a=self.fit(W)
            for k,(lam,v) in enumerate(zip(a['eigenvalues'],a['eigenvectors'])):
                self.assertAlmostEqual(lam,1-cos(pi*k/(n-1)),places=11)
                expected=[sqrt(sum(W[i]))*cos(pi*k*i/(n-1)) for i in range(n)]
                norm=sqrt(sum(t*t for t in expected));expected=[t/norm for t in expected]
                alignment=sum(t*s for t,s in zip(expected,v))
                self.assertAlmostEqual(abs(alignment),1,places=10)
            self.assertLess(a['residual'],1e-10)
            self.assertLess(a['orthogonality'],1e-10)
            self.assertLessEqual(a['rotations'],100*n*n)
            costs=[escape_cost(W,range(t)) for t in range(1,n)]
            self.assertEqual(a['ncut'],min(costs))

    def test_two_triangles_analytic_quotient(self):
        for b in (F(1,100),F(1,10),F(1),F(3)):
            a=self.fit(bridge_graph(b=b))
            # (12+2b) lambda^2 - (18+5b) lambda + 2b = 0.
            B=float(18+5*b);C=float(2*b);A=float(12+2*b)
            expected=2*C/(B+sqrt(B*B-4*A*C))
            self.assertAlmostEqual(a['eigenvalues'][1],expected,places=11)
            self.assertEqual(a['groups'],((0,1,2),(3,4,5)))
            self.assertEqual(a['ncut'],2*b/(18+b))
            self.assertEqual(a['ncut'],escape_cost(bridge_graph(b=b),a['groups'][0]))
        a=self.fit(bridge_graph())
        self.assertEqual(len(a['cuts']),3) # Equal-valued endpoints are not split.
        self.assertAlmostEqual(sum(float(d)*s for d,s in zip(a['degree'],a['scores'])),0,places=10)

    def test_discrete_gap_and_every_returned_sweep(self):
        W=[[0,4,2,2,1],[4,0,2,7,4],[2,2,0,7,4],[2,7,7,0,1],[1,4,4,1,0]]
        a=self.fit(W);all_cuts=[]
        for mask in range(1,1<<5):
            if not mask&1 or mask==31:continue
            group=tuple(i for i in range(5) if mask>>i&1)
            all_cuts.append((escape_cost(W,group),group))
        self.assertEqual(min(all_cuts),(F(17,16),(0,1,4)))
        self.assertEqual(a['groups'],((0,1,3),(2,4)))
        self.assertEqual(a['ncut'],F(1156,1075))
        self.assertGreater(a['ncut'],min(all_cuts)[0])
        for row in a['cuts']:
            self.assertEqual(row['ncut'],escape_cost(W,row['groups'][0]))
            self.assertLessEqual(a['eigenvalues'][1],float(row['ncut'])+1e-10)
        self.assertEqual(a['ncut'],min(row['ncut'] for row in a['cuts']))

    def test_scaling_reordering_and_preservation(self):
        W=bridge_graph();snapshot=[row[:] for row in W];a=self.fit(W)
        self.assertEqual(W,snapshot)
        b=self.fit([[7*w for w in row] for row in W])
        self.assertEqual(a['groups'],b['groups']);self.assertEqual(a['ncut'],b['ncut'])
        for u,v in zip(a['eigenvalues'],b['eigenvalues']):self.assertAlmostEqual(u,v,places=11)
        order=[2,5,0,3,1,4];b=self.fit([[W[i][j] for j in order] for i in order])
        self.assertEqual({frozenset(order[i] for i in g) for g in b['groups']},set(map(frozenset,a['groups'])))

    def test_invalid_and_ambiguous_spectra(self):
        invalid=[[],[[0]],[[0,1],[1]],[[0,True],[True,0]],[[0,1.0],[1.0,0]],
                 [[0,-1],[-1,0]],[[1,1],[1,0]],[[0,1],[2,0]],[[0,0],[0,0]],
                 [[0,F(1,10**7)],[F(1,10**7),0]],[[0,10**7],[10**7,0]],[[0]*11 for _ in range(11)]]
        for W in invalid:
            with self.assertRaises(ValueError):self.fit(W)
        for W in ([[int(i!=j) for j in range(3)] for i in range(3)],
                  bridge_graph(a=F(10**6),b=F(1,10**6))):
            with self.assertRaises(ArithmeticError):self.fit(W)


if __name__=='__main__':unittest.main()
