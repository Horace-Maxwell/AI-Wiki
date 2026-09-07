from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'dino.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestDino(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)

    def test_frozen_student_gradient(self):
        import numpy as np
        n=self.ns;s=n['initial']();targets=n['targets'](s.copy(),np.zeros(3));loss,g,pairs=n['objective'](s,targets);self.assertEqual(pairs,4)
        for idx in np.ndindex(s.shape):
            p=s.copy();m=s.copy();p[idx]+=1e-6;m[idx]-=1e-6
            self.assertAlmostEqual((n['objective'](p,targets)[0]-n['objective'](m,targets)[0])/2e-6,g[idx],places=7)
    def test_update_order_and_center(self):
        import numpy as np
        n=self.ns;s=n['initial']();t=s.copy();c=np.zeros(3);sn,tn,cn,_=n['step'](s,t,c)
        np.testing.assert_allclose(tn,.9*t+.1*sn);np.testing.assert_allclose(cn,[.0013333333333333333,.005333333333333333,-.0033333333333333335],atol=1e-15)
        x=np.array([[1.,2,3],[2,0,-1]]);np.testing.assert_allclose(n['softmax'](x),n['softmax'](x-x.mean(axis=1,keepdims=True)))
        self.assertGreater(np.max(np.abs(n['softmax'](x)-n['softmax'](x-np.array([.2,.7,-.3])))),.05)
    def test_stationary_and_training(self):
        import numpy as np
        n=self.ns;z=np.zeros((2,3));loss,g,pairs=n['objective'](z,n['targets'](z,np.zeros(3)));self.assertAlmostEqual(loss,np.log(3))
        # exp(-log(3)) and 1/3 can differ by one ulp across libm/NumPy builds.
        # With bounded crops and temperature 0.5, allow only machine-scale residuals.
        np.testing.assert_allclose(g,0,rtol=0,atol=8*np.finfo(float).eps)
        s=n['initial']();t=s.copy();c=np.zeros(3)
        for _ in range(150):s,t,c,_=n['step'](s,t,c)
        self.assertLess(n['objective'](s,n['targets'](t,c))[0],.13);p=np.concatenate(n['targets'](t,c));np.testing.assert_allclose(p.sum(axis=1),1);np.testing.assert_allclose(p.mean(axis=0),1/3,atol=.001)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
