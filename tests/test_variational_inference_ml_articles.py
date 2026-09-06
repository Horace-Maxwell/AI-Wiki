from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'variational-inference.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class VariationalTests(unittest.TestCase):
    def setUp(self):self.ns={'__name__':'test'};exec(program(),self.ns)
    def test_analytic_dependent_posterior(self):
        from math import log
        r=self.ns['mean_field']([[2,1],[1,2]])
        self.assertTrue(r['converged'])
        for mean in r['means']:self.assertAlmostEqual(mean,.5,places=11)
        self.assertAlmostEqual(r['exact_covariance'],1/12)
        self.assertAlmostEqual(r['kl'],.5*log(9/8),places=12)
        self.assertAlmostEqual(r['elbo'],log(6)-.5*log(9/8),places=12)
        self.assertTrue(all(b>=a-1e-12 for a,b in zip(r['history'],r['history'][1:])))
    def test_factorization_scaling_and_budget(self):
        from math import log
        fn=self.ns['mean_field'];a=fn([[1,2],[3,6]]);b=fn([[10,20],[30,60]])
        self.assertAlmostEqual(a['means'][0],.75);self.assertAlmostEqual(a['means'][1],2/3)
        self.assertAlmostEqual(a['kl'],0,places=12)
        self.assertAlmostEqual(b['elbo']-a['elbo'],log(10),places=12)
        self.assertFalse(fn([[2,1],[1,2]],max_steps=1)['converged'])
        for start in [(.01,.99),(.99,.01),(.5,.5)]:
            for mean in fn([[2,1],[1,2]],start=start)['means']:self.assertAlmostEqual(mean,.5,places=10)
    def test_invalid_contracts(self):
        fn=self.ns['mean_field']
        for table in [[[1]],[[0,1],[1,2]],[[True,1],[1,2]],[[float('nan'),1],[1,2]]]:
            with self.assertRaises(ValueError):fn(table)
        for kwargs in [dict(start=[0,.5]),dict(start=[.5]),dict(tol=0),dict(tol=float('inf')),dict(max_steps=True),dict(max_steps=1001)]:
            with self.assertRaises(ValueError):fn([[2,1],[1,2]],**kwargs)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
