from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'sparse-autoencoders.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestSparseAutoencoders(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_all_seventeen_gradients(self):
        import numpy as np
        n=self.ns;t=n['initial']();loss,g,mean,r=n['objective'](t)
        for k in range(17):
            d=np.eye(17)[k]*1e-6;self.assertAlmostEqual(g[k],(n['objective'](t+d)[0]-n['objective'](t-d)[0])/2e-6,places=8)
    def test_training_activity_and_nonhard_target(self):
        import numpy as np
        n=self.ns;t0,o0=n['train'](0.);t1,o1=n['train'](1.);self.assertTrue(np.all(o1[2]<.13));self.assertTrue(np.all(o0[2]>.5));self.assertFalse(np.allclose(o1[2],.1,atol=1e-3));self.assertGreater(o1[3],o0[3])
    def test_mean_equivalence_and_sigmoid_chain(self):
        import numpy as np
        n=self.ns;a=np.array([[.2,0],[0,.2]]);b=np.full((2,2),.1);np.testing.assert_allclose(a.mean(axis=0),b.mean(axis=0));self.assertFalse(np.array_equal(a,b))
        t=n['initial']();g0=n['objective'](t,0.,decay=0)[1];g1=n['objective'](t,1.,decay=0)[1];w=t[:6].reshape(2,3);h=1/(1+np.exp(-(n['X']@w+t[6:9])));mean=h.mean(axis=0);term=-.1/mean+.9/(1-mean);expected=np.mean(h*(1-h)*term,axis=0);np.testing.assert_allclose((g1-g0)[6:9],expected);self.assertGreater(np.linalg.norm(expected-term),1)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
