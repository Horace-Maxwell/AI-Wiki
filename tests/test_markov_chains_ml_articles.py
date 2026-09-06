from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'markov-chains.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class MarkovChainArticles(unittest.TestCase):
    def setUp(self):self.m={'__name__':'test'};exec(program(),self.m);F=self.m['F'];self.p=[[F(4,5),F(1,5)],[F(3,10),F(7,10)]]
    def test_closed_form_and_stationarity(self):
        F=self.m['F'];step=self.m['propagate'];pi=[F(3,5),F(2,5)]
        self.assertEqual(step(self.p,pi,1),pi)
        for t in [0,1,2,4,8,50]:self.assertEqual(step(self.p,[1,0],t)[0],F(3,5)+F(2,5)*F(1,2)**t)
        self.assertEqual(step(self.p,[1,0],2),[F(7,10),F(3,10)])
        self.assertEqual(step(self.p,step(self.p,[1,0],7),3),step(self.p,[1,0],10))
    def test_periodicity_reducibility_and_nonreversibility(self):
        F=self.m['F'];step=self.m['propagate'];flip=[[0,1],[1,0]]
        self.assertEqual([step(flip,[1,0],t)[0] for t in range(6)],[1,0,1,0,1,0])
        self.assertEqual(step(flip,[F(1,2)]*2,17),[F(1,2)]*2)
        initial=[F(1,4),F(3,4)];self.assertEqual(step([[1,0],[0,1]],initial,1000),initial)
        cycle=[[0,1,0],[0,0,1],[1,0,0]];pi=[F(1,3)]*3
        self.assertEqual(step(cycle,pi,1),pi);self.assertNotEqual(pi[0]*cycle[0][1],pi[1]*cycle[1][0])
    def test_contract(self):
        step=self.m['propagate']
        for p,mu,t in [([],[],0),([[1]],[1],True),([[1]],[1],1001),([[1]],[1],-1),([[True]],[1],0),([[1.0]],[1],0),([[0]],[1],0),([[1,0]],[1],0),([[1]],[0],0)]:
            with self.assertRaises(ValueError):step(p,mu,t)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
