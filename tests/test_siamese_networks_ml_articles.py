from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'siamese-networks.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestSiameseNetworks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)

    def test_all_shared_parameter_gradients(self):
        import numpy as np
        n=self.ns;t=n['initial']();loss,g,p=n['objective'](t)
        for i in range(5):
            a=t.copy();b=t.copy();a[i]+=1e-6;b[i]-=1e-6;self.assertAlmostEqual((n['objective'](a)[0]-n['objective'](b)[0])/2e-6,g[i],places=7)
        x=n['X'];h=np.tanh(x@t[:4].reshape(2,2));left=np.zeros((2,2));right=left.copy()
        for probability,(i,j,y) in zip(p,n['PAIRS']):
            v=-2*(probability-y)*(h[i]-h[j]);left+=np.outer(x[i],v*(1-h[i]**2));right+=np.outer(x[j],-v*(1-h[j]**2))
        np.testing.assert_allclose(g[:4].reshape(2,2),(left+right)/6);self.assertGreater(np.linalg.norm(right),.01)
    def test_pair_symmetry_and_collapse(self):
        import numpy as np
        n=self.ns;t=n['initial']();h=np.tanh(n['X']@t[:4].reshape(2,2))
        for i,j,y in n['PAIRS']:self.assertEqual(t[4]-np.sum((h[i]-h[j])**2),t[4]-np.sum((h[j]-h[i])**2))
        z=np.zeros(5);loss,g,p=n['objective'](z);np.testing.assert_array_equal(p,np.full(6,.5));self.assertAlmostEqual(loss,np.log(2));np.testing.assert_array_equal(g[:4],0)
    def test_training_and_cached_gallery(self):
        import numpy as np
        n=self.ns;t,start,(end,g,p)=n['train']();self.assertLess(end,.036);self.assertLess(end,start);self.assertTrue(np.all(p[:2]>.92));self.assertTrue(np.all(p[2:]<.013));h=np.tanh(n['X']@t[:4].reshape(2,2));d=np.sum((h[[1,3],None,:]-h[None,[0,2],:])**2,axis=2);np.testing.assert_array_equal(d.argmin(axis=1),[0,1])

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
