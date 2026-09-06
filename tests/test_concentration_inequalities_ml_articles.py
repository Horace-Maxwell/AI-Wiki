from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'concentration-inequalities.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class ConcentrationArticles(unittest.TestCase):
    def setUp(self):self.m={'__name__':'test'};exec(program(),self.m)
    def test_literal_tail_and_boundary(self):
        F=self.m['F'];exact,cheb,hoeff=self.m['compare'](20,F(1,5))
        self.assertEqual(exact,F(15115,131072));self.assertEqual(cheb,F(5,16));self.assertLess(float(cheb),hoeff)
        self.assertEqual(self.m['compare'](2,F(1,2))[0],F(1,2))
    def test_bounds_on_exact_grid(self):
        F=self.m['F']
        for n in [2,10,20,40]:
            for eps in [F(1,10),F(1,5),F(3,10),F(1,2),F(3,4)]:
                exact,cheb,hoeff=self.m['compare'](n,eps)
                self.assertLessEqual(exact,cheb);self.assertLessEqual(float(exact),hoeff+1e-15)
        self.assertLessEqual(2*self.m['exp'](-2*185*0.1**2),0.05)
        self.assertGreater(2*self.m['exp'](-2*184*0.1**2),0.05)
    def test_contract(self):
        for n,e in [(0,1),(True,1),(201,1),(2,0),(2,0.2),(2,True)]:
            with self.assertRaises(ValueError):self.m['compare'](n,e)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
