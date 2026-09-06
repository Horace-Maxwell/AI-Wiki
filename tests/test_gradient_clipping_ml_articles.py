from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'gradient-clipping.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class ClippingTests(unittest.TestCase):
    def ns(self):
        ns={'__name__':'test'};exec(program(),ns);return ns
    def test_geometry(self):
        ns=self.ns();f=ns['clip_gradient'];g=[3,4];out=f(g,2)
        self.assertAlmostEqual(out[0],1.2);self.assertAlmostEqual(out[1],1.6);self.assertEqual(g,[3,4])
        self.assertAlmostEqual(ns['hypot'](*out),2);self.assertAlmostEqual(out[0]/out[1],3/4)
        self.assertEqual(f(g,5),[3,4]);self.assertEqual(f(g,0),[0,0]);self.assertEqual(f([0,0],2),[0,0])
        self.assertEqual(f(g,2,'value'),[2,2])
    def test_extremes_and_order(self):
        ns=self.ns();f=ns['clip_gradient']
        for tau in (1.0,1e-300):
            out=f([1e308]*64,tau)
            self.assertTrue(all(v>0 for v in out));self.assertAlmostEqual(ns['hypot'](*out)/tau,1,places=12)
        self.assertEqual(sum(f([v],1)[0] for v in (-1,3))/2,0)
        self.assertEqual(f([1],1),[1])
    def test_contract(self):
        f=self.ns()['clip_gradient']
        for g,t in [([],1),([float('nan')],1),([float('inf')],1),([1],-1),([1],float('nan')),([True],1),([10**400],1)]:
            with self.assertRaises(ValueError):f(g,t)
        with self.assertRaises(ValueError):f([1],1,'unknown')

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
