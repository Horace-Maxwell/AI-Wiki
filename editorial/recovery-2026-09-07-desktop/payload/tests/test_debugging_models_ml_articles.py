import contextlib,io,math,re,unittest
from fractions import Fraction as F
from pathlib import Path
import numpy as np


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'debugging-models.mdx').read_text()


def source_code():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]


def closed_state(t, rate):
    r=F(rate);u=(1-r)**t;v=(1-F(5,2)*r)**t
    return (1-u,2*(1-v)),u*u/2+5*v*v


class DebuggingModelArticles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={'__name__':'article'};exec(source_code(),cls.ns)
        cls.fit=staticmethod(cls.ns['fit_probe']);cls.evaluate=staticmethod(cls.ns['evaluate'])
        cls.x=np.array([-2.,-1.,1.,2.]);cls.y=1+2*cls.x

    def test_closed_spectral_modes_all_report_fields(self):
        for rate in (0,.2,.4,.8,1):
            for steps in ((0,3) if rate == 1 else (0,3,40)):
                result=self.fit(self.x,self.y,steps=steps,rate=rate)
                w,loss=closed_state(steps,rate)
                np.testing.assert_allclose(result['weights'],list(map(float,w)),atol=1e-14,rtol=1e-13)
                self.assertTrue(math.isclose(result['loss'],float(loss),abs_tol=1e-14,rel_tol=1e-13))
                self.assertEqual(result['steps'],steps);self.assertEqual(len(result['history']),steps)
                for t,record in enumerate(result['history']):
                    w,loss=closed_state(t,rate);_,after=closed_state(t+1,rate)
                    grad=(w[0]-1,F(5,2)*(w[1]-2));gn=math.sqrt(float(sum(v*v for v in grad)))
                    expected={'step':t,'loss_before':float(loss),'gradient_norm':gn,
                              'proposed_update_norm':float(F(rate))*gn,'actual_update_norm':float(F(rate))*gn,'loss_after':float(after)}
                    self.assertEqual(set(record),set(expected))
                    for key,value in expected.items():
                        self.assertTrue(math.isclose(record[key],value,abs_tol=1e-13,rel_tol=1e-12),(key,record[key],value))

    def test_long_divergent_run_uses_vector_scale(self):
        # An enormous slope contaminates the small intercept through cancellation.
        # This relative vector check does not certify componentwise relative accuracy.
        result=self.fit(self.x,self.y,steps=40,rate=1)
        expected=np.array(list(map(float,closed_state(40,1)[0])))
        self.assertTrue(np.isfinite(result['weights']).all())
        self.assertGreater(np.linalg.norm(expected),1e7)
        self.assertLess(np.linalg.norm(result['weights']-expected)/np.linalg.norm(expected),1e-12)
        self.assertGreater(result['loss'],1e12)

    def test_stalled_controls_and_capacity_floor(self):
        out=self.fit(self.x,self.y,steps=3,apply_update=False)
        np.testing.assert_array_equal(out['weights'],[0,0]);self.assertEqual(out['loss'],5.5)
        for r in out['history']:
            self.assertEqual(r['loss_before'],5.5);self.assertEqual(r['loss_after'],5.5)
            self.assertAlmostEqual(r['gradient_norm'],math.sqrt(26));self.assertAlmostEqual(r['proposed_update_norm'],math.sqrt(26)/5)
            self.assertEqual(r['actual_update_norm'],0)
        zero=self.fit(self.x,self.y,steps=1,rate=0)['history'][0]
        self.assertGreater(zero['gradient_norm'],0);self.assertEqual(zero['proposed_update_norm'],0)
        constant=self.fit(np.zeros(4),self.y)
        self.assertGreaterEqual(constant['loss'],5);self.assertAlmostEqual(constant['loss'],5,places=7)
        self.assertEqual(constant['weights'][1],0)

    def test_label_misalignment_and_evaluation(self):
        good=self.fit(self.x,self.y);bad=self.fit(self.x,self.y[::-1])
        self.assertLess(good['loss'],1e-7);self.assertLess(bad['loss'],1e-7)
        xx=np.array([-1.5,.5]);yy=1+2*xx
        self.assertLess(self.evaluate(good['weights'],xx,yy),1e-7)
        self.assertGreater(self.evaluate(bad['weights'],xx,yy),9.99)
        self.assertEqual(self.evaluate(np.array([1.,-2.]),xx,yy),10)
        self.assertEqual(self.evaluate(np.array([1.,2.]),xx,yy),0)
        np.testing.assert_allclose(bad['weights'],[good['weights'][0],-good['weights'][1]],atol=1e-14)

    def test_independent_one_step_polynomial_and_ownership(self):
        x=np.array([-1.5,.25,2.]);y=np.array([3.,-2.,1.]);before=x.copy(),y.copy()
        # Coefficients of the explicit quadratic; derivative at zero uses its linear terms.
        b=sum(F(float(v)) for v in y)/3
        a=sum(F(float(xx))*F(float(yy)) for xx,yy in zip(x,y))/3
        out=self.fit(x,y,steps=1,rate=.25)
        expected=[float(b/4),float(a/4)]
        np.testing.assert_allclose(out['weights'],expected,atol=0,rtol=1e-15)
        expected_loss=sum((F(expected[0])+F(expected[1])*F(float(xx))-F(float(yy)))**2 for xx,yy in zip(x,y))/6
        self.assertAlmostEqual(out['loss'],float(expected_loss),places=14)
        out['weights'][:]=99
        np.testing.assert_array_equal(x,before[0]);np.testing.assert_array_equal(y,before[1])
        self.assertEqual(len(self.fit(x[::-1],y[::-1])['history']),40)
        largest=self.fit(np.full(64,2.),np.full(64,10.),steps=64,rate=1)
        self.assertTrue(np.isfinite(largest['weights']).all());self.assertTrue(math.isfinite(largest['loss']))

    def test_invalid_interface(self):
        invalid=[[],np.array([],float),np.array([0.],dtype='float32'),np.array([[0.]]),np.array([np.nan]),np.array([3.])]
        for x in invalid:
            with self.assertRaises(ValueError):self.fit(x,np.array([0.]))
        for y in (np.zeros(3),np.full(4,11.),np.full(4,np.inf)):
            with self.assertRaises(ValueError):self.fit(self.x,y)
        for steps in (-1,65,True,1.5):
            with self.assertRaises(ValueError):self.fit(self.x,self.y,steps=steps)
        for rate in (-1,1.1,True,float('nan')):
            with self.assertRaises(ValueError):self.fit(self.x,self.y,rate=rate)
        with self.assertRaises(ValueError):self.fit(self.x,self.y,apply_update=1)
        for w in (np.ones(1),np.ones(2,dtype='float32'),np.array([np.inf,0.]),np.array([1e51,0.])):
            with self.assertRaises(ValueError):self.evaluate(w,self.x,self.y)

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
