from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'multi-task-learning.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class MultiTaskTests(unittest.TestCase):
    def setUp(self):self.ns={'__name__':'test'};exec(program(),self.ns)
    def test_analytic_coupled_fit(self):
        from fractions import Fraction as F
        fn=self.ns['coupled_fit'];self.assertEqual(fn([[0,2],[2,4]],0),(1,3));self.assertEqual(fn([[0,2],[2,4]],1),(F(5,3),F(7,3)))
        a,b=fn([[0,2],[2,4]],F(3,2));self.assertEqual(a+b,4);self.assertEqual(a-b,F(-1,2))
        self.assertEqual((1+F(3,2))*a-F(3,2)*b,1)
    def test_exact_risk_and_invariance(self):
        from fractions import Fraction as F
        risk=self.ns['exact_risk'];self.assertEqual(risk((2,2),1),F(5,9));self.assertEqual(risk((0,4),1),F(7,3))
        for truth in [(2,2),(0,4)]:self.assertEqual(risk(truth,0),1)
        for lam in [0,F(1,2),2]:
            c=1/(1+2*F(lam));expected=(1+c*c)/2+(1-c)**2*4
            self.assertEqual(risk((0,4),lam),expected)
        fn=self.ns['coupled_fit'];a=fn([[1],[3]],1);self.assertEqual(fn([[3],[1]],1),a[::-1]);self.assertEqual(fn([[8],[10]],1),tuple(v+7 for v in a))
    def test_invalid_contracts(self):
        fn=self.ns['coupled_fit']
        for tasks in [[],[[1]],[[1],[]],[[True],[1]],[[float('nan')],[1]]]:
            with self.assertRaises(ValueError):fn(tasks)
        for lam in [-1,True,1001]:
            with self.assertRaises(ValueError):fn([[1],[2]],lam)
        with self.assertRaises(ValueError):self.ns['exact_risk']([1],1)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
