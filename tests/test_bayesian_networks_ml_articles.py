from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'bayesian-networks.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class BayesianNetworkArticles(unittest.TestCase):
    def setUp(self):
        self.m={'__name__':'test'};exec(program(),self.m);F=self.m['F'];self.c={(0,0):F(1,100),(1,0):F(4,5),(0,1):F(7,10),(1,1):F(19,20)}
        self.j=self.m['collider_joint'](F(1,5),F(1,10),self.c)
    def test_literal_posteriors(self):
        F=self.m['F'];p=lambda q,e={}:self.m['probability'](self.j,q,e)
        self.assertEqual(sum(self.j.values()),1);self.assertEqual(p({'C':1}),F(1131,5000))
        self.assertEqual(p({'A':1},{'C':1}),F(815,1131))
        self.assertEqual(p({'A':1},{'C':1,'B':1}),F(19,75));self.assertEqual(p({'A':1},{'C':1,'B':0}),F(20,21))
        self.assertEqual(p({'A':1},{'A':0}),0)
    def test_independence_and_constant_table(self):
        F=self.m['F'];p=self.m['probability']
        for a,b in self.c:self.assertEqual(p(self.j,{'A':a,'B':b}),p(self.j,{'A':a})*p(self.j,{'B':b}))
        j=self.m['collider_joint'](F(1,5),F(1,10),{key:F(1,3) for key in self.c})
        for c in (0,1):self.assertEqual(p(j,{'A':1},{'C':c}),F(1,5))
    def test_contract_and_impossible_evidence(self):
        F=self.m['F'];build=self.m['collider_joint'];p=self.m['probability']
        for pa in [True,.2,-1,2]:
            with self.assertRaises(ValueError):build(pa,F(1,10),self.c)
        with self.assertRaises(ValueError):build(0,0,{(0,0):0})
        j=build(0,0,{key:0 for key in self.c})
        with self.assertRaises(ValueError):p(j,{}, {'C':1})
        for q in [{'D':0},{'A':True},{'B':2}]:
            with self.assertRaises(ValueError):p(self.j,q)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
