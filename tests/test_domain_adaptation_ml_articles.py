from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'domain-adaptation.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class DomainAdaptationTests(unittest.TestCase):
    def setUp(self):
        self.ns={'__name__':'test'};exec(program(),self.ns)
        from fractions import Fraction as F
        self.F=F;self.ps=[F(9,10),F(1,10)];self.pt=self.ps[::-1];self.eta=[F(1,10),F(9,10)];self.h=[[0,0],[1,1],[0,1]]
    def test_population_identity_and_fitting(self):
        F=self.F;weights,rows=self.ns['audit'](self.ps,self.pt,self.eta,self.h)
        self.assertEqual(weights,[F(1,9),9]);self.assertEqual(rows,[(F(9,50),F(41,50),F(41,50)),(F(41,50),F(9,50),F(9,50)),(F(1,10),F(1,10),F(1,10))])
        fitted=self.ns['fit_constant']([[81,9],[1,9]],self.pt);self.assertEqual(fitted[:2],(0,1));self.assertEqual(fitted[2:],(self.ps,self.eta,weights))
    def test_unidentifiable_conditional_shift_and_equal_domains(self):
        F=self.F;fn=self.ns['audit'];_,a=fn(self.ps,self.pt,self.eta,self.h);_,b=fn(self.ps,self.pt,self.eta,self.h,[1-v for v in self.eta])
        self.assertEqual([r[:2] for r in a],[r[:2] for r in b]);self.assertEqual([r[2] for r in b],[F(9,50),F(41,50),F(9,10)])
        weights,rows=fn(self.ps,self.ps,self.eta,self.h);self.assertEqual(weights,[1,1]);self.assertTrue(all(s==w==t for s,w,t in rows))
        self.assertEqual(self.ns['fit_constant']([[1,1]],[1])[:2],(0,0))
    def test_invalid_contracts(self):
        fn=self.ns['audit']
        for ps,pt,eta,h in [([0,1],self.pt,self.eta,self.h),(self.ps,[1,1],self.eta,self.h),(self.ps,self.pt,[2,0],self.h),(self.ps,self.pt,self.eta,[[True,0]]),(self.ps,self.pt,self.eta,[])]:
            with self.assertRaises(ValueError):fn(ps,pt,eta,h)
        for counts in [[],[[0,0]],[[1]],[[True,1]],[[1,-1]]]:
            with self.assertRaises(ValueError):self.ns['fit_constant'](counts,[1])

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
