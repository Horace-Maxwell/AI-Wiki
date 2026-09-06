from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'residual-connections.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class ResidualTests(unittest.TestCase):
    def ns(self):
        n={'__name__':'test'};exec(program(),n);return n
    def test_exact_fit(self):
        n=self.ns();F=n['F'];trace=n['fit']()
        for t,a,b,loss in trace:
            self.assertEqual(a,F(1,4)*(1-F(1,2)**t));self.assertEqual(b,1);self.assertEqual(loss,F(17,64)*F(1,4)**t)
        self.assertEqual(trace[-1][1],F(31,128));self.assertEqual(trace[-1][3],F(17,65536))
        self.assertEqual(trace,n['fit'](b0=1,learn_skip=True));self.assertGreater(n['fit'](b0=0,learn_skip=True)[-1][3],trace[-1][3])
    def test_gradients(self):
        n=self.ns();F=n['F'];f=n['loss_grad'];e=F(1,1000)
        for a,b in [(F(0),F(0)),(F(1,5),F(3,2)),(F(1,4),F(1))]:
            l,ga,gb=f(a,b);self.assertEqual((f(a+e,b)[0]-f(a-e,b)[0])/(2*e),ga);self.assertEqual((f(a,b+e)[0]-f(a,b-e)[0])/(2*e),gb)
    def test_merge_and_contract(self):
        n=self.ns();F=n['F'];f=n['merge'];self.assertEqual(f((2,-1),(0,0)),(2,-1))
        self.assertEqual(f((2,-1),(F(1,2),1,F(-1,2)),((1,0),(0,1),(1,1))),(F(5,2),0,F(1,2)))
        for args in [((1,),(0,0)),((1,),(0,),((1,2),)),((float('nan'),),(0,))]:
            with self.assertRaises(ValueError):f(*args)
        with self.assertRaises(ValueError):n['fit'](-1)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
