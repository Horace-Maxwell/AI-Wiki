from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'representation-collapse.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestRepresentationCollapse(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)

    def test_spectra_rank_and_invariances(self):
        import numpy as np
        n=self.ns;a,b=n['views']();d=n['diagnostics'];self.assertAlmostEqual(d(a)['participation'],3);one=a[:,0,None]*np.array([1.,2.,-1.]);self.assertTrue(np.all(d(one)['variances']>0));self.assertAlmostEqual(d(one)['participation'],1);self.assertEqual(d(one)['numerical_rank'],1);self.assertEqual(d(np.ones_like(a))['participation'],0)
        q=np.linalg.qr(np.array([[1.,2,0],[0,1,3],[2,0,1]]))[0];self.assertAlmostEqual(d(one@q)['participation'],1);self.assertAlmostEqual(d(7*a)['participation'],3);self.assertEqual(d(a*np.array([1.,1e-4,1e-8]))['numerical_rank'],3)
    def test_gradients_and_closed_recurrence(self):
        import numpy as np
        n=self.ns;w=np.array([[.3,.2,.1],[-.1,.5,.2],[.4,-.2,.7]]);loss,g=n['objective'](w)
        for idx in np.ndindex(w.shape):
            p=w.copy();m=w.copy();p[idx]+=1e-6;m[idx]-=1e-6;self.assertAlmostEqual((n['objective'](p)[0]-n['objective'](m)[0])/2e-6,g[idx],places=8)
        trained,start,end=n['train']();np.testing.assert_allclose(np.diag(trained),np.array([.991,.964,.9])**1000,rtol=1e-12,atol=1e-18);self.assertLess(end,1e-9);self.assertAlmostEqual(start,.725)
    def test_finite_batch_and_scale_warning(self):
        import numpy as np
        n=self.ns;a,_=n['views']();self.assertLessEqual(n['diagnostics'](a[:2])['numerical_rank'],1);tiny=a*1e-6;self.assertAlmostEqual(n['diagnostics'](tiny)['participation'],3);self.assertLess(n['diagnostics'](tiny)['variances'].sum(),1e-10)
        with self.assertRaises(ValueError):n['diagnostics'](a[:1])

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
