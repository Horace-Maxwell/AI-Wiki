from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'equivariant-networks.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestEquivariantNetworks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_rigid_transforms_and_reflection(self):
        import numpy as np
        n=self.ns;x,h=n['example']();y,g=n['layer'](x,h)
        for q in (np.array([[0.,-1],[1,0]]),np.diag([-1.,1.])):
            out,sg=n['layer'](x@q.T+[3,-2],h);np.testing.assert_allclose(out,y@q.T+[3,-2],atol=1e-14);np.testing.assert_allclose(sg,g,atol=1e-14)
    def test_permutation_centroid_and_scaling_counterexample(self):
        import numpy as np
        n=self.ns;x,h=n['example']();y,g=n['layer'](x,h);p=[2,0,1];py,pg=n['layer'](x[p],h[p]);np.testing.assert_allclose(py,y[p]);np.testing.assert_allclose(pg,g[p]);np.testing.assert_allclose(y.sum(axis=0),x.sum(axis=0));self.assertGreater(np.max(np.abs(n['layer'](2*x,h)[0]-2*y)),.18)
    def test_pair_formula_and_singleton(self):
        import numpy as np
        n=self.ns;x=np.array([[0.,0],[1,0]]);h=np.array([1.,1.]);m=.1*np.tanh(1.8);y,g=n['layer'](x,h);np.testing.assert_allclose(y,[[-m,0],[1+m,0]]);np.testing.assert_allclose(g,1+np.tanh(m));y,g=n['layer']([[3.,4]],[.2]);np.testing.assert_allclose(y,[[3,4]]);np.testing.assert_allclose(g,[.2])

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
