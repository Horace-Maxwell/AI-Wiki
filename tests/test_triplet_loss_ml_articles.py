from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'triplet-loss.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestTripletLoss(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)

    def test_normalized_gradients_and_scaling(self):
        import numpy as np
        n=self.ns;u=n['initial']();loss,g,*_=n['objective'](u)
        for idx in np.ndindex(u.shape):
            p=u.copy();m=u.copy();p[idx]+=1e-6;m[idx]-=1e-6;self.assertAlmostEqual((n['objective'](p)[0]-n['objective'](m)[0])/2e-6,g[idx],places=7)
        scaled=u*np.array([[2.],[3.],[.5]]);self.assertAlmostEqual(n['objective'](scaled)[0],loss);np.testing.assert_allclose(np.sum(g*u,axis=1),0,atol=1e-14)
    def test_mining_strict_bounds_and_infeasibility(self):
        import numpy as np
        n=self.ns;self.assertEqual(n['semi_hard'](.4,[.1,.5,.8,1.4],.5),1);self.assertIsNone(n['semi_hard'](.4,[.4,.9],.5));self.assertIsNone(n['semi_hard'](.4,[.1,1.4],.5))
        best=np.array([[1.,0],[1,0],[-1,0]]);self.assertEqual(n['objective'](best,5)[0],1);self.assertEqual(n['objective'](best,4)[0],0);np.testing.assert_array_equal(n['objective'](best,4)[1],0)
        with self.assertRaises(ValueError):n['objective'](np.zeros((3,2)))
    def test_training_clears_margin(self):
        import numpy as np
        n=self.ns;u=n['initial']();self.assertGreater(n['objective'](u)[0],.5)
        for _ in range(30):u-=.05*n['objective'](u)[1]
        loss,g,dp,dn=n['objective'](u);self.assertEqual(loss,0);self.assertGreaterEqual(dn-dp,.2);self.assertLess(dp,.04);self.assertLessEqual(dn,4);np.testing.assert_array_equal(g,0)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
