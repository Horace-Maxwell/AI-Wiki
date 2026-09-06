from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'vanishing-gradients.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class VanishingTests(unittest.TestCase):
    def ns(self):
        ns={'__name__':'test'};exec(program(),ns);return ns
    def test_exact_transport_and_order(self):
        ns=self.ns();F=ns['F'];f=ns['backward'];a=[[2,0],[0,F(1,2)]];b=[[F(1,2),0],[0,2]]
        self.assertEqual(f([a]*10,[0,1]),[0,F(1,1024)])
        self.assertEqual(f([a]*10,[1,0]),[1024,0]);self.assertEqual(f([a,b]*5,[1,1]),[1,1])
        self.assertEqual(f([[[1,1],[0,1]],[[1,0],[1,1]]],[2,3]),[5,8])
        self.assertEqual(f([],[2,3]),[2,3])
    def test_sigmoid_chain(self):
        ns=self.ns();f=ns['sigmoid_chain']
        for depth in (0,1,5,20):
            for w in (2,4):self.assertEqual(f(0.5,w,depth),(0.5,(w/4)**depth))
        eps=1e-5
        for x,w in [(0.4,2),(0.6,4)]:
            self.assertAlmostEqual((f(x+eps,w,4)[0]-f(x-eps,w,4)[0])/(2*eps),f(x,w,4)[1],places=8)
    def test_contract(self):
        ns=self.ns()
        for m,g in [([[[1]]],[1,1]),([],[]),([[[5,0],[0,1]]],[1,0]),([],[1.0,0])]:
            with self.assertRaises(ValueError):ns['backward'](m,g)
        for depth in (-1,21,True):
            with self.assertRaises(ValueError):ns['sigmoid_chain'](0.5,2,depth)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
