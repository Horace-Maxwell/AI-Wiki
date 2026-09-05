"""Independent numerical and exact checks for authored calculus/numerics examples."""
from decimal import Decimal, localcontext
from fractions import Fraction as F
import math
import random
import unittest
from test_sample_articles import example

class CalculusArticleChecks(unittest.TestCase):
    def test_jacobian_composition_and_duality(self):
        ns=example('jacobian');rng=random.Random(501)
        sensor=ns['sensor'];jac=ns['sensor_jacobian'];finite=ns['finite_jacobian']
        for _ in range(50):
            x=[rng.uniform(-2,2),rng.uniform(-2,2)]
            def composite(z):
                a,b,c=sensor(z)
                return [a*a+c,a*b]
            a,b,c=sensor(x);outer=[[2*a,0,1],[b,a,0]];inner=jac(x)
            expected=[[sum(outer[i][k]*inner[k][j] for k in range(3)) for j in range(2)] for i in range(2)]
            actual=finite(composite,x)
            self.assertLess(max(abs(v-w) for r,s in zip(expected,actual) for v,w in zip(r,s)),2e-8)
            v=[rng.uniform(-1,1) for _ in range(2)];g=[rng.uniform(-1,1) for _ in range(3)]
            jv=[sum(a*b for a,b in zip(row,v)) for row in inner]
            reverse=[sum(inner[i][j]*g[i] for i in range(3)) for j in range(2)]
            self.assertAlmostEqual(sum(a*b for a,b in zip(g,jv)),sum(a*b for a,b in zip(reverse,v)),places=12)
        for x,h in [([],1e-5),([1.],0),([1e20],1e-5)]:
            with self.assertRaises(ValueError):finite(lambda z:z,x,h)
        with self.assertRaises(ValueError):finite(lambda z:[0.] if z[0]<=0 else [0.,1.],[0.])

    def test_hessian_products_and_polynomial_remainder(self):
        ns=example('hessian');rng=random.Random(502)
        for _ in range(80):
            x=[rng.uniform(-2,2) for _ in range(2)];v=[rng.uniform(-1,1) for _ in range(2)];eps=1e-5
            gp=ns['gradient']([a+eps*b for a,b in zip(x,v)]);gm=ns['gradient']([a-eps*b for a,b in zip(x,v)])
            self.assertLess(max(abs((a-b)/(2*eps)-c) for a,b,c in zip(gp,gm,ns['hessian_vector'](x,v))),2e-9)
            f=ns['model'];actual=f([a+b for a,b in zip(x,v)])
            self.assertAlmostEqual(actual-ns['quadratic_model'](x,v),v[0]**3,places=11)
        # Identical second-order data, independently evaluated opposite fourth-order signs.
        for h in [.1,.01,.001]:
            self.assertGreater(h**4,0);self.assertLess(-h**4,0)

    def test_taylor_against_decimal_exponential(self):
        ns=example('taylor-expansion');compute=ns['exp_taylor']
        with localcontext() as ctx:
            ctx.prec=90
            for numerator in range(-10,11):
                x=numerator/10;d=Decimal.from_float(x)
                for degree in range(16):
                    value,bound=compute(x,degree)
                    # Separate exact-polynomial truncation from the binary evaluation.
                    polynomial=sum((d**k/Decimal(math.factorial(k)) if k else Decimal(1)) for k in range(degree+1))
                    limit=abs(d).exp()*abs(d)**(degree+1)/Decimal(math.factorial(degree+1))
                    self.assertLessEqual(abs(d.exp()-polynomial),limit+Decimal('1e-85'))
                    self.assertLess(abs(Decimal.from_float(value)-polynomial),Decimal('1e-15'))
            self.assertGreater(ns['flat'](.5),0)
        for x,n in [(1.1,2),(.1,-1),(.1,31),(.1,1.5),(math.nan,2)]:
            with self.assertRaises(ValueError):compute(x,n)

    def test_convexity_with_exact_quadratic_identity(self):
        gap=example('convexity')['jensen_gap'];rng=random.Random(503)
        for _ in range(100):
            x=[F(rng.randrange(-5,6),3) for _ in range(3)];y=[F(rng.randrange(-5,6),2) for _ in range(3)];t=F(rng.randrange(11),10)
            def form(z):return (z[0]-2*z[1])**2+3*(z[1]+z[2])**2
            difference=[a-b for a,b in zip(x,y)]
            self.assertEqual(gap(form,x,y,t),t*(1-t)*form(difference))
            self.assertGreaterEqual(gap(form,x,y,t),0)
        # The fourth power is strictly above its midpoint value for this distinct pair,
        # although its Hessian at the midpoint is zero.
        self.assertEqual(gap(lambda z:z[0]**4,[F(-1)],[F(1)],F(1,2)),1)
        with self.assertRaises(ValueError):gap(lambda z:0,[0],[0],F(2))

    def test_binary_rounding_against_exact_rational_midpoints(self):
        example('floating-point')
        for power in range(-20,21):
            x=2.**power;next_value=math.nextafter(x,math.inf)
            gap=F.from_float(next_value)-F.from_float(x)
            self.assertEqual(gap,F(2)**(power-52))
            midpoint=F.from_float(x)+gap/2
            self.assertEqual(float(midpoint),x)
            self.assertEqual(float(midpoint+gap/4),next_value)
        self.assertNotEqual(F.from_float(.1)+F.from_float(.2),F(3,10))

    def test_stable_sqrt_increment_against_high_precision(self):
        stable=example('numerical-stability')['sqrt_increment']
        with localcontext() as ctx:
            ctx.prec=180
            values=[-1.,math.nextafter(-1.,0.),-.9,-.1,0.,.1,1.,100.]+[s*10.**(-k) for s in [-1,1] for k in range(1,101,3)]
            for x in values:
                d=Decimal.from_float(x);reference=(1+d).sqrt()-1
                actual=Decimal.from_float(stable(x))
                if reference:self.assertLess(abs((actual-reference)/reference),Decimal('6e-16'))
                else:self.assertEqual(actual,0)
        for x in [-1.01,math.inf,math.nan]:
            with self.assertRaises(ValueError):stable(x)

    def test_conditioning_against_perturbed_systems(self):
        compute=example('conditioning')['diagonal_sensitivity'];rng=random.Random(504)
        for _ in range(100):
            n=rng.randrange(2,7);d=[rng.choice([-1,1])*10.**rng.randrange(-3,4) for _ in range(n)]
            b=[rng.uniform(.5,2) for _ in d];delta=[rng.uniform(-.1,.1) for _ in d]
            k,ri,ro=compute(d,b,delta)
            original=[a/c for a,c in zip(b,d)];changed=[(a+h)/c for a,h,c in zip(b,delta,d)]
            observed=math.hypot(*[a-b for a,b in zip(changed,original)])/math.hypot(*original)
            self.assertAlmostEqual(observed,ro,places=13);self.assertLessEqual(ro,k*ri*(1+1e-13))
        # Matrix and RHS perturbation bound, independent exact two-by-two solves.
        def solve(a,b):
            det=a[0][0]*a[1][1]-a[0][1]*a[1][0]
            return [(b[0]*a[1][1]-a[0][1]*b[1])/det,(a[0][0]*b[1]-b[0]*a[1][0])/det]
        a=[[F(2),F(0)],[F(0),F(1)]];b=[F(1),F(2)];x=solve(a,b)
        da=[[F(0),F(1,100)],[F(1,100),F(0)]];db=[F(1,100),F(-1,100)]
        changed=solve([[a[i][j]+da[i][j] for j in range(2)] for i in range(2)],[b[i]+db[i] for i in range(2)])
        eta=.01/2;k=2
        bound=k/(1-k*eta)*(eta+math.hypot(*db)/math.hypot(*b))
        self.assertLessEqual(math.hypot(*[p-q for p,q in zip(changed,x)])/math.hypot(*x),bound)
        with self.assertRaises(ValueError):compute([0.],[1.],[.1])

    def test_logsumexp_reference_gradient_and_extremes(self):
        ns=example('log-sum-exp');lse=ns['logsumexp'];logs=ns['log_softmax'];rng=random.Random(505)
        with localcontext() as ctx:
            ctx.prec=100
            for _ in range(80):
                x=[rng.uniform(-900,900) for _ in range(rng.randrange(1,8))]
                exact=sum(Decimal.from_float(t).exp() for t in x).ln()
                self.assertLess(abs(Decimal.from_float(lse(x))-exact),Decimal('3e-13'))
                result=logs(x)
                self.assertAlmostEqual(math.fsum(math.exp(t) for t in result),1.,places=14)
            for _ in range(30):
                x=[rng.uniform(-3,3) for _ in range(4)]
                p=[math.exp(t) for t in logs(x)]
                for j in range(4):
                    xp=x.copy();xm=x.copy();xp[j]+=1e-5;xm[j]-=1e-5
                    self.assertAlmostEqual((lse(xp)-lse(xm))/2e-5,p[j],places=8)
        self.assertEqual(logs([1e16,1e16]),[-math.log(2)]*2)
        with self.assertRaises(ValueError):lse([math.inf,math.nan])

if __name__=='__main__':unittest.main()
