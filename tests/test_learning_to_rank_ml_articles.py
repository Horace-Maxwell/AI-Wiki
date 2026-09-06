from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'learning-to-rank.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class RankingTests(unittest.TestCase):
    def setUp(self):self.ns={'__name__':'test'};exec(program(),self.ns);self.q=[[(0,2),(1,1),(2,0)]]
    def test_gradient_and_training(self):
        from math import log
        fn=self.ns['pairwise_objective'];loss,g=fn(self.q,0)
        self.assertAlmostEqual(loss,log(2));self.assertAlmostEqual(g,2/3)
        h=1e-5;analytic=fn(self.q,.4)[1];numeric=(fn(self.q,.4+h)[0]-fn(self.q,.4-h)[0])/(2*h)
        self.assertAlmostEqual(analytic,numeric,places=9)
        w,history=self.ns['fit_ranker'](self.q+[[(1,1),(3,0)]])
        self.assertLess(w,0);self.assertLess(history[-1],history[0]);self.assertTrue(all(b<=a+1e-12 for a,b in zip(history,history[1:])))
    def test_offsets_metrics_and_extreme_margin(self):
        from math import isfinite,log2
        fn=self.ns['pairwise_objective'];a=fn(self.q,.7);b=fn([[(x+5,r) for x,r in self.q[0]]],.7)
        for x,y in zip(a,b):self.assertAlmostEqual(x,y)
        metric=self.ns['ndcg'];expected=(1/log2(3)+1.5)/(3+1/log2(3))
        self.assertAlmostEqual(metric([0,1,2],[2,1,0],3),expected)
        self.assertEqual(metric([0,-1,-2],[2,1,0],3),1);self.assertIsNone(metric([1,2],[0,0],2))
        self.assertEqual(metric([10,9,8],[2,1,0],3),1)
        self.assertTrue(all(isfinite(v) for v in fn([[(-10,1),(10,0)]],1000)))
    def test_invalid_contracts(self):
        fn=self.ns['pairwise_objective']
        for q in [[],[[(0,1)]],[[(0,1),(1,1)]],[[(float('nan'),1),(1,0)]],[[(0,True),(1,0)]]]:
            with self.assertRaises(ValueError):fn(q,0)
        with self.assertRaises(ValueError):self.ns['fit_ranker'](self.q,rate=0)
        for scores,grades,k in [([1],[0],0),([1],[True],1),([float('inf')],[1],1),([1,2],[1],1)]:
            with self.assertRaises(ValueError):self.ns['ndcg'](scores,grades,k)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
