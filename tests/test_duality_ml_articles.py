from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'duality.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class DualityArticles(unittest.TestCase):
    def setUp(self):self.m={'__name__':'example_test'};exec(program(),self.m)
    def test_literal_bounds_and_gap(self):
        F=self.m['F'];c=self.m['certificate']
        self.assertEqual(c(1,3,3,1),(F(3,2),F(2),F(1,2)))
        self.assertEqual(c(1,3,3,2),(F(2),F(2),F(0)))
        self.assertEqual(c(1,3,4,2),(F(2),F(9,2),F(5,2)))
        self.assertEqual(self.m['optimum'](3,1),(F(3),F(0)))
    def test_bounds_against_known_optimum_for_varied_pairs(self):
        F=self.m['F'];c=self.m['certificate']
        for a,b in [(F(1),F(3)),(F(3),F(1)),(F(-1,2),F(1,3))]:
            xopt,lopt=self.m['optimum'](a,b);expected=max(b-a,0)**2/2
            self.assertEqual(c(a,b,xopt,lopt),(expected,expected,0))
            for x in [b,b+F(1,2),b+3]:
                for lam in [F(0),F(1,2),F(2)]:
                    lower,upper,gap=c(a,b,x,lam)
                    self.assertLessEqual(lower,expected);self.assertGreaterEqual(upper,expected)
                    self.assertEqual(gap,(x-a-lam)**2/2+lam*(x-b))
    def test_invalid_certificate_and_sign_counterexample(self):
        for args in [(1,3,2,1),(3,1,3,-2),(1,3,3,True),(1.0,3,3,1)]:
            with self.assertRaises(ValueError):self.m['certificate'](*args)
        self.assertEqual((-2)*(1-3)-(-2)**2/2,2)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
