from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'simsiam.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestSimsiam(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_stopped_and_full_finite_differences(self):
        import numpy as np
        n=self.ns;t=n['initial']();w=t[:4].reshape(2,2);frozen=(n['X1']@w,n['X2']@w);ls,gs=n['objective'](t);lf,gf=n['objective'](t,False);self.assertEqual(ls,lf);self.assertGreater(np.linalg.norm(gs-gf),.17)
        for k in range(8):
            d=np.eye(8)[k]*1e-6;self.assertAlmostEqual(gs[k],(n['objective'](t+d,frozen=frozen)[0]-n['objective'](t-d,frozen=frozen)[0])/2e-6,places=8);self.assertAlmostEqual(gf[k],(n['objective'](t+d,False)[0]-n['objective'](t-d,False)[0])/2e-6,places=8)
    def test_training_variance_and_shared_parameters(self):
        import numpy as np
        n=self.ns;t=n['initial']();start=n['objective'](t)[0]
        for _ in range(100):t-=.05*n['objective'](t)[1]
        self.assertLess(n['objective'](t)[0],start);self.assertLess(n['objective'](t)[0],-.97);self.assertTrue(np.all((n['X1']@t[:4].reshape(2,2)).var(axis=0)>.1))
    def test_constant_optimum_and_cosine_derivative(self):
        import numpy as np
        n=self.ns;constant=np.tile([[1.,0]],(4,1));loss,ga,gb=n['cosine_loss'](constant,constant);self.assertEqual(loss,-1);np.testing.assert_allclose(ga,0);np.testing.assert_allclose(gb,0);a=np.array([[1.,0]]);b=np.array([[0.,1]]);loss,ga,gb=n['cosine_loss'](a,b);self.assertEqual(loss,0);np.testing.assert_allclose(ga,[[0,-1]]);np.testing.assert_allclose(gb,[[-1,0]])

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
