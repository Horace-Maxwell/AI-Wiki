from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'predictive-coding.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestPredictiveCoding(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)

    def test_state_finite_differences(self):
        import numpy as np
        n=self.ns;z=np.array([.2,-.1,.4,.3]);loss,g,_,_=n['energy_gradient'](z)
        for i in range(4):
            p=z.copy();m=z.copy();p[i]+=1e-6;m[i]-=1e-6;self.assertAlmostEqual((n['energy_gradient'](p)[0]-n['energy_gradient'](m)[0])/2e-6,g[i],places=7)
    def test_independent_least_squares_and_descent(self):
        import numpy as np
        n=self.ns;a,b=n['A'],n['B'];design=np.block([[a,np.zeros((2,2))],[np.sqrt(2)*np.eye(2),-np.sqrt(2)*b],[np.zeros((2,2)),np.sqrt(.7)*np.eye(2)]]);target=np.r_[n['X'],np.zeros(4)];exact=np.linalg.lstsq(design,target,rcond=None)[0];z,trace=n['infer']();np.testing.assert_allclose(z,exact,atol=6e-8);self.assertTrue(np.all(np.diff(trace)<=1e-14));np.testing.assert_allclose(n['precision'](),design.T@design)
        self.assertLess(.05,2/np.linalg.eigvalsh(n['precision']()).max());self.assertGreater(n['energy_gradient'](z)[2]@n['energy_gradient'](z)[2],0)
    def test_weight_gradients_hold_states_fixed(self):
        import numpy as np
        n=self.ns;z,_=n['infer']();r,s=z[:2],z[2:];a,b=n['A'],n['B'];e0=n['X']-a@r;e1=r-b@s;ga=-np.outer(e0,r);gb=-2*np.outer(e1,s)
        def energy(a,b):return .5*(np.sum((n['X']-a@r)**2)+2*np.sum((r-b@s)**2)+.7*np.sum(s*s))
        for k in range(2):
            for idx in np.ndindex((2,2)):
                p=[a.copy(),b.copy()];m=[a.copy(),b.copy()];p[k][idx]+=1e-6;m[k][idx]-=1e-6;self.assertAlmostEqual((energy(*p)-energy(*m))/2e-6,(ga,gb)[k][idx],places=7)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
