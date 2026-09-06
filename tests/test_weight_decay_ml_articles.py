from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'weight-decay.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class DecayTests(unittest.TestCase):
    def ns(self):
        n={'__name__':'test'};exec(program(),n);return n
    def test_literal_preconditioner_counterexample(self):
        n=self.ns();f=n['step'];F=n['F'];a=((2,-1),(0,0),F(1,10),F(1,5),(1,4))
        self.assertEqual(f(*a,'coupled'),(F(49,25),F(-23,25)))
        self.assertEqual(f(*a,'decoupled'),(F(49,25),F(-49,50)))
    def test_sgd_identity_and_schedule(self):
        n=self.ns();f=n['step'];F=n['F']
        for eta in (F(0),F(1,10),F(1)):
            for g in ((0,0),(3,-2)):
                args=((2,-1),g,eta,F(1,5),(1,1))
                self.assertEqual(f(*args,'coupled'),f(*args,'decoupled'))
        t=(F(1),);product=F(1)
        for eta in (F(1,10),F(1,4),F(0),F(1,2)):
            t=f(t,(0,),eta,F(1,5),(3,),'decoupled');product*=1-eta/5
        self.assertEqual(t,(product,))
        self.assertEqual(f((2,),(3,),F(1,10),0,(4,),'coupled'),f((2,),(3,),F(1,10),0,(4,),'decoupled'))
    def test_contract(self):
        n=self.ns();f=n['step'];F=n['F'];t=[2,-1]
        f(t,(0,0),0,0,(1,1),'decoupled');self.assertEqual(t,[2,-1])
        for args in [((1,),(0,0),0,0,(1,),'coupled'),((1,),(0,),0,0,(0,),'coupled'),((float('nan'),),(0,),0,0,(1,),'coupled'),((1,),(0,),F(-1,2),0,(1,),'coupled'),((1,),(0,),0,0,(1,),'other')]:
            with self.assertRaises(ValueError):f(*args)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
