from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'survival-analysis.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class SurvivalTests(unittest.TestCase):
    def setUp(self):
        self.ns={'__name__':'test'};exec(program(),self.ns)
        from fractions import Fraction
        self.F=Fraction
    def test_hand_computed_risk_sets(self):
        F=self.F;rows,median=self.ns['kaplan_meier']([2,2,3,4,4,5],[1,0,1,1,0,0])
        self.assertEqual(rows,[(2,6,1,1,F(5,6)),(3,4,1,0,F(5,8)),(4,3,1,1,F(5,12)),(5,1,0,1,F(5,12))])
        self.assertEqual(median,4);self.assertEqual(self.ns['restricted_mean']([2,2,3,4,4,5],[1,0,1,1,0,0],5),F(31,8))
    def test_uncensored_censored_and_permutation(self):
        F=self.F;fn=self.ns['kaplan_meier'];rows,median=fn([1,1,2],[1,1,1])
        self.assertEqual([r[-1] for r in rows],[F(1,3),0]);self.assertEqual(median,1)
        self.assertEqual(fn([2,1,1],[1,1,1]),(rows,median))
        rows,median=fn([1,3],[0,0]);self.assertIsNone(median);self.assertEqual([r[-1] for r in rows],[1,1])
        self.assertEqual(self.ns['restricted_mean']([1,3],[0,0],F(5,2)),F(5,2))
        self.assertEqual(self.ns['restricted_mean']([0],[1],0),0)
    def test_invalid_contracts(self):
        fn=self.ns['kaplan_meier']
        for times,events in [([],[]),([1],[1,0]),([-1],[1]),([1],[True]),([.5],[1]),([1]*65,[0]*65)]:
            with self.assertRaises(ValueError):fn(times,events)
        for tau in [-1,4,True]:
            with self.assertRaises(ValueError):self.ns['restricted_mean']([1,3],[1,0],tau)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
