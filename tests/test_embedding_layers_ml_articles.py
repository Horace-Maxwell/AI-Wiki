from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'embedding-layers.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class EmbeddingTests(unittest.TestCase):
    def ns(self):
        n={'__name__':'test'};exec(program(),n);return n
    def data(self):return [(0,0),(1,-1),(2,1),(-1,2)],[1,2,1,0],[(0,0),(1,1),(2,0),(9,9)]
    def test_literal_rows(self):
        n=self.ns();F=n['F'];e,ids,y=self.data();updated,loss,g=n['train_step'](e,ids,y,F(1,2),0)
        self.assertEqual(loss,F(5,6));self.assertEqual(g,[[0,0],[0,F(-2,3)],[F(1,3),0],[0,0]])
        self.assertEqual(updated,[(0,0),(1,F(-2,3)),(F(11,6),1),(-1,2)]);self.assertEqual(n['loss_gradient'](updated,ids,y,0)[1],F(43,72))
        self.assertEqual(e,self.data()[0])
    def test_lookup_and_gradient(self):
        n=self.ns();F=n['F'];f=n['loss_gradient'];e,ids,y=self.data();out,loss,g=f(e,ids,y,0);eps=F(1,1000)
        for t,index in enumerate(ids):
            onehot=[int(v==index) for v in range(len(e))]
            self.assertEqual(out[t],tuple(sum(onehot[v]*e[v][j] for v in range(len(e))) for j in range(2)))
        for v in range(4):
            for j in range(2):
                a=[list(row) for row in e];b=[list(row) for row in e];a[v][j]+=eps;b[v][j]-=eps
                self.assertEqual((f(a,ids,y,0)[1]-f(b,ids,y,0)[1])/(2*eps),g[v][j])
    def test_contract(self):
        n=self.ns();f=n['loss_gradient']
        for args in [([(0,0)],[0],[(1,1)],0),([(0,0)],[-1],[(1,1)]),([(0,0)],[1],[(1,1)]),([(0,0)],[True],[(1,1)]),([(0,0)],[0],[(1,)])]:
            with self.assertRaises(ValueError):f(*args)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
