from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'clustering-self-supervision.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestClusteringSelfSupervision(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)

    def test_balancing_and_fractional_counterexample(self):
        import numpy as np
        n=self.ns;s=np.array([[2.,0,0],[2.,0,0]]);q=n['assignments'](s);np.testing.assert_allclose(q.sum(axis=1),1);np.testing.assert_allclose(q.sum(axis=0),2/3);np.testing.assert_allclose(q,1/3);np.testing.assert_array_equal(q.argmax(axis=1),[0,0])
        shifted=n['assignments'](s+5);np.testing.assert_allclose(shifted,q)
        with self.assertRaises(ValueError):n['assignments'](np.array([[1000.,-1000.]]),epsilon=.01)
    def test_frozen_swapped_gradients(self):
        import numpy as np
        n=self.ns;w=n['initial']();target=n['targets'](w);loss,g=n['objective'](w,target)
        for idx in np.ndindex(w.shape):
            p=w.copy();m=w.copy();p[idx]+=1e-6;m[idx]-=1e-6;self.assertAlmostEqual((n['objective'](p,target)[0]-n['objective'](m,target)[0])/2e-6,g[idx],places=7)
    def test_training_and_uniform_stationary_point(self):
        import numpy as np
        n=self.ns;w,start,end=n['train']();self.assertLess(end,.145);self.assertGreater(start,.9);q=n['targets'](w)[0];np.testing.assert_allclose(q.sum(axis=0),2,atol=1e-7);np.testing.assert_array_equal(np.bincount(q.argmax(axis=1),minlength=3),[2,2,2]);z=np.zeros((2,2));loss,g=n['objective'](z,n['targets'](z));self.assertAlmostEqual(loss,np.log(3));np.testing.assert_array_equal(g,0)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
