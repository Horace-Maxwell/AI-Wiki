from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'parameter-sharing.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class SharingTests(unittest.TestCase):
    def ns(self):
        n={'__name__':'test'};exec(program(),n);return n
    def test_literal_update(self):
        n=self.ns();F=n['F'];w,g,r=n['tied_step'](2,F(1,20));self.assertEqual((r['du'],r['dv'],g,w),(6,6,12,F(7,5)))
        self.assertEqual(n['chain_loss'](w,w)['loss'],F(288,625));self.assertEqual(n['chain_loss'](F(17,10),F(17,10))['loss'],F(35721,20000))
    def test_tied_derivative_and_constraint(self):
        n=self.ns();F=n['F'];f=n['chain_loss'];e=F(1,100000)
        for w in (F(-2),F(0),F(1,2),F(2)):
            exact=2*w*(w*w-1);self.assertEqual(f(w,w)['du']+f(w,w)['dv'],exact)
            approx=(f(w+e,w+e)['loss']-f(w-e,w-e)['loss'])/(2*e)
            self.assertLess(abs(float(approx-exact)),1e-8)
        for w in (-2,-1,0,1,2):self.assertEqual(n['conflict_loss'](w,w),w*w+1)
        self.assertEqual(n['conflict_loss'](1,-1),0)
    def test_contract(self):
        n=self.ns();self.assertEqual(n['tied_step'](2,0)[0],2)
        for args in [(2,-1),(2,2),(float('nan'),0),(True,0)]:
            with self.assertRaises(ValueError):n['tied_step'](*args)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
