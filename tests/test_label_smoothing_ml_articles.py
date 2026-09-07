from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'label-smoothing.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestLabelSmoothing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_target_gradient_and_finite_difference(self):
        import numpy as np
        n=self.ns;q=n['target_distribution'](3,1,.2);np.testing.assert_allclose(q,np.array([1,13,1])/15)
        z=np.array([.2,-.3,.7]);value,g,p=n['loss_grad'](z,1,.2);numerical=[]
        for i in range(3):
            d=np.eye(3)[i]*1e-6;numerical.append((n['loss_grad'](z+d,1,.2)[0]-n['loss_grad'](z-d,1,.2)[0])/2e-6)
        np.testing.assert_allclose(g,numerical,atol=1e-9);self.assertAlmostEqual(g.sum(),0)
        np.testing.assert_allclose(n['loss_grad'](np.zeros(3),1,.2)[1],[4/15,-8/15,4/15])
    def test_stationarity_shift_and_loss_decomposition(self):
        import numpy as np
        n=self.ns;q=n['target_distribution'](3,1,.2);np.testing.assert_allclose(n['loss_grad'](np.log(q),1,.2)[1],0,atol=1e-15)
        z=np.array([.2,-.3,.7]);a=n['loss_grad'](z,1,.2);b=n['loss_grad'](z+1000,1,.2)
        self.assertAlmostEqual(a[0],b[0],places=12);np.testing.assert_allclose(a[1],b[1],atol=1e-13)
        p=a[2];u=np.full(3,1/3);ref=.8*(-np.log(p[1]))+.2*np.sum(u*np.log(u/p))+.2*np.log(3)
        self.assertAlmostEqual(a[0],ref)
    def test_training_and_boundary_targets(self):
        import numpy as np
        n=self.ns;z,(value,g,p),losses=n['train']();self.assertTrue(all(a>b for a,b in zip(losses,losses[1:])))
        np.testing.assert_allclose(p,[1/15,13/15,1/15],atol=3e-6);self.assertAlmostEqual(z.sum(),0,places=13)
        np.testing.assert_allclose(n['target_distribution'](3,1,0),[0,1,0]);np.testing.assert_allclose(n['target_distribution'](3,1,1),[1/3]*3)
        for args in [(1,0,.2),(3,3,.2),(3,True,.2),(3,1,-.1),(3,1,float('nan'))]:
            with self.assertRaises(ValueError):n['target_distribution'](*args)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
