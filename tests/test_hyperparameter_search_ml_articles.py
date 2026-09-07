from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'hyperparameter-search.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestHyperparameterSearch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_normal_equation_and_selection(self):
        import numpy as np
        n=self.ns;x=np.array([-1.,-.5,0,.5,1]);y=x*x+np.array([.1,-.1,0,.1,-.1]);v=np.array([-.75,-.25,.25,.75])
        winner,rows=n['search']([(d,r) for d in (1,2,3) for r in (.001,.1,10)],x,y,v,v*v)
        self.assertEqual((winner['degree'],winner['penalty']),(2,.001));self.assertAlmostEqual(winner['score'],.000501159,places=9)
        X=np.vander(x,3,increasing=True);b=winner['coef']
        np.testing.assert_allclose(X.T@(X@b-y)/5+.001*np.array([0,1,1])*b,0,atol=1e-14)
        self.assertEqual(winner['score'],min(r['score'] for r in rows))
    def test_budget_seed_and_literal_baseline(self):
        import numpy as np,inspect
        n=self.ns;r=n['Random'](7);c=[(r.choice((1,2,3)),10**r.uniform(-3,1)) for _ in range(9)]
        x=np.array([-1.,-.5,0,.5,1]);y=x*x+np.array([.1,-.1,0,.1,-.1]);v=np.array([-.75,-.25,.25,.75])
        w,rows=n['search'](c,x,y,v,v*v);self.assertEqual(len(rows),9);self.assertEqual(w['degree'],2);self.assertAlmostEqual(w['penalty'],.001723622,places=9)
        self.assertAlmostEqual(np.mean((y.mean()-v*v)**2),.09765625)
        self.assertEqual(list(inspect.signature(n['search']).parameters),['candidates','train_x','train_y','valid_x','valid_y'])
        self.assertAlmostEqual(1-.9**10,.6513215599)
    def test_rejections_and_ties(self):
        n=self.ns
        for degree,penalty in [(0,.1),(2,0),(4,.1),(2,float('nan'))]:
            with self.assertRaises(ValueError):n['fit']([0,1],[0,1],degree,penalty)
        with self.assertRaises(ValueError):n['search']([],[0],[0],[1],[1])
        with self.assertRaises(ValueError):n['fit']([0,1],[0],1,.1)
        w,_=n['search']([(1,.1),(1,.1)],[0,1],[0,1],[.5],[.5]);self.assertEqual(w['trial'],0)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
