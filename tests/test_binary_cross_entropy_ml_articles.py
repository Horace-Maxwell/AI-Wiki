from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'binary-cross-entropy.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class BCETests(unittest.TestCase):
    def ns(self):
        ns={'__name__':'test'};exec(program(),ns);return ns
    def test_optimum_and_reductions(self):
        ns=self.ns();f=ns['binary_objective'];fit=ns['fit_constant'];y=[1,0,0,0]
        self.assertAlmostEqual(fit(y),-ns['log'](3));self.assertEqual(fit(y,3),0)
        mean,g=f([0]*4,y,3);total,_=f([0]*4,y,3,'sum')
        self.assertEqual(g,[-0.375,0.125,0.125,0.125]);self.assertEqual(sum(g),0)
        self.assertAlmostEqual(mean,1.5*ns['log'](2));self.assertAlmostEqual(total,4*mean)
        self.assertAlmostEqual(f([0]*8,y*2,3)[0],mean)
        for c in (1,3):
            z=fit(y,c);best=f([z]*4,y,c)[0]
            self.assertLess(best,f([z-0.1]*4,y,c)[0]);self.assertLess(best,f([z+0.1]*4,y,c)[0])
    def test_soft_gradient_and_extremes(self):
        ns=self.ns();f=ns['binary_objective'];z=[-2,0,3];y=[0.2,0.7,1];eps=1e-5
        for reduction in ('mean','sum'):
            _,g=f(z,y,3,reduction)
            for i in range(3):
                plus=z.copy();minus=z.copy();plus[i]+=eps;minus[i]-=eps
                self.assertAlmostEqual((f(plus,y,3,reduction)[0]-f(minus,y,3,reduction)[0])/(2*eps),g[i],places=8)
        self.assertEqual(f([-1000],[1],3),(3000.0,[-3.0]))
        self.assertEqual(f([1000],[0]),(1000.0,[1.0]))
    def test_invalid_and_absent_class(self):
        ns=self.ns();f=ns['binary_objective']
        for args in [([],[]),([0],[0,1]),([float('nan')],[1]),([0],[2]),([0],[1],0),([0],[True])]:
            with self.assertRaises(ValueError):f(*args)
        for labels in ([0,0],[1,1],[0.5,1]):
            with self.assertRaises(ValueError):ns['fit_constant'](labels)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
