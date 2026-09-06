from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'maximum-entropy.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class MaximumEntropyArticles(unittest.TestCase):
    def setUp(self):self.m={'__name__':'test'};exec(program(),self.m)
    def test_known_optimum(self):
        F=self.m['F'];p,lam=self.m['maxent_three'](F(10,7))
        for got,want in zip(p,[1/7,2/7,4/7]):self.assertAlmostEqual(got,want,places=12)
        self.assertAlmostEqual(lam,self.m['log'](2),places=12)
        self.assertAlmostEqual(self.m['entropy'](p),self.m['log'](7)-10/7*self.m['log'](2),places=12)
    def test_feasible_line_and_boundary_means(self):
        F=self.m['F'];q=[F(1,7),F(2,7),F(4,7)];H=self.m['entropy'];log=self.m['log']
        for j in range(21):
            t=F(3,7)+F(j,70);p=[t-F(3,7),F(10,7)-2*t,t]
            self.assertEqual(sum(p),1);self.assertEqual(p[1]+2*p[2],F(10,7))
            kl=sum(float(x)*log(float(x/y)) for x,y in zip(p,q) if x)
            self.assertGreaterEqual(kl,-1e-14);self.assertAlmostEqual(H(q)-H(p),kl,places=12)
        for mu in [0,F(1,1024),F(1,2),1,F(3,2),F(2047,1024),2]:
            p,_=self.m['maxent_three'](mu);self.assertAlmostEqual(sum(p),1,places=12);self.assertAlmostEqual(p[1]+2*p[2],float(mu),places=12)
    def test_contract(self):
        for mu in [True,.5,-1,3,self.m['F'](1,100000)]:
            with self.assertRaises(ValueError):self.m['maxent_three'](mu)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
