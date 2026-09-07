from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'representation-geometry.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]


class TestGeometry(unittest.TestCase):
    def setUp(self):
        self.ns={'__name__':'example'}
        exec(program(),self.ns)
    def test_gram_and_invariances(self):
        import numpy as np
        n=self.ns;x=n['X'];y=x@n['STRETCH'];xc=n['center'](x);yc=n['center'](y);k=xc@xc.T;l=yc@yc.T
        self.assertAlmostEqual(n['cka'](x,y),np.sum(k*l)/(np.linalg.norm(k)*np.linalg.norm(l)))
        for z in (x@n['Q'],x+[7,-3],x*3):self.assertAlmostEqual(n['cka'](x,z),1)
        np.testing.assert_allclose(n['distances'](x),n['distances'](x@n['Q']))
        self.assertLess(n['cka'](x,y),.99)
        np.testing.assert_allclose(y@np.linalg.inv(n['STRETCH']),x)
        with self.assertRaises(ValueError):n['cka'](np.ones_like(x),x)
        with self.assertRaises(ValueError):n['cka'](x,x[:-1])
    def test_gradient_against_finite_difference(self):
        import numpy as np
        n=self.ns;x=n['X'].copy();y=x@n['STRETCH'];g=n['gradient'](x,y);fd=np.zeros_like(x);eps=1e-5
        for index in np.ndindex(x.shape):
            a=x.copy();b=x.copy();a[index]+=eps;b[index]-=eps;fd[index]=(n['cka'](a,y)-n['cka'](b,y))/(2*eps)
        np.testing.assert_allclose(g,fd,rtol=2e-7,atol=2e-10)
    def test_full_centered_sample_space(self):
        import numpy as np
        n=self.ns;rng=np.random.default_rng(4);x=rng.normal(size=(6,8));y=rng.normal(size=(6,9));u=n['basis'](x);v=n['basis'](y);h=np.eye(6)-np.ones((6,6))/6
        self.assertEqual(u.shape,(6,5));self.assertEqual(v.shape,(6,5))
        np.testing.assert_allclose(u@u.T,h,atol=2e-14);np.testing.assert_allclose(v@v.T,h,atol=2e-14)
        np.testing.assert_allclose(np.linalg.svd(u.T@v,compute_uv=False),1,atol=2e-14);self.assertLess(n['cka'](x,y),.99)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
