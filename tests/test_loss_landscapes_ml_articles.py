from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'loss-landscapes.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestLossLandscapes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_hessian_from_gradient_differences(self):
        import numpy as np
        n=self.ns
        for point in ([1.,1.],[2.,.5],[.3,-.7]):
            p=np.array(point);cols=[]
            for i in range(2):
                d=np.eye(2)[i]*1e-6;cols.append((n['gradient'](p+d)-n['gradient'](p-d))/2e-6)
            np.testing.assert_allclose(n['hessian'](p),np.column_stack(cols),atol=1e-8)
        np.testing.assert_allclose(np.linalg.eigvalsh(n['hessian']([10,.1])),[0,100.01],atol=1e-12)
    def test_rescaling_predictions_and_normalized_surfaces(self):
        import numpy as np
        n=self.ns;base=np.array([1.,1.]);x=np.array([-3.,0,.5,2.]);axis=np.linspace(-.2,.2,7)
        for c in (.1,2,10):
            p=n['rescale'](base,c);np.testing.assert_allclose(np.prod(p)*x,x);np.testing.assert_allclose(n['surface'](base,axis,True),n['surface'](p,axis,True),atol=1e-14)
        self.assertAlmostEqual(n['loss']([10,.2]),.5);self.assertAlmostEqual(n['loss']([1,1.1]),.005)
    def test_tangent_is_only_quadratically_flat(self):
        import numpy as np
        n=self.ns;d=np.array([1.,-1.]);self.assertEqual(d@n['hessian']([1,1])@d,0)
        for t in (.1,.2,-.3):self.assertAlmostEqual(n['loss'](np.ones(2)+t*d),t**4/2)
        with self.assertRaises(ValueError):n['rescale']([1,1],0)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
