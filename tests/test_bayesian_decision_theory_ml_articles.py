from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'bayesian-decision-theory.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class BayesianDecisionTests(unittest.TestCase):
    def setUp(self):
        self.ns={'__name__':'test'};exec(program(),self.ns)
        from fractions import Fraction
        self.F=Fraction;self.losses=[[0,10],[1,0],[Fraction(1,2)]*2]
    def test_posterior_risks_and_boundaries(self):
        F=self.F;p,e=self.ns['posterior']([F(9,10),F(1,10)],[F(2,5),F(9,10)])
        self.assertEqual((p,e),([F(4,5),F(1,5)],F(9,20)))
        self.assertEqual(self.ns['decision'](p,self.losses),([2,F(4,5),F(1,2)],[2]))
        for value,ties in [(F(1,20),[0,2]),(F(1,2),[1,2])]:
            self.assertEqual(self.ns['decision']([1-value,value],self.losses)[1],ties)
        self.assertEqual(self.ns['decision']([F(10,11),F(1,11)],self.losses[:2])[1],[0,1])
    def test_loss_choice_scaling_and_information(self):
        F=self.F;p=[F(4,5),F(1,5)];fn=self.ns['decision']
        self.assertEqual(fn(p,[[0,1],[1,0]])[1],[0]);self.assertEqual(fn(p,self.losses[:2])[1],[1])
        a,b=fn(p,[[7*v for v in row] for row in self.losses]);self.assertEqual(a,[14,F(28,5),F(7,2)]);self.assertEqual(b,[2])
        info=self.ns['perfect_information_value'];self.assertEqual(info(p,self.losses[:2],F(1,2)),(F(4,5),F(3,10)))
        self.assertEqual(info([1,0],self.losses[:2]),(0,0));self.assertEqual(info(p,[[2,2]],3),(0,-3))
    def test_invalid_contracts(self):
        fn=self.ns['decision'];F=self.F
        for p,losses in [([F(1,3)]*2,self.losses),([1,0],[]),([1,0],[[0]]),([1,0],[[0,-1]]),([True,0],self.losses),([1,0],[[0,False]])]:
            with self.assertRaises(ValueError):fn(p,losses)
        for likelihood in [[0,0],[F(1,2)],[-1,1]]:
            with self.assertRaises(ValueError):self.ns['posterior']([F(1,2)]*2,likelihood)
        with self.assertRaises(ValueError):self.ns['perfect_information_value']([1,0],self.losses,-1)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
