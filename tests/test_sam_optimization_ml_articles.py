from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'sam-optimization.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestSamOptimization(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_exact_inner_certificate_and_angular_reference(self):
        import numpy as np
        n=self.ns;H=np.diag(n['H']);theta=np.ones(2);eps=n['perturbation'](theta,exact=True);self.assertAlmostEqual(np.linalg.norm(eps),.2)
        mu=(n['H']*(theta+eps)/eps);np.testing.assert_allclose(mu,mu[0],rtol=1e-12);self.assertGreater(mu[0],9)
        angles=np.linspace(0,2*np.pi,20001);candidates=theta+.2*np.column_stack((np.cos(angles),np.sin(angles)));values=np.sum(candidates*candidates*n['H'],axis=1)/2
        exact=n['loss'](theta+eps);self.assertGreaterEqual(exact+1e-12,values.max());self.assertLess(exact-values.max(),1e-6)
        self.assertGreater(exact,n['loss'](theta+n['perturbation'](theta)))
    def test_hard_case_zero_and_radius(self):
        import numpy as np
        n=self.ns;e=n['perturbation']([1,0],exact=True);self.assertAlmostEqual(e[0],1/8);self.assertAlmostEqual(np.linalg.norm(e),.2)
        self.assertAlmostEqual(n['loss'](n['perturbation']([0,0],exact=True)),.18);np.testing.assert_array_equal(n['perturbation']([0,0]),[0,0])
        np.testing.assert_array_equal(n['perturbation']([1,1],rho=0,exact=True),[0,0])
        with self.assertRaises(ValueError):n['perturbation']([1,1],rho=-1)
    def test_control_closed_form_and_budget(self):
        import numpy as np
        n=self.ns;point,loss,robust=n['train']('sgd');np.testing.assert_allclose(point,[.95**12,.55**12],atol=1e-15)
        sam=n['train']('sam');self.assertGreater(sam[1],loss);self.assertGreater(sam[2],robust)
        one=n['train']('sam',2)[0];g=np.array([1.,9.]);np.testing.assert_allclose(one,np.ones(2)-.05*n['H']*(np.ones(2)+.2*g/np.linalg.norm(g)))
        with self.assertRaises(ValueError):n['train']('sam',3)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
