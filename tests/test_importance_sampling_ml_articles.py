from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'importance-sampling.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class ImportanceTests(unittest.TestCase):
    def setUp(self):
        self.ns={'__name__':'test'};exec(program(),self.ns)
        from fractions import Fraction
        self.F=Fraction;self.p=[Fraction(1,4),Fraction(3,4)];self.q=[Fraction(1,2)]*2
    def test_exact_sampling_moments(self):
        F=self.F;mu,rows,m=self.ns['sampling_distribution'](self.p,self.q,[0,1])
        self.assertEqual(mu,F(3,4));self.assertEqual([r[2] for r in rows],[0,F(3,4),F(3,4),F(3,2)])
        self.assertEqual(m['ordinary'],(F(3,4),0,F(9,32),F(9,32)))
        self.assertEqual(m['normalized'],(F(5,8),F(-1,8),F(9,64),F(5,32)))
    def test_proposal_and_function_boundaries(self):
        F=self.F;fn=self.ns['sampling_distribution']
        _,rows,m=fn(self.p,self.p,[0,1]);self.assertEqual(m['ordinary'],m['normalized'])
        _,_,m=fn(self.p,self.q,[7,7]);self.assertEqual(m['normalized'],(7,0,0,0))
        bad=[F(99,100),F(1,100)];self.assertEqual(fn(self.p,bad,[0,1])[2]['ordinary'][2],F(891,32))
        self.assertEqual(self.ns['path_estimates'](self.p,bad,[0,1],[0,0])[1:],(0,2))
    def test_invalid_contracts(self):
        fn=self.ns['sampling_distribution'];F=self.F
        for p,q,h,n in [([0,1],self.q,[0,1],2),(self.p,[1,0],[0,1],2),(self.p,self.q,[0],2),(self.p,self.q,[False,1],2),(self.p,self.q,[0,1],True),([F(1,6)]*6,[F(1,6)]*6,[0]*6,6)]:
            with self.assertRaises(ValueError):fn(p,q,h,n)
        with self.assertRaises(ValueError):self.ns['path_estimates'](self.p,self.q,[0,1],[2])

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
