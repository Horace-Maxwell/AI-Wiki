from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'finite-differences.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class FiniteDifferenceArticles(unittest.TestCase):
    def setUp(self):self.m={'__name__':'test'};exec(program(),self.m)
    def test_exact_stencils_and_corner(self):
        F=self.m['F'];d=self.m['difference']
        for h in [F(1,2),F(1,4),F(1,8)]:
            self.assertEqual(d(lambda x:x**3,2,h,'forward'),12+6*h+h*h)
            self.assertEqual(d(lambda x:x**3,2,h),12+h*h)
            self.assertEqual(d(abs,0,h),0)
        self.assertEqual(d(lambda x:3*x+2,7,F(1,9)),3)
    def test_float_collapse_and_evaluation_count(self):
        import math
        self.assertEqual(1.0+1e-16,1.0)
        self.assertEqual((math.exp(1+1e-16)-math.exp(1))/1e-16,0)
        seen=[];self.m['difference'](lambda x:seen.append(x) or x,2,self.m['F'](1,4))
        self.assertEqual(seen,[self.m['F'](9,4),self.m['F'](7,4)])
    def test_contract(self):
        for x,h,method in [(0,0,'central'),(0,-1,'forward'),(True,1,'central'),(1.0,1,'central'),(0,1,'other')]:
            with self.assertRaises(ValueError):self.m['difference'](lambda x:x,x,h,method)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
