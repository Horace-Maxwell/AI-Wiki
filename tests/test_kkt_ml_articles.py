from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'kkt.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class KKTArticles(unittest.TestCase):
    def setUp(self):self.m={'__name__':'example_test'};exec(program(),self.m)
    def test_literal_optima_and_zero_active_multiplier(self):
        F=self.m['F'];solve=self.m['solve_box']
        for a,expected in [(-2,(F(0),F(2),F(0),F(2))),(F(1,3),(F(1,3),F(0),F(0),F(0))),(1,(F(1),F(0),F(0),F(0))),(3,(F(1),F(0),F(2),F(2)))]:self.assertEqual(solve(a),expected)
    def test_each_condition_rejects_a_different_forgery(self):
        F=self.m['F'];cases=[((2,2,0,0),'primal'),((1,0,-1,0),'dual'),((1,0,0,0),'stationarity'),((0,F(1,2),F(1,2),0),'complementary')]
        for args,failed in cases:
            checks=self.m['conditions'](*args)
            self.assertEqual([k for k,v in checks.items() if not v],[failed])
    def test_contract_and_nonconvex_counterexample(self):
        for value in [True,1.0,'1']:
            with self.assertRaises(ValueError):self.m['solve_box'](value)
        f=lambda x:-x*x
        self.assertLess(f(1),f(0));self.assertEqual(-2*0,0)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
