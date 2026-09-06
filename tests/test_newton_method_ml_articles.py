from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'newton-method.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class NewtonArticles(unittest.TestCase):
    def setUp(self):self.m={'__name__':'example_test'};exec(program(),self.m)
    def test_backtracking_and_analytic_minimum(self):
        import math
        x,rows=self.m['damped_newton'](-4)
        self.assertEqual(rows[0]['step'],1/16)
        self.assertLess(abs(x),1e-9);self.assertLessEqual(abs(math.expm1(x)),1e-10)
        full=-4-math.expm1(-4)/math.exp(-4)
        self.assertGreater(self.m['loss'](full),self.m['loss'](-4))
        for row in rows:
            self.assertLess(row['slope'],0)
            self.assertLessEqual(row['next_loss'],row['loss']+0.25*row['step']*row['slope'])
    def test_other_starts_and_zero(self):
        import math
        self.assertEqual(self.m['damped_newton'](0),(0.0,[]))
        for start in [-10,-1,2,10]:
            x,rows=self.m['damped_newton'](start)
            self.assertLessEqual(abs(math.expm1(x)),1e-10)
            self.assertTrue(all(math.isfinite(v['next_loss']) for v in rows))
        self.assertEqual(self.m['loss'](1000),math.inf)
    def test_contract(self):
        for start,tol in [(True,1e-10),(11,1e-10),(float('nan'),1e-10),(1,0),(1,True),(1,1e-20)]:
            with self.assertRaises(ValueError):self.m['damped_newton'](start,tol)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
