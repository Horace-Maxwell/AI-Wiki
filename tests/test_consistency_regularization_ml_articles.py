from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'consistency-regularization.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestConsistencyRegularization(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)

    def test_exact_noise_expectation_and_gradient(self):
        import numpy as np
        n=self.ns;w=np.array([.3,-.7]);v=np.array([.2,.8]);noise=n['perturbations'](v);np.testing.assert_allclose(noise.mean(axis=0),0);np.testing.assert_allclose(noise.T@noise/4,np.diag(v));loss,g=n['consistency'](w,v);self.assertAlmostEqual(loss,.41);np.testing.assert_allclose(g,2*v*w)
        for i in range(2):
            a=w.copy();b=w.copy();a[i]+=1e-6;b[i]-=1e-6;self.assertAlmostEqual((n['consistency'](a,v)[0]-n['consistency'](b,v)[0])/2e-6,g[i],places=8)
    def test_full_objective_and_optimality(self):
        import numpy as np
        n=self.ns;v=np.array([.01,1.]);w=np.array([.2,.4]);loss,g=n['objective'](w,v)
        for i in range(2):
            a=w.copy();b=w.copy();a[i]+=1e-6;b[i]-=1e-6;self.assertAlmostEqual((n['objective'](a,v)[0]-n['objective'](b,v)[0])/2e-6,g[i],places=8)
        exact=n['solve'](v);np.testing.assert_allclose(n['objective'](exact,v)[1],0,atol=1e-14)
    def test_wrong_invariance_and_degenerate_views(self):
        import numpy as np
        n=self.ns;error=lambda w:np.mean((n['TEST']@w-n['Y'])**2);base=error(n['solve']([0.,0.],0));good=error(n['solve']([.01,1.]));bad=error(n['solve']([1.,.01]));self.assertLess(good,.054);self.assertGreater(bad,8);self.assertLess(good,base);self.assertGreater(bad,base);self.assertEqual(n['consistency'](np.zeros(2),[1.,1.])[0],0);self.assertEqual(n['consistency'](np.ones(2),[0.,0.])[0],0)
        with self.assertRaises(ValueError):n['perturbations']([-1.,0])

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
