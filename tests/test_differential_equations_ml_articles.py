from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'differential-equations.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class ODEArticles(unittest.TestCase):
    def setUp(self):self.m={'__name__':'test'};exec(program(),self.m)
    def test_exact_recurrences_and_boundary(self):
        F=self.m['F'];d=self.m['decay']
        self.assertEqual(d(2,F(1,4),4),[F(1),F(1,2),F(1,4),F(1,8),F(1,16)])
        self.assertEqual(d(2,1,4),[1,-1,1,-1,1])
        self.assertEqual(d(2,F(5,4),4)[-1],F(81,16))
        self.assertEqual(d(2,F(1,4),4,'implicit')[-1],F(16,81))
    def test_fixed_time_convergence_and_zero_rate(self):
        import math
        F=self.m['F'];d=self.m['decay'];truth=math.exp(-2)
        for method in ['explicit','implicit']:
            errors=[abs(float(d(2,F(1,n),n,method)[-1])-truth) for n in [4,8,16]]
            self.assertGreater(errors[0],errors[1]);self.assertGreater(errors[1],errors[2])
        self.assertEqual(d(0,1,3,initial=7),[7,7,7,7]);self.assertEqual(d(2,1,0),[1])
    def test_contract(self):
        for rate,h,n,m in [(-1,1,1,'explicit'),(1,0,1,'explicit'),(True,1,1,'explicit'),(1,1,True,'explicit'),(1,1,129,'explicit'),(1,1,1,'unknown')]:
            with self.assertRaises(ValueError):self.m['decay'](rate,h,n,m)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
