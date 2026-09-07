from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'simclr.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestSimclr(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_eight_parameter_shared_gradient(self):
        import numpy as np
        n=self.ns;t=n['initial']();loss,g,z,p=n['objective'](t)
        for k in range(8):
            d=np.eye(8)[k]*1e-6;self.assertAlmostEqual(g[k],(n['objective'](t+d)[0]-n['objective'](t-d)[0])/2e-6,places=7)
    def test_masks_partner_count_and_training(self):
        import numpy as np
        n=self.ns;t=n['initial']();start=n['objective'](t)[0]
        for _ in range(150):t-=.03*n['objective'](t)[1]
        loss,g,z,p=n['objective'](t);self.assertLess(loss,start);self.assertLess(loss,.13);np.testing.assert_allclose(p.sum(axis=1),1);np.testing.assert_allclose(np.diag(p),0);self.assertTrue(np.all(p[np.arange(6),np.arange(6)^1]>.87));np.testing.assert_allclose(np.linalg.norm(z,axis=1),1)
    def test_degenerate_batches_and_full_pair_permutation(self):
        import numpy as np
        n=self.ns;t=n['initial']();loss,g,_,_=n['objective'](t,n['views']()[:2]);self.assertEqual(loss,0);np.testing.assert_allclose(g,0);loss,g,_,_=n['objective'](t,np.tile([[1.,0]],(6,1)));self.assertAlmostEqual(loss,np.log(5));np.testing.assert_allclose(g,0,atol=1e-14);a=n['objective'](t);b=n['objective'](t,n['views']()[[4,5,0,1,2,3]]);self.assertAlmostEqual(a[0],b[0]);np.testing.assert_allclose(a[1],b[1],atol=1e-14)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
