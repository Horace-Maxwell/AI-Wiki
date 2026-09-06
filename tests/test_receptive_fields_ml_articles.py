from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'receptive-fields.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class ReceptiveTests(unittest.TestCase):
    def ns(self):
        n={'__name__':'test'};exec(program(),n);return n
    def test_literal_geometry_and_derivatives(self):
        f=self.ns()['trace_network'];r=f(list(range(8)),[([1,1,1],2,1,1),([1,1],1,1,0)])
        self.assertEqual((r['span'],r['jump'],r['left']),(5,2,-1));self.assertEqual(r['supports'][0],{0,1,2,3});self.assertEqual(r['coefficients'][0],[1,2,1,1,0,0,0,0])
        r=f(list(range(7)),[([1,1],1,2,0)]*2);self.assertEqual(r['supports'][0],{0,2,4});self.assertEqual(r['span'],5)
        r=f(list(range(1,8)),[([1,2,1],1,1,0)]*3);self.assertEqual(r['coefficients'][0],[1,6,15,20,15,6,1]);self.assertEqual(r['values'][0],256)
        r=f([1,2,3],[([1,1],1,1,0),([1,-1],1,1,0)]);self.assertEqual(r['supports'][0],{0,1,2});self.assertEqual(r['coefficients'][0],[1,0,-1])
    def test_finite_differences(self):
        n=self.ns();f=n['trace_network'];F=n['F'];x=[1,3,-1,2,0,4];layers=[([1,-2,1],1,1,1),([2,1],2,1,0)];r=f(x,layers);e=F(1,1000)
        for i in range(len(x)):
            plus=x.copy();minus=x.copy();plus[i]+=e;minus[i]-=e;a=f(plus,layers)['values'];b=f(minus,layers)['values']
            self.assertEqual([(v-w)/(2*e) for v,w in zip(a,b)],[row[i] for row in r['coefficients']])
    def test_contract_and_identity(self):
        f=self.ns()['trace_network'];r=f([1,2,3],[([1],1,1,0)]);self.assertEqual(r['values'],[1,2,3]);self.assertEqual((r['span'],r['jump'],r['left']),(1,1,0))
        for x,layers in [([],[]),([1],[([1,1,1],1,1,0)]),([1],[([1],0,1,0)]),([float('inf')],[]),([1],[([1],1,True,0)])]:
            with self.assertRaises(ValueError):f(x,layers)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
