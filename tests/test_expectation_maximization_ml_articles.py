from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'expectation-maximization.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class EMArticles(unittest.TestCase):
    def setUp(self):self.m={'__name__':'test'};exec(program(),self.m);self.data=[0,0,1,1,2,2,2]
    def test_known_step_optimum_and_monotonicity(self):
        run=self.m['em_mixture_weight'];h=run(self.data)
        self.assertAlmostEqual(h[1][0],39/70,places=13);self.assertAlmostEqual(h[-1][0],5/8,places=10)
        self.assertTrue(all(b[1]>=a[1]-1e-12 for a,b in zip(h,h[1:])))
        for start in [.1,.9]:self.assertAlmostEqual(run(self.data,start,200)[-1][0],5/8,places=10)
    def test_bound_tangency_and_kl_gap(self):
        log=self.m['log'];low=self.m['LOW'];high=self.m['HIGH'];q=[high[k]/(low[k]+high[k]) for k in self.data]
        for pi in [.5,.8]:
            ll=bound=kl=0.0
            for k,r in zip(self.data,q):
                evidence=(1-pi)*low[k]+pi*high[k];posterior=pi*high[k]/evidence
                ll+=log(evidence);bound+=r*log(pi*high[k]/r)+(1-r)*log((1-pi)*low[k]/(1-r))
                kl+=r*log(r/posterior)+(1-r)*log((1-r)/(1-posterior))
            self.assertAlmostEqual(ll-bound,kl,places=12);self.assertGreaterEqual(kl,-1e-12)
            if pi==.5:self.assertAlmostEqual(ll,bound,places=12)
    def test_contract(self):
        run=self.m['em_mixture_weight']
        for data in [[],[True],[.5],[-1],[3],[0]*10001]:
            with self.assertRaises(ValueError):run(data)
        for initial in [True,0,1,float('nan'),float('inf')]:
            with self.assertRaises(ValueError):run(self.data,initial)
        for steps in [True,-1,201]:
            with self.assertRaises(ValueError):run(self.data,steps=steps)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
