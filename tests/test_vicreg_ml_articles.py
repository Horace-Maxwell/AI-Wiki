from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'vicreg.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestVicreg(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)

    def test_feature_and_shared_gradients(self):
        import numpy as np
        n=self.ns; a,b=n['views']();w=.3*np.array([[1.,.3,0],[.1,1,.2],[.3,-.1,1]]);aa=a@w;bb=b@w;loss,ga,gb,_=n['loss_gradient'](aa,bb);h=1e-6
        for branch in range(2):
            for idx in np.ndindex(aa.shape):
                plus=[aa.copy(),bb.copy()];minus=[aa.copy(),bb.copy()];plus[branch][idx]+=h;minus[branch][idx]-=h
                self.assertAlmostEqual((n['loss_gradient'](*plus)[0]-n['loss_gradient'](*minus)[0])/(2*h),(ga,gb)[branch][idx],places=6)
        gw=a.T@ga+b.T@gb
        for idx in np.ndindex(w.shape):
            p=w.copy();m=w.copy();p[idx]+=h;m[idx]-=h
            self.assertAlmostEqual((n['loss_gradient'](a@p,b@p)[0]-n['loss_gradient'](a@m,b@m)[0])/(2*h),gw[idx],places=6)
    def test_constant_and_covariance_conventions(self):
        import numpy as np
        f=self.ns['loss_gradient'];c=np.ones((4,3));loss,ga,gb,parts=f(c,c);self.assertAlmostEqual(loss,24.75);np.testing.assert_array_equal(ga,0);np.testing.assert_array_equal(gb,0)
        with self.assertRaises(ValueError):f(c[:1],c[:1])
        a=np.array([[0.],[2.]]);out=f(a,a);self.assertEqual(out[3][1],0);self.assertEqual(out[3][2],0)
        small=np.array([[0.],[1.]]);self.assertAlmostEqual(f(small,small)[3][1],1-np.sqrt(.5+1e-4))
    def test_training_and_rank_limit(self):
        import numpy as np
        w,start,result=self.ns['train']();self.assertLess(result[0],.161);self.assertGreater(start,15);a,b=self.ns['views']();self.assertTrue(np.all(np.std(a@w,axis=0,ddof=1)>.999))
        x=np.array([[1.,2,3,4],[-1,0,1,2],[0,3,2,1]]);self.assertLessEqual(np.linalg.matrix_rank(np.cov(x,rowvar=False)),2)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
