from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'initialization.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class InitializationTests(unittest.TestCase):
    def ns(self):
        ns={'__name__':'test'};exec(program(),ns);return ns
    def test_zero_and_symmetry(self):
        ns=self.ns();f=ns['loss_gradient'];train=ns['train']
        self.assertEqual(f([0]*7),(0.5,[0]*7));self.assertEqual(train([0]*7)[-1][0],[0]*7)
        for p,_ in train([0.2,0.2,0,0,0.1,0.1,0]):
            self.assertEqual(p[0],p[1]);self.assertEqual(p[2],p[3]);self.assertEqual(p[4],p[5])
        g=f([0.2,0.2,0,0,0.1,0.3,0])[1];self.assertNotEqual(g[0],g[1])
    def test_derivatives_and_progress(self):
        ns=self.ns();f=ns['loss_gradient'];p=[0.3,-0.2,0.1,-0.1,0.4,-0.3,0.2];eps=1e-5;g=f(p)[1]
        for j in range(7):
            plus=p.copy();minus=p.copy();plus[j]+=eps;minus[j]-=eps
            self.assertAlmostEqual((f(plus)[0]-f(minus)[0])/(2*eps),g[j],places=8)
        path=ns['train']([-0.5,0.5,0,0,-0.5,0.5,0]);self.assertLess(path[-1][1],path[0][1])
    def test_contract(self):
        ns=self.ns()
        for p in [[],[0]*6,[float('nan')]+[0]*6,[101]+[0]*6]:
            with self.assertRaises(ValueError):ns['loss_gradient'](p)
        for steps in (-1,41,True):
            with self.assertRaises(ValueError):ns['train']([0]*7,steps)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
