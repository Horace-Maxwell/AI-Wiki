import contextlib, io, math, re, unittest
from decimal import Decimal as D, localcontext
from pathlib import Path
import numpy as np


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'testing-numerical-code.mdx').read_text()


def source_code():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]


def decimal_reference(w,x,y):
    # Direct probabilities/negative logarithms, not logaddexp or sign branches.
    with localcontext() as ctx:
        ctx.prec=70
        loss=D(0);g=[D(0)]*len(w)
        for row,label in zip(x,y):
            row=[D(float(v)) for v in row]
            z=sum(v*D(float(t)) for v,t in zip(row,w))
            p=1/(1+(-z).exp()); label=D(float(label))
            loss-=p.ln() if label else (1-p).ln()
            for j,v in enumerate(row):g[j]+=(p-label)*v
        return float(loss/D(len(y))),np.array([float(v/D(len(y))) for v in g])


class NumericalTestingArticles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={'__name__':'article'};exec(source_code(),cls.ns)
        cls.model=staticmethod(cls.ns['binary_loss_gradient'])
        cls.check=staticmethod(cls.ns['check_gradient'])
        cls.close=staticmethod(cls.ns['assert_result'])

    def test_decimal_probabilities(self):
        rng=np.random.default_rng(207)
        for n,d in [(1,1),(3,2),(4,3),(6,4)]:
            x=rng.integers(-3,4,size=(n,d)).astype(float)
            y=rng.integers(0,2,size=n).astype(float)
            for w in (np.zeros(d),rng.integers(-3,4,size=d)/4):
                loss,g=self.model(w,x,y);expected,eg=decimal_reference(w,x,y)
                self.assertAlmostEqual(loss,expected,places=13)
                np.testing.assert_allclose(g,eg,atol=2e-15,rtol=2e-14)

    def test_known_point_and_large_margin(self):
        x=np.array([[1,0],[0,1],[1,1],[-1,1]],float);y=np.array([1,0,1,0],float)
        loss,g=self.model(np.zeros(2),x,y)
        self.assertEqual(loss,math.log(2));np.testing.assert_array_equal(g,[-3/8,1/8])
        self.assertEqual(self.model(np.array([1.]),np.array([[1000.]]),np.array([0.]))[0],1000)
        self.assertEqual(self.model(np.array([1.]),np.array([[1000.]]),np.array([1.]))[0],0)
        before=x.copy(),y.copy();f=lambda w:self.model(w,x,y)
        for h in (1e-4,1e-6):self.assertTrue(self.check(f,np.array([.25,-.5]),h)['passed'])
        np.testing.assert_array_equal(x,before[0]);np.testing.assert_array_equal(y,before[1])

    def test_polynomial_difference_and_callback_count(self):
        seen=[]
        def cubic(w):
            seen.append(w.copy());return float(sum(w**3)),3*w*w
        p=np.array([.25,-.5]);h=.125
        out=self.check(cubic,p,h,atol=0,rtol=0)
        np.testing.assert_array_equal(out['numeric'],3*p*p+h*h)
        np.testing.assert_array_equal(out['absolute_error'],np.full(2,h*h))
        self.assertFalse(out['passed']);self.assertEqual(out['evaluations'],len(seen));self.assertEqual(len(seen),5)
        np.testing.assert_array_equal(seen[0],p)
        np.testing.assert_array_equal(seen[1]-p,[h,0]);np.testing.assert_array_equal(seen[2]-p,[-h,0])
        np.testing.assert_array_equal(seen[3]-p,[0,h]);np.testing.assert_array_equal(seen[4]-p,[0,-h])

    def test_metamorphic_batch_and_feature_relations(self):
        x=np.array([[1,2,-1],[0,-3,2],[2,1,1]],float);w=np.array([.2,-.3,.4]);y=np.array([1,0,1],float)
        loss,g=self.model(w,x,y)
        for xx,yy in ((x[::-1],y[::-1]),(np.repeat(x,3,axis=0),np.repeat(y,3))):
            ll,gg=self.model(w,xx,yy);self.assertAlmostEqual(ll,loss,places=14)
            np.testing.assert_allclose(gg,g,atol=1e-15,rtol=1e-14)
        perm=[2,0,1];ll,gg=self.model(w[perm],x[:,perm],y)
        self.assertAlmostEqual(ll,loss,places=14);np.testing.assert_allclose(gg,g[perm],atol=1e-15,rtol=1e-14)

    def test_mutation_checks_and_shared_bug(self):
        x=np.array([[1.,-2.],[3.,1.]]);y=np.array([1.,0.]);p=np.array([.2,-.3])
        f=lambda w:self.model(w,x,y)
        def wrong(w):
            loss,g=f(w);return loss,-g
        def shared(w):
            loss,g=f(w);return 2*loss,2*g
        self.assertFalse(self.check(wrong,p,1e-5)['passed'])
        self.assertTrue(self.check(shared,p,1e-5)['passed'])
        self.assertNotEqual(shared(np.zeros(2))[0],math.log(2))
        def mutating(w):
            w[:]=0;return 0.,w
        self.check(mutating,p,.1)
        np.testing.assert_array_equal(p,[.2,-.3])

    def test_comparison_contract(self):
        self.close(np.array([1.]),np.array([1.11]),0,.1)
        with self.assertRaises(AssertionError):self.close(np.array([1.11]),np.array([1.]),0,.1)
        self.assertTrue(np.allclose(np.ones(2),np.ones(1)))
        for a,b in [(np.ones(2),np.ones(1)),(np.array([np.nan]),np.array([np.nan])),
                    (np.array([np.inf]),np.array([np.inf])),(np.ones(1,dtype=np.float32),np.ones(1))]:
            with self.assertRaises(ValueError):self.close(a,b,1e-8,1e-6)
        self.close(np.empty(0),np.empty(0),0,0)
        for atol,rtol in [(-1,0),(0,float('nan')),(True,0),(0,float('inf'))]:
            with self.assertRaises(ValueError):self.close(np.zeros(1),np.zeros(1),atol,rtol)

    def test_invalid_model_and_checker(self):
        x=np.array([[1.,2.]]);w=np.zeros(2);y=np.array([0.])
        for ww,xx,yy in [(w,x,np.array([.5])),(w,x,np.array([0.,1.])),(w,np.empty((0,2)),np.empty(0)),
                          (w,x.astype('float32'),y),(np.array([11.,0]),x,y),(w,x*1001,y),
                          (w,np.array([[np.inf,0.]]),y),(np.zeros(1),x,y)]:
            with self.assertRaises(ValueError):self.model(ww,xx,yy)
        f=lambda q:(float(q@q),2*q)
        for h in [0,-1,True,float('nan'),2,1e-20]:
            with self.assertRaises(ValueError):self.check(f,np.array([.5]),h)
        for callback in [lambda q:(float('nan'),q),lambda q:(0.,np.ones(2)),lambda q:(0.,np.array([np.inf]))]:
            with self.assertRaises(ValueError):self.check(callback,np.array([.5]),.01)
        with self.assertRaises(ValueError):self.check(f,np.empty(0),.01)
        with self.assertRaises(ValueError):self.check(f,np.array([1e6+1]),.01)

    def test_bilingual_artifact(self):
        out=io.StringIO()
        with contextlib.redirect_stdout(out):exec(source_code(),{'__name__':'__main__'})
        self.assertEqual(len(out.getvalue().splitlines()),9)
        displays=[]
        for lang in ('en','zh'):
            s=article_text(lang)
            self.assertEqual(source_code(),re.search(r'```python\n(.*?)\n```',s,re.S)[1])
            self.assertEqual(out.getvalue().strip(),re.search(r'```text\n(.*?)\n```',s,re.S)[1])
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',s),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(s.count('<strong>Answer:</strong>' if lang=='en' else '<strong>答案：</strong>'),4)
            displays.append(re.findall(r'\$\$(.*?)\$\$',s,re.S))
        self.assertEqual(displays[0],displays[1]);self.assertEqual(len(displays[0]),4)


if __name__=='__main__':unittest.main()
