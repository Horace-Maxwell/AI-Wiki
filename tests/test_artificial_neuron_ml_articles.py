from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'artificial-neuron.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class NeuronTests(unittest.TestCase):
    def ns(self):
        ns={'__name__':'test'};exec(program(),ns);return ns
    def test_literal_update(self):
        n=self.ns()['neuron'];z,a,l,g,b=n([1,2],[2,-1],0,1)
        self.assertEqual((z,a,l,g,b),(0,0.5,0.125,[-0.125,-0.25],-0.125))
        result=n([1,2],[2.125,-0.75],0.125,1)
        self.assertEqual(result[0],0.75);self.assertLess(result[2],l)
    def test_finite_difference(self):
        n=self.ns()['neuron'];x=[0.3,-0.7];w=[0.2,0.8];b=0.1;eps=1e-5
        r=n(x,w,b,0.8)
        for j in range(2):
            wp=w.copy();wm=w.copy();wp[j]+=eps;wm[j]-=eps
            self.assertAlmostEqual((n(x,wp,b,0.8)[2]-n(x,wm,b,0.8)[2])/(2*eps),r[3][j],places=9)
        self.assertAlmostEqual((n(x,w,b+eps,0.8)[2]-n(x,w,b-eps,0.8)[2])/(2*eps),r[4],places=9)
    def test_contract_and_extremes(self):
        n=self.ns()['neuron']
        for args in [([],[],0,1),([1],[1,2],0,1),([float('nan')],[1],0,1),([1],[1],0,2)]:
            with self.assertRaises(ValueError):n(*args)
        self.assertEqual(n([1],[1000],0,1)[1],1)
        self.assertEqual(n([1],[-1000],0,1)[1],0)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
