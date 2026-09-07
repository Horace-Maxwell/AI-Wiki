from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'contrastive-learning.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestContrastiveLearning(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_four_parameter_pair_gradient(self):
        import numpy as np
        n=self.ns;w=np.array([[.5,.2],[-.1,.8]]);loss,g,z=n['objective'](w)
        for k in range(4):
            d=np.eye(4)[k].reshape(2,2)*1e-6;self.assertAlmostEqual(g.ravel()[k],(n['objective'](w+d)[0]-n['objective'](w-d)[0])/2e-6,places=8)
    def test_training_preserves_signal_suppresses_nuisance(self):
        import numpy as np
        n=self.ns;w=np.diag([.5,1.]);start=n['objective'](w)[0]
        for _ in range(500):w-=.05*n['objective'](w)[1]
        loss,g,z=n['objective'](w);self.assertLess(loss,.011);self.assertLess(loss,start);self.assertGreater(w[0,0],1.3);self.assertLess(abs(w[1,1]),1e-5)
    def test_collapsed_stationary_point_and_pair_order(self):
        import numpy as np
        n=self.ns;loss,g,z=n['objective'](np.zeros((2,2)));self.assertAlmostEqual(loss,.5*np.logaddexp(0,1));np.testing.assert_allclose(g,0);w=np.diag([.5,1.]);a=n['objective'](w);b=n['objective'](w,[(j,i) for i,j in n['POS']],[(j,i) for i,j in n['NEG']]);self.assertAlmostEqual(a[0],b[0]);np.testing.assert_allclose(a[1],b[1])

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
