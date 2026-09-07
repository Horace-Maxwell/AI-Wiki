from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'moco.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestMoco(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_query_gradient_with_frozen_keys(self):
        import numpy as np
        n=self.ns;w,v,q,x,y=n['initial']();key,_=n['normalize'](y@v);loss,g=n['query_objective'](w,x,key,q)
        for k in range(4):
            d=np.eye(4)[k].reshape(2,2)*1e-6;self.assertAlmostEqual(g.ravel()[k],(n['query_objective'](w+d,x,key,q)[0]-n['query_objective'](w-d,x,key,q)[0])/2e-6,places=8)
    def test_fifo_old_keys_and_post_update_ema(self):
        import numpy as np
        n=self.ns;w,v,q,x,y=n['initial']();nw,nv,nq,loss,key=n['step'](w,v,q,x,y);np.testing.assert_allclose(key,n['normalize'](y@v)[0]);np.testing.assert_allclose(nv,.9*v+.1*nw);np.testing.assert_allclose(nq[:2],q[2:]);np.testing.assert_allclose(nq[2:],key);self.assertAlmostEqual(loss,.746128331,places=8)
        w2,v2,q2,loss2,key2=n['step'](nw,nv,nq,x,y);np.testing.assert_allclose(q2,np.r_[key,key2]);np.testing.assert_allclose(v2,.9*nv+.1*w2);self.assertGreater(loss2,loss)
    def test_momentum_limits_and_queue_capacity(self):
        import numpy as np
        n=self.ns;w,v,q,x,y=n['initial']()
        for m in (0.,1.):
            nw,nv,nq,loss,key=n['step'](w,v,q,x,y,momentum=m);np.testing.assert_allclose(nv,nw if m==0 else v);np.testing.assert_allclose(np.linalg.norm(nq,axis=1),1)
        with self.assertRaises(ValueError):n['step'](w,v,q[:1],x,y)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
