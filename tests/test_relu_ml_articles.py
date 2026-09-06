from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'relu.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class RectifierTests(unittest.TestCase):
    def ns(self):
        ns={'__name__':'test'};exec(program(),ns);return ns
    def test_paths(self):
        ns=self.ns();F=ns['F'];o=ns['objective'];fit=ns['fit_bias']
        self.assertEqual(fit(0),[F(-1)]*21)
        path=fit(F(1,4));self.assertEqual(path[1],F(-11,16));self.assertEqual(path[-1],1)
        losses=[o(b,F(1,4))[1] for b in path]
        self.assertTrue(all(a>=b for a,b in zip(losses,losses[1:])))
    def test_gradients_and_slope_update(self):
        ns=self.ns();F=ns['F'];o=ns['objective'];eps=F(1,100000)
        self.assertEqual(o(-1,F(1,4)),(F(-1,4),F(25,32),F(-5,16),F(5,4)))
        self.assertEqual(o(-1,F(-1,16))[:2],(F(1,16),F(225,512)))
        for b in (F(-2),F(2)):
            a=F(1,4);out=o(b,a)
            self.assertEqual((o(b+eps,a)[1]-o(b-eps,a)[1])/(2*eps),out[2])
            self.assertEqual((o(b,a+eps)[1]-o(b,a-eps)[1])/(2*eps),out[3])
    def test_corner_and_contract(self):
        ns=self.ns();F=ns['F'];o=ns['objective']
        self.assertEqual(o(0,F(1,4))[2],F(-1,4))
        for a in [float('nan'),True,1001]:
            with self.assertRaises(ValueError):o(0,a)
        for n in [-1,21,True]:
            with self.assertRaises(ValueError):ns['fit_bias'](0,n)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
