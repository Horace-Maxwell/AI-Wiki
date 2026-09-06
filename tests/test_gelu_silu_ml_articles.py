from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'gelu-silu.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class SmoothGateTests(unittest.TestCase):
    def ns(self):
        ns={'__name__':'test'};exec(program(),ns);return ns
    def test_values_and_derivatives(self):
        f=self.ns()['smooth_unit'];eps=1e-5
        for kind in ('gelu','silu','gelu_tanh'):
            self.assertEqual(f(0,kind),(0,0.5))
            for x in (-3,-1,-0.2,0.5,2):
                self.assertAlmostEqual((f(x+eps,kind)[0]-f(x-eps,kind)[0])/(2*eps),f(x,kind)[1],places=8)
        self.assertAlmostEqual(f(1,'gelu')[0],0.8413447460685429,places=14)
        self.assertAlmostEqual(f(1,'silu')[0],0.7310585786300049,places=14)
    def test_roots_and_gate_moments(self):
        ns=self.ns();f=ns['smooth_unit']
        for kind,expected in [('gelu',-0.7517915247),('silu',-1.2784645428)]:
            x,value=ns['stationary'](kind);self.assertAlmostEqual(x,expected,places=8)
            self.assertLess(abs(f(x,kind)[1]),1e-14)
            self.assertLess(value,f(x-0.01,kind)[0]);self.assertLess(value,f(x+0.01,kind)[0])
        p=ns['erfc'](1/ns['sqrt'](2))/2
        outcomes=[(-1,p),(0,1-p)];mean=sum(x*w for x,w in outcomes)
        variance=sum(w*(x-mean)**2 for x,w in outcomes)
        self.assertAlmostEqual(variance,p*(1-p),places=15);self.assertGreater(p,mean*mean)
    def test_approximation_and_contract(self):
        f=self.ns()['smooth_unit']
        errors=[abs(f(i/100,'gelu')[0]-f(i/100,'gelu_tanh')[0]) for i in range(-500,501)]
        self.assertGreater(max(errors),0.0004);self.assertLess(max(errors),0.0005)
        for x,kind in [(float('nan'),'gelu'),(101,'gelu'),(0,'unknown'),(True,'silu')]:
            with self.assertRaises(ValueError):f(x,kind)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
