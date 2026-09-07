from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'bayesian-optimization.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestBayesianOptimization(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_posterior_independent_linear_solve(self):
        import numpy as np
        n=self.ns;x=np.array([-1.,1.]);y=np.array([1.,2.]);q=np.array([0.,.5]);j=1e-8
        K=np.exp(-.5*(x[:,None]-x[None,:])**2)+j*np.eye(2);C=np.exp(-.5*(x[:,None]-q[None,:])**2)
        m,s=n['posterior'](x,y,q)
        np.testing.assert_allclose(m,C.T@np.linalg.solve(K,y),atol=1e-14)
        np.testing.assert_allclose(s*s,1-np.sum(C*np.linalg.solve(K,C),axis=0),atol=1e-14)
        with self.assertRaises(ValueError):n['posterior']([1,1],[0,1],[0])
    def test_ei_integral_and_limits(self):
        import numpy as np,math
        f=self.ns['expected_improvement']
        self.assertAlmostEqual(f(1,1,1),1/math.sqrt(2*math.pi));self.assertEqual(f(3,0,1),0);self.assertEqual(f(-1,0,1),2)
        for mu,s,best in [(0,.5,1),(2,1,-.2),(-1,2,0)]:
            z=np.linspace(-10,(best-mu)/s,100001);integral=np.trapz((best-mu-s*z)*np.exp(-z*z/2)/math.sqrt(2*math.pi),z)
            self.assertAlmostEqual(f(mu,s,best),integral,places=7)
        with self.assertRaises(ValueError):f(1,-1,0)
    def test_budget_unique_queries_and_trace(self):
        import numpy as np
        n=self.ns;calls=[]
        def objective(x):calls.append(x);return n['objective'](x)
        seen,values,trace=n['optimize'](objective,np.linspace(-2,2,9))
        self.assertEqual(calls,[-2.,2.,.5,0.,1.,-.5]);self.assertEqual(seen,calls);self.assertEqual(len(set(calls)),6)
        self.assertEqual(len(trace),4);self.assertAlmostEqual(min(values),.082347214,places=9)
        with self.assertRaises(ValueError):n['optimize'](objective,[0,1],3)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
