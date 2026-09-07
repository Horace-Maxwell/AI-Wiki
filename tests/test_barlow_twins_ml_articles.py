from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'barlow-twins.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestBarlowTwins(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_both_view_gradients_through_statistics(self):
        import numpy as np
        n=self.ns;a,b=n['views']();w=np.array([[1.,.3,0],[.1,1,.2],[.3,-.1,1]]);a=a@w;b=b@w;loss,ga,gb,c=n['loss_gradient'](a,b)
        for k in range(a.size):
            d=np.eye(a.size)[k].reshape(a.shape)*1e-6;self.assertAlmostEqual(ga.ravel()[k],(n['loss_gradient'](a+d,b)[0]-n['loss_gradient'](a-d,b)[0])/2e-6,places=7);self.assertAlmostEqual(gb.ravel()[k],(n['loss_gradient'](a,b+d)[0]-n['loss_gradient'](a,b-d)[0])/2e-6,places=7)
    def test_shared_map_training_and_ideal_design(self):
        import numpy as np
        n=self.ns;a,b=n['views']();w=np.array([[1.,.3,0],[.1,1,.2],[.3,-.1,1]]);start=n['loss_gradient'](a@w,b@w)[0]
        for _ in range(400):loss,ga,gb,c=n['loss_gradient'](a@w,b@w);w-=.1*(a.T@ga+b.T@gb)
        self.assertLess(n['loss_gradient'](a@w,b@w)[0],1e-4);self.assertLess(n['loss_gradient'](a@w,b@w)[0],start);self.assertLess(n['loss_gradient'](a,a)[0],1e-14)
    def test_constant_and_rank_limited_batches(self):
        import numpy as np
        n=self.ns;loss,ga,gb,c=n['loss_gradient'](np.ones((4,3)),np.ones((4,3)));self.assertEqual(loss,3);np.testing.assert_allclose(ga,0);np.testing.assert_allclose(gb,0);small=np.array([[1.,2,3],[-1,-2,-3]]);loss,ga,gb,c=n['loss_gradient'](small,small);self.assertEqual(np.linalg.matrix_rank(c),1);self.assertAlmostEqual(loss,.6,places=7)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
