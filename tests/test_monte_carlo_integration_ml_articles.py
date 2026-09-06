from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'monte-carlo-integration.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class MonteCarloArticles(unittest.TestCase):
    def setUp(self):self.m={'__name__':'test'};exec(program(),self.m)
    def test_literal_mean_and_standard_error(self):
        import math
        mean,se,interval=self.m['summarize']([0,0.5,1])
        self.assertEqual(mean,0.5);self.assertAlmostEqual(se,math.sqrt(1/12))
        self.assertAlmostEqual(interval[1]-mean,1.96*se)
        self.assertEqual(self.m['summarize']([0.25,0.25]),(0.25,0,(0.25,0.25)))
    def test_actual_generator_reproduction_and_state_isolation(self):
        import random
        before=random.getstate();a=self.m['estimate'](1000,2026);b=self.m['estimate'](1000,2026)
        self.assertEqual(a,b);self.assertEqual(random.getstate(),before)
        self.assertTrue(0<=a[0]<=1);self.assertGreater(a[1],0)
    def test_contract(self):
        for n,seed in [(1,0),(True,0),(100001,0),(10,-1),(10,True)]:
            with self.assertRaises(ValueError):self.m['estimate'](n,seed)
        for values in [[],[1],[True,0],[0,float('nan')],[-1,0]]:
            with self.assertRaises(ValueError):self.m['summarize'](values)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
