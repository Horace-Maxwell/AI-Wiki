from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'exploding-gradients.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class ExplodingTests(unittest.TestCase):
    def ns(self):
        ns={'__name__':'test'};exec(program(),ns);return ns
    def test_recurrent_derivative_and_steps(self):
        ns=self.ns();F=ns['F'];f=ns['recurrent_objective']
        for w in (F(-3,2),F(0),F(1),F(3,2)):
            for t in (1,2,8):
                h,l,g=f(w,t);self.assertEqual(h,w**t);self.assertEqual(l,w**(2*t)/2);self.assertEqual(g,t*w**(2*t-1))
        w=F(3,2);_,loss,g=f(w,8)
        self.assertGreater(f(w-g/100,8)[1],loss);self.assertLess(f(w-F(1,100),8)[1],loss)
        eps=F(1,1000000);estimate=(f(w+eps,4)[1]-f(w-eps,4)[1])/(2*eps)
        self.assertLess(abs(float(estimate-f(w,4)[2])),1e-8)
    def test_transient_power_formula(self):
        ns=self.ns();F=ns['F'];f=ns['transient_gradient'];r=F(1,2)
        self.assertEqual(f(0),(1,0))
        for t in (1,2,8,32):self.assertEqual(f(t),(r**t,t*16*r**(t-1)))
        self.assertEqual(f(1)[1],16);self.assertEqual(f(32)[1],F(1,4194304))
    def test_contract(self):
        ns=self.ns()
        for w,t in [(65,1),(0,0),(0,33),(0,True),(0.5,2)]:
            with self.assertRaises(ValueError):ns['recurrent_objective'](w,t)
        with self.assertRaises(ValueError):ns['transient_gradient'](-1)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
