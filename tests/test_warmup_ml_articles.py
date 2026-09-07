from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'warmup.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class WarmupChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)

    def test_endpoint_and_sum_conventions(self):
        from fractions import Fraction as F
        r=self.ns['warm_rate'];self.assertEqual([r(t) for t in range(5)],[F(1,10),F(1,5),F(3,10),F(2,5),F(2,5)])
        self.assertEqual(r(0,mode='zero-start'),0);self.assertEqual(r(4,mode='zero-start'),F(2,5));self.assertEqual(sum(r(t) for t in range(4)),1)
        self.assertEqual(r(0,length=0),F(2,5));self.assertEqual(r(0,length=1),F(2,5))
    def test_literal_stability_counterexample(self):
        from fractions import Fraction as F
        fit=self.ns['fit'];a=fit();b=fit(F(3,5));self.assertEqual(a[3][1],F(9,625));self.assertEqual(b[3][1],F(-56,625))
        self.assertEqual(b[11][1],b[3][1]*F(-7,5)**8);self.assertGreater(abs(b[-1][1]),abs(b[3][1]));self.assertLess(abs(a[-1][1]),abs(a[3][1]))
    def test_full_product_and_input_contract(self):
        from fractions import Fraction as F
        from math import prod
        for mode in ('linear','constant','zero-start','none'):
            rows=self.ns['fit'](mode=mode);self.assertEqual(rows[-1][1],prod(1-4*r[0] for r in rows));self.assertEqual(rows[-1][2],2*rows[-1][1]**2)
        for t in (-1,True,1.5):
            with self.assertRaises(ValueError):self.ns['warm_rate'](t)
        with self.assertRaises(ValueError):self.ns['warm_rate'](0,length=-1)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
