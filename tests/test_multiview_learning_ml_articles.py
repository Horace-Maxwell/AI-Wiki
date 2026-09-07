from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'multiview-learning.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestMultiviewLearning(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)

    def test_whitening_and_constrained_solution(self):
        import numpy as np
        n=self.ns;x,y=n['data']();mx,my,a,b,s=n['fit_cca'](x,y);xx=np.cov(x,rowvar=False)+.01*np.eye(2);yy=np.cov(y,rowvar=False)+.01*np.eye(2);xy=(x-mx).T@(y-my)/31;self.assertAlmostEqual(a@xx@a,1);self.assertAlmostEqual(b@yy@b,1);self.assertAlmostEqual(a@xy@b,s[0]);root=n['inverse_root'](xx);np.testing.assert_allclose(root@xx@root,np.eye(2),atol=1e-14)
    def test_literal_signal_and_pca_correlations(self):
        import numpy as np
        n=self.ns;x,y=n['data']();mx,my,a,b,s=n['fit_cca'](x,y);expected=2/np.sqrt(1.04*4.09);self.assertAlmostEqual(n['correlation']((x-mx)@a,(y-my)@b),expected);c=32/31;expected_reg=2*c/np.sqrt((1.04*c+.01)*(4.09*c+.01));self.assertAlmostEqual(s[0],expected_reg);self.assertLess(abs(s[1]),1e-14);self.assertAlmostEqual(n['correlation'](x[:,1],y[:,1]),0)
    def test_pairing_translation_and_boundaries(self):
        import numpy as np
        n=self.ns;x,y=n['data']();old=n['fit_cca'](x,y);moved=n['fit_cca'](x+np.array([7.,-4]),y+np.array([2.,6]));np.testing.assert_allclose(old[-1],moved[-1],atol=1e-14);permuted=n['fit_cca'](x,y[np.random.default_rng(11).permutation(32)]);self.assertLess(permuted[-1][0],.5)
        with self.assertRaises(ValueError):n['fit_cca'](x,y[:-1])
        with self.assertRaises(ValueError):n['inverse_root'](np.zeros((2,2)))

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
