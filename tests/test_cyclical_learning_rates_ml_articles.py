from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'cyclical-learning-rates.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class CyclicChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)

    def test_phase_lengths_and_peaks(self):
        from fractions import Fraction as F
        r=self.ns['rate_at'];self.assertEqual([r(t) for t in range(6)],[F(1,10),F(9,20),F(4,5),F(17,30),F(1,3),F(1,10)])
        self.assertEqual([r(t,mode='triangular2') for t in (2,7,12)],[F(4,5),F(9,20),F(11,40)])
        for t in range(20):self.assertEqual(r(t+5),r(t));self.assertGreaterEqual(r(t,mode='triangular2'),F(1,10))
    def test_cycle_product_and_transient_growth(self):
        from fractions import Fraction as F
        from math import prod
        train=self.ns['train'];rows=train();self.assertEqual(rows[4][1],F(836,1875));self.assertEqual(rows[9][1],F(836,1875)**2)
        self.assertGreater(max(r[2] for r in rows[:5]),2);self.assertLess(rows[4][2],2)
        rows=train(mode='triangular2');self.assertEqual(rows[-1][1],prod(1-4*r[0] for r in rows));self.assertNotEqual(rows[9][1],F(836,1875)**2)
    def test_resume_stationary_case_and_contract(self):
        train=self.ns['train'];full=train();a=train(steps=5);b=train(steps=5,theta=a[-1][1],start=5);self.assertEqual(b,full[5:]);self.assertTrue(all(r[1]==0 for r in train(theta=0)))
        for t in (-1,True,1.5):
            with self.assertRaises(ValueError):self.ns['rate_at'](t)
        with self.assertRaises(ValueError):self.ns['rate_at'](0,up=0)
        with self.assertRaises(ValueError):self.ns['rate_at'](0,down=-1)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
