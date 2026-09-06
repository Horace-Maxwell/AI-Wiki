from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'active-learning.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class ActiveLearningTests(unittest.TestCase):
    def setUp(self):self.ns={'__name__':'test'};exec(program(),self.ns)
    def test_all_thresholds_and_budget(self):
        fn=self.ns['identify_threshold']
        for truth in range(1,9):
            version,trace,done=fn(7,lambda x,t=truth:int(x>=t));self.assertTrue(done);self.assertEqual(version,(truth,));self.assertEqual(len(trace),3)
        self.assertEqual(fn(7,lambda x:int(x>=5))[1],[(4,0,4),(6,1,2),(5,1,1)])
        self.assertEqual(fn(7,lambda x:int(x>=5),1)[0],(5,6,7,8));self.assertFalse(fn(7,lambda x:0,0)[2])
    def test_random_expectation_and_noisy_counterexample(self):
        from itertools import permutations
        from fractions import Fraction as F
        costs=[]
        for truth in range(1,5):
            for order in permutations(range(1,4)):
                v=list(range(1,5));count=0
                for x in order:
                    if len(v)==1:break
                    v=[t for t in v if int(x>=t)==int(x>=truth)];count+=1
                costs.append(count)
        self.assertEqual(self.ns['random_query_expectation'](3),F(sum(costs),len(costs)))
        self.assertEqual(self.ns['random_query_expectation'](7),5)
        calls=[]
        def noisy(x):
            calls.append(x);return 1-int(x>=5) if len(calls)==1 else int(x>=5)
        v,_,done=self.ns['identify_threshold'](7,noisy);self.assertTrue(done);self.assertNotEqual(v,(5,))
    def test_invalid_contracts(self):
        fn=self.ns['identify_threshold']
        for n in [0,10,True]:
            with self.assertRaises(ValueError):fn(n,lambda x:0)
            with self.assertRaises(ValueError):self.ns['random_query_expectation'](n)
        for oracle,budget in [(None,None),(lambda x:True,None),(lambda x:2,None),(lambda x:0,-1),(lambda x:0,True)]:
            with self.assertRaises(ValueError):fn(3,oracle,budget)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
