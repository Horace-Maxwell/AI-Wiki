from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'learning-rate-schedules.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class ScheduleChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)

    def test_applied_rates_and_independent_product(self):
        from fractions import Fraction as F
        from math import prod
        train=self.ns['train'];rows=train();self.assertEqual([r[1] for r in rows],[F(1,2)]*2+[F(1,4)]*2+[F(1,8)]*2)
        for kind in ('constant','step','exponential','inverse'):
            rows=train(kind=kind);self.assertEqual(rows[-1][2],3-3*prod(1-r[1] for r in rows))
        self.assertLess(float(train(updates=32,kind='exponential')[-1][2]),2.2)
    def test_wrong_clock_and_resume(self):
        from fractions import Fraction as F
        train=self.ns['train'];good=train();bad=train(clock='microbatch');self.assertEqual([r[1] for r in bad[:3]],[F(1,2),F(1,4),F(1,16)]);self.assertNotEqual(good[-1][2],bad[-1][2])
        p=train(updates=3);r=train(updates=3,start=3,theta=p[-1][2]);self.assertEqual(r,good[3:]);self.assertNotEqual(train(updates=3,theta=p[-1][2])[-1][2],good[-1][2])
        self.assertEqual(train(microbatches=1),good)
    def test_formula_boundaries_and_contract(self):
        from fractions import Fraction as F
        rate=self.ns['rate_at'];self.assertEqual(rate(2),F(1,4));self.assertEqual(rate(3,'inverse'),F(1,5));self.assertEqual(rate(3,'exponential'),F(1,16))
        for t in (-1,True,1.5):
            with self.assertRaises(ValueError):rate(t)
        with self.assertRaises(ValueError):rate(0,period=0)
        with self.assertRaises(ValueError):rate(0,kind='unknown')

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
