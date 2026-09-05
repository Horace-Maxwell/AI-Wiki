import json
import contextlib
from fractions import Fraction as F
import io
from pathlib import Path
import random
import re
import unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'nmf.mdx').read_text()


def example():
    code = re.search(r'```python\n(.*?)\n```', article_text('en'), re.S).group(1)
    ns = {'__name__': 'article_example'}
    exec(compile(code, 'nmf-article', 'exec'), ns)
    return ns, code


def objective(V, W, H):
    # Build rank-one outer products first, then sum squared entry errors.
    pieces = [[[W[i][a]*H[a][j] for j in range(len(H[0]))]
               for i in range(len(W))] for a in range(len(H))]
    return sum((F(sum(part[i][j] for part in pieces)-V[i][j])**2
                for i in range(len(V)) for j in range(len(V[0]))), F(0))/2


def interpolation_oracle(V, W, H, budget):
    W = [list(map(F,row)) for row in W]
    H = [list(map(F,row)) for row in H]
    coordinates = [(H,a,j) for a in range(len(H)) for j in range(len(H[0]))]
    coordinates += [(W,i,a) for i in range(len(W)) for a in range(len(W[0]))]

    def scalar(matrix, i, j, value):
        old = matrix[i][j]
        matrix[i][j] = value
        result = objective(V,W,H)
        matrix[i][j] = old
        return result

    def violation():
        result = F(0)
        for matrix,i,j in coordinates:
            x = matrix[i][j]
            # Exact symmetric difference differentiates the quadratic exactly.
            g = (scalar(matrix,i,j,x+1)-scalar(matrix,i,j,x-1))/2
            result = max(result, abs(g) if x else max(F(0),-g))
        return result

    losses = [objective(V,W,H)]
    sweeps = 0
    while violation() and sweeps < budget:
        for matrix,i,j in coordinates:
            f0,f1,f2 = [scalar(matrix,i,j,F(t)) for t in range(3)]
            A = (f2-2*f1+f0)/2
            B = f1-f0-A
            self_before = objective(V,W,H)
            if A:
                matrix[i][j] = max(F(0),-B/(2*A))
            else:
                assert B == 0
            assert objective(V,W,H) <= self_before
        sweeps += 1
        losses.append(objective(V,W,H))
    v = violation()
    return {'W':tuple(map(tuple,W)),'H':tuple(map(tuple,H)),
            'losses':tuple(losses),'violation':v,'sweeps':sweeps,
            'status':'stationary' if v == 0 else 'sweep-limit'}


class NMFArticles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns,cls.code = example()

    def test_bilingual_example(self):
        stream=io.StringIO()
        with contextlib.redirect_stdout(stream):self.ns['main']()
        en,zh = article_text('en'),article_text('zh')
        expected=re.search(r'```text\n(.*?)\n```',en,re.S).group(1)+'\n'
        self.assertEqual(stream.getvalue(),expected)
        self.assertEqual(self.code,re.search(r'```python\n(.*?)\n```',zh,re.S).group(1))
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',en,re.S),re.findall(r'\$\$(.*?)\$\$',zh,re.S))
        for text in (en,zh):
            self.assertEqual(re.findall(r'<h2 id="(.*?)">',text),
                ['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(text.count('<details>'),4)
            self.assertEqual(json.loads(text.split('---',2)[1])['review'],'checked')

    def test_three_point_polynomial_oracle(self):
        rng=random.Random(8317)
        cases=0
        for m,n,r in ((1,2,1),(2,2,1),(2,3,2),(3,2,2)):
            for _ in range(3):
                V=[[rng.randrange(4) for _ in range(n)] for _ in range(m)]
                W=[[rng.randrange(3) for _ in range(r)] for _ in range(m)]
                H=[[rng.randrange(3) for _ in range(n)] for _ in range(r)]
                for budget in (0,1,2):
                    got=self.ns['fit_nmf'](V,W,H,budget)
                    self.assertEqual(got,interpolation_oracle(V,W,H,budget))
                    self.assertTrue(all(a>=b for a,b in zip(got['losses'],got['losses'][1:])))
                    cases+=1
        self.assertEqual(cases,36)

    def test_catalogue_and_global_certificates(self):
        V=((4,0,4,2),(0,3,3,3),(4,3,7,5))
        W=((1,0),(0,1),(1,0))
        H=((1,1,1,1),(1,1,1,1))
        got=self.ns['fit_nmf'](V,W,H,3)
        self.assertEqual((got['status'],got['sweeps']),('sweep-limit',3))
        self.assertEqual(got,interpolation_oracle(V,W,H,3))
        self.assertGreater(got['violation'],0)
        certW=((1,0),(0,1),(1,1))
        certH=((4,0,4,2),(0,3,3,3))
        self.assertEqual(objective(V,certW,certH),0)
        cert=self.ns['fit_nmf'](V,certW,certH,0)
        self.assertEqual((cert['status'],cert['losses'],cert['sweeps']),('stationary',(F(0),),0))
        rank_one=self.ns['fit_nmf'](((1,0),(0,1)),((1,),(1,)),((1,1),))
        self.assertEqual(rank_one['losses'],(F(1),F(1,2)))
        self.assertEqual(rank_one['W'],((F(1),),(F(1),)))
        self.assertEqual(rank_one['H'],((F(1,2),F(1,2)),))
        # Cauchy inequality yields error >= 1+(||w||*||h||-1)^2.
        # The returned product reaches the resulting half-error bound 1/2.
        self.assertEqual(objective(((1,0),(0,1)),rank_one['W'],rank_one['H']),F(1,2))

    def test_nonoptimal_stationary_and_reviving_zeros(self):
        bad=self.ns['fit_nmf'](((1,),),((0,),),((0,),))
        self.assertEqual((bad['status'],bad['sweeps'],bad['violation']),('stationary',0,0))
        self.assertEqual(bad['losses'],(F(1,2),))
        for e in (F(1,2),F(1,3),F(1,10)):
            self.assertLess(objective(((1,),),((e,),),((e,),)),bad['losses'][0])
        revived=self.ns['fit_nmf'](((2,),),((1,),),((0,),))
        self.assertEqual((revived['H'],revived['W'],revived['losses'][-1]),(((F(2),),),((F(1),),),0))
        zero=self.ns['fit_nmf'](((0,0),),((1,2),),((3,1),(4,2)))
        self.assertEqual(zero['losses'][-1],0)

    def test_coordinate_boundary_and_flatness(self):
        V=((3,),(1,))
        W=[[F(1),F(0)],[F(2),F(2)]]
        H=[[F(9)],[F(1)]]
        # First H coordinate sees excluded residual (3,-1), hence 1/5.
        expected=interpolation_oracle(V,W,H,1)
        got=self.ns['fit_nmf'](V,W,H,1)
        self.assertEqual(got,expected)
        self.assertEqual(got['H'][0][0],F(1,5))
        flat=self.ns['fit_nmf'](((1,),),((0,1),),((7,),(1,)),0)
        self.assertEqual(flat['H'][0][0],7)
        self.assertEqual(flat['losses'],(F(0),))
        clamped=self.ns['fit_nmf'](((1,),),((1,1),),((1,),(2,)),1)
        self.assertEqual(clamped['H'][0][0],0)

    def test_scaling_permutation_and_preservation(self):
        V=[[4,0,4],[0,3,3],[4,3,7]]
        W=[[1,0],[0,1],[1,1]]
        H=[[4,0,4],[0,3,3]]
        before=repr((V,W,H))
        result=self.ns['fit_nmf'](iter(V),iter(W),iter(H),0)
        self.assertEqual(repr((V,W,H)),before)
        scales=(F(5,3),F(7,2))
        Ws=[[value*scales[a] for a,value in enumerate(row)] for row in W]
        Hs=[[value/scales[a] for value in row] for a,row in enumerate(H)]
        self.assertEqual(objective(V,Ws,Hs),0)
        self.assertEqual(self.ns['fit_nmf'](V,Ws,Hs,0)['status'],'stationary')
        self.assertEqual(objective(V,[row[::-1] for row in W],H[::-1]),0)
        self.assertEqual(result['losses'],(F(0),))

    def test_exact_arithmetic_and_budget_boundary(self):
        big=10**80
        result=self.ns['fit_nmf'](((F(big,3),),),((F(1,7),),),((F(1,5),),),1)
        self.assertEqual(result['losses'][-1],0)
        self.assertEqual(result['status'],'stationary')
        zero_budget=self.ns['fit_nmf'](((2,),),((1,),),((0,),),0)
        self.assertEqual((zero_budget['status'],zero_budget['sweeps'],zero_budget['losses']),('sweep-limit',0,(F(2),)))
        self.assertGreater(zero_budget['violation'],0)

    def test_invalid_inputs(self):
        valid=(((1,),),((1,),),((1,),))
        bad=((),((),),((1,),(2,3)),((True,),),((1.0,),),((-1,),),((F(-1,2),),),None)
        for index in range(3):
            for value in bad:
                args=list(valid);args[index]=value
                with self.assertRaises(ValueError):self.ns['fit_nmf'](*args)
        for args in ((((1,2),),((1,),),((1,),)),
                     (((1,),),((1,2),),((1,),)),
                     (((1,),),((1,),(2,)),((1,),))):
            with self.assertRaises(ValueError):self.ns['fit_nmf'](*args)
        for budget in (-1,True,F(1),1.0):
            with self.assertRaises(ValueError):self.ns['fit_nmf'](*valid,budget)


if __name__ == '__main__':
    unittest.main()
