from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'learning-curves.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class LearningCurveChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)

    def test_exact_finite_population_moments(self):
        from fractions import Fraction as F
        y=(-3,-2,-1,0,0,1,2,3);rows=self.ns['curve'](y,(1,2,4,6))
        self.assertEqual([r[1] for r in rows],[8,28,70,28])
        for n,count,tr,va,var in rows:
            self.assertEqual(tr,F(4*(n-1),n));self.assertEqual(va,F(4*(n+1),n));self.assertEqual(va-tr,F(8,n));self.assertGreaterEqual(var,0)
        self.assertEqual(rows[0][2],0)
    def test_validation_does_not_fit_and_symmetries(self):
        from fractions import Fraction as F
        split=self.ns['split_score'];curve=self.ns['curve'];y=[-3,-2,-1,0,0,1,2,3]
        a=split(y,(0,1));z=y.copy();z[-1]=30;b=split(z,(0,1));self.assertEqual(a[:2],b[:2]);self.assertNotEqual(a[2],b[2])
        rows=curve(y,(2,4));shift=curve([v+7 for v in y],(2,4));scale=curve([v*2 for v in y],(2,4))
        self.assertEqual(rows,shift)
        for a,b in zip(rows,scale):self.assertEqual(b[2:],[a[2]*4,a[3]*4,a[4]*16] if isinstance(b[2:],list) else (a[2]*4,a[3]*4,a[4]*16))
    def test_split_spread_and_boundaries(self):
        from fractions import Fraction as F
        from itertools import combinations
        split=self.ns['split_score'];row=self.ns['curve']((-1,0,2,3),(2,))[0]
        vals=[split((-1,0,2,3),s)[2] for s in combinations(range(4),2)];mu=sum(vals)/6
        self.assertEqual(row[4],sum(v*v for v in vals)/6-mu*mu)
        for ids in ((),(0,0),(0,1,2),(3,),(-1,),(True,)):
            with self.assertRaises(ValueError):split((1,2,3),ids)
        with self.assertRaises(ValueError):self.ns['curve']((1,2,3),(3,))

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
