from pathlib import Path
from fractions import Fraction as F
from copy import deepcopy
import contextlib,io,math,re,unittest
ARTICLES=Path(__file__).resolve().parents[1]/'src/content/articles'
DOCS=[(ARTICLES/lang/'polynomial-regression.mdx').read_text() for lang in ('en','zh')]
CODE=re.search(r'```python\n(.*?)\n```',DOCS[0],re.S)[1]
EXPECTED_STDOUT=re.search(r'```text\n(.*?)\n```',DOCS[0],re.S)[1]+'\n'
N={'__name__':'article_example'}
exec(CODE,N)



def exact_fit(x,y,degree):
    # Exact rational normal equations, not floating QR; only small test fixtures.
    p=degree+1;A=[[F(t)**j for j in range(p)] for t in x]
    R=[[sum(row[i]*row[j] for row in A) for j in range(p)]+[sum(row[i]*F(v) for row,v in zip(A,y))] for i in range(p)]
    for j in range(p):
        pivot=next(i for i in range(j,p) if R[i][j]);R[j],R[pivot]=R[pivot],R[j]
        div=R[j][j];R[j]=[v/div for v in R[j]]
        for i in range(p):
            if i!=j:
                factor=R[i][j];R[i]=[a-factor*b for a,b in zip(R[i],R[j])]
    return tuple(row[-1] for row in R)


def polynomial(coef,x):return sum(a*F(x)**j for j,a in enumerate(coef))


class PolynomialRegressionTests(unittest.TestCase):
    def test_exact_quadratic_and_scaled_coefficients(self):
        xs=(-2,-1,0,1,2);ys=tuple(N['truth'](x) for x in xs);model=N['fit'](xs,ys,2)
        self.assertEqual((model['center'],model['scale']),(0,2))
        for a,b in zip(model['coef'],(1,1,3)):self.assertAlmostEqual(a,b,12)
        for x,y in zip((-3,.5,4),N['predict'](model,(-3,.5,4))):self.assertAlmostEqual(y,N['truth'](x),11)

    def test_rational_reference_and_residual_orthogonality(self):
        xs=tuple(range(-3,4));ys=(F(3,2),F(-1,4),F(2),F(1,2),F(9,4),F(7,2),F(3))
        old_sse=float('inf')
        for degree in range(7):
            exact=exact_fit(xs,ys,degree);model=N['fit'](xs,tuple(map(float,ys)),degree)
            probes=(F(-5,2),F(-1,2),F(3,2),F(4))
            for t,value in zip(probes,N['predict'](model,tuple(map(float,probes)))):self.assertAlmostEqual(value,float(polynomial(exact,t)),8)
            residual=[v-float(y) for v,y in zip(N['predict'](model,xs),ys)]
            sse=math.fsum(r*r for r in residual);self.assertLessEqual(sse,old_sse+1e-11);old_sse=sse
            for j in range(degree+1):self.assertLess(abs(math.fsum((x/3)**j*r for x,r in zip(xs,residual))),1e-10)

    def test_executed_overfit_and_extrapolation_fixture(self):
        xs=(-2,-1,0,1,2);ys=tuple(N['truth'](x)+e for x,e in zip(xs,(.2,-.2,.1,-.15,.25)))
        valid=(-1.5,-.5,.5,1.5);scores={}
        for degree in (1,2,4):
            model=N['fit'](xs,ys,degree);scores[degree]=sum((v-N['truth'](x))**2 for x,v in zip(valid,N['predict'](model,valid)))/4
        self.assertLess(scores[2],scores[4]);self.assertLess(scores[4],scores[1])
        self.assertAlmostEqual(N['predict'](N['fit'](xs,ys,4),(4,))[0],35.05,9)
        out=io.StringIO()
        with contextlib.redirect_stdout(out):exec(CODE,{'__name__':'__main__'})
        self.assertEqual(out.getvalue(),EXPECTED_STDOUT)

    def test_repeats_and_constant(self):
        model=N['fit']((-1,-1,1,1),(1,3,5,7),1)
        self.assertAlmostEqual(model['coef'][0],4);self.assertAlmostEqual(model['coef'][1],2)
        model=N['fit']((5,5,5),(2,4,9),0)
        self.assertEqual(model['scale'],1);self.assertAlmostEqual(N['predict'](model,(-100,500))[0],5)
        tiny=N['fit']((5e-324,5e-324),(2,4),0)
        self.assertEqual((tiny['center'],tiny['scale']),(5e-324,1.0))
        self.assertAlmostEqual(N['predict'](tiny,(1.0,))[0],3.0)
        with self.assertRaises(ValueError):N['fit']((-1,-1,1,1),(1,3,5,7),2)

    def test_affine_change_and_training_only_scale(self):
        xs=(-2,-1,0,1,2);ys=(1,2,1,4,9);model=N['fit'](xs,ys,3)
        shifted=N['fit'](tuple(1000+8*x for x in xs),ys,3)
        for a,b in zip(N['predict'](model,(-.7,.2,2.8)),N['predict'](shifted,tuple(1000+8*x for x in (-.7,.2,2.8)))):self.assertAlmostEqual(a,b,10)
        before=deepcopy(model);N['predict'](model,(1000,));self.assertEqual(model,before)
        self.assertEqual((model['center'],model['scale']),(0,2))

    def test_invalid_inputs_and_numerical_rejection(self):
        cases=[((),(),0),((0,1),(2,),1),('01',(1,2),1),((False,1),(1,2),1),((0,float('nan')),(1,2),1),((0,1),(1,float('inf')),1),((0,1),(1,2),True),((0,1),(1,2),1.0),((0,1),(1,2),-1),((0,1),(1,2),7),((10**400,),(1,),0),((2**53,2**53+1),(1,2),1),((0,1e-15,1),(0,1,2),2)]
        for args in cases:
            with self.subTest(args=args),self.assertRaises(ValueError):N['fit'](*args)

    def test_prediction_contract_and_zero_response(self):
        model=N['fit']((-1,0,1),(0,0,0),2);self.assertEqual(N['predict'](model,(-5,0,5)),(0.,0.,0.));self.assertEqual(N['predict'](model,()),())
        model=N['fit']((-1,0,1),(1,0,1),2)
        for value in (True,float('inf'),1e308):
            with self.assertRaises(ValueError):N['predict'](model,(value,))
        for x,value in zip((-2,.25,3),N['predict'](model,(-2,.25,3))):
            u=(x-model['center'])/model['scale'];self.assertAlmostEqual(value,sum(a*u**j for j,a in enumerate(model['coef'])),12)

    def test_bilingual_content(self):
        docs=DOCS
        for d in docs:
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',d),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(re.findall(r'```python\n(.*?)\n```',d,re.S),[CODE.strip()])
            self.assertEqual(len(re.findall(r'<strong>(?:Answer:|答案：)</strong>',d)),4)
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))


if __name__=='__main__':unittest.main()
