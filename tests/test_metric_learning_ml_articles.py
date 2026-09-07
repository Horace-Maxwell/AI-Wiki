from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'metric-learning.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestMetricLearning(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)

    def test_objective_gradient_away_from_hinges(self):
        import numpy as np
        n=self.ns;m=np.diag([.1,.005]);loss,g,active=n['objective'](m);self.assertGreater(active,0)
        for idx in np.ndindex((2,2)):
            p=m.copy();q=m.copy();p[idx]+=1e-6;q[idx]-=1e-6;self.assertAlmostEqual((n['objective'](p)[0]-n['objective'](q)[0])/2e-6,g[idx],places=7)
    def test_projection_and_pseudometric(self):
        import numpy as np
        n=self.ns;np.testing.assert_allclose(n['project_psd'](np.diag([2.,-1])),np.diag([2.,0]));m=n['project_psd'](np.array([[1.,3],[-1,-2]]));np.testing.assert_allclose(m,m.T);self.assertGreaterEqual(np.linalg.eigvalsh(m).min(),-1e-14)
        delta=np.array([0.,8]);self.assertEqual(delta@np.diag([.91,0])@delta,0);self.assertGreater((2-0)**2,(1-0)**2+(2-1)**2)
    def test_training_success_is_not_optimality(self):
        import numpy as np
        n=self.ns;m,start,end=n['train']();self.assertEqual(n['nearest'](np.eye(2))[1],0);self.assertEqual(n['nearest'](m)[1],1);self.assertLess(end,start);self.assertAlmostEqual(end,.0091,places=6);candidate=n['objective'](np.diag([.25,0]))[0];self.assertAlmostEqual(candidate,.0025);self.assertLess(candidate,end)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
