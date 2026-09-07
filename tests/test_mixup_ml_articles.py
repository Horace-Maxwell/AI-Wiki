from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'mixup.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestMixup(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_convex_targets_and_endpoints(self):
        import numpy as np
        n=self.ns;x=np.array([[1,1,0,0],[0,0,1,1]]);q=np.eye(2)
        mx,mq=n['mixup'](x,q,[1,0],.25);np.testing.assert_array_equal(mx[0],[.25,.25,.75,.75]);np.testing.assert_array_equal(mq[0],[.25,.75])
        for lam,order in [(1,[0,1]),(0,[1,0])]:
            a,b=n['mixup'](x,q,[1,0],lam);np.testing.assert_array_equal(a,x[order]);np.testing.assert_array_equal(b,q[order])
        np.testing.assert_array_equal(x,[[1,1,0,0],[0,0,1,1]])
    def test_target_linearity_and_derivative(self):
        import numpy as np
        n=self.ns;x=np.array([[.25,.25,.75,.75]]);w=np.array([[.1,-.2],[.3,.2],[-.1,.4],[.2,-.3]]);q=np.array([[.25,.75]])
        value,g,_=n['loss_gradient'](x,q,w);v0=n['loss_gradient'](x,np.array([[1.,0.]]),w)[0];v1=n['loss_gradient'](x,np.array([[0.,1.]]),w)[0];self.assertAlmostEqual(value,.25*v0+.75*v1)
        for i in range(4):
            d=np.zeros_like(w);d[i,0]=1e-6;fd=(n['loss_gradient'](x,q,w+d)[0]-n['loss_gradient'](x,q,w-d)[0])/2e-6;self.assertAlmostEqual(g[i,0],fd,places=8)
    def test_training_and_invalid_pairings(self):
        import numpy as np
        n=self.ns;x,q,mx,mq,w=n['train']();value,_,p=n['loss_gradient'](mx,mq,w)
        np.testing.assert_allclose(p,mq,atol=1.2e-5);self.assertAlmostEqual(value,-.25*np.log(.25)-.75*np.log(.75),places=8)
        for perm,lam in [([0,0],.5),([0,1],-1),([0,1],float('nan'))]:
            with self.assertRaises(ValueError):n['mixup'](x,q,perm,lam)
        self.assertNotEqual((.5*(-1)+.5*1)**2,.5*1+.5*1)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
