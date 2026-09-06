from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'lagrange-multipliers.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class LagrangeArticles(unittest.TestCase):
    def setUp(self):self.m={'__name__':'example_test'};exec(program(),self.m)
    def test_literal_solutions_and_negative_multiplier(self):
        F=self.m['F'];solve=self.m['project_sum']
        self.assertEqual(solve([3,1],2),([F(2),F(0)],F(1),F(1)))
        self.assertEqual(solve([3,1],3),([F(5,2),F(1,2)],F(1,2),F(1,4)))
        self.assertEqual(solve([3,1],6),([F(4),F(2)],F(-1),F(1)))
        self.assertEqual(solve([7],-2),([F(-2)],F(9),F(81,2)))
    def test_complete_feasible_direction_identity(self):
        F=self.m['F'];a=[F(5),F(-2),F(4)];x,nu,loss=self.m['project_sum'](a,1)
        for d in [[F(1),F(-1),F(0)],[F(2),F(3),F(-5)],[F(1,2),F(1,3),F(-5,6)]]:
            z=[u+v for u,v in zip(x,d)]
            self.assertEqual(sum(z),1)
            actual=sum((u-v)**2 for u,v in zip(z,a))/2
            self.assertEqual(actual-loss,sum(v*v for v in d)/2)
    def test_input_contract(self):
        for a,b in [([],1),([1]*33,0),([True],0),([1.0],0),([1],False)]:
            with self.assertRaises(ValueError):self.m['project_sum'](a,b)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
