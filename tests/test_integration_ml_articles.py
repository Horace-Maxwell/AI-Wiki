from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'integration.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class IntegrationArticles(unittest.TestCase):
    def setUp(self):self.m={'__name__':'example_test'};exec(program(),self.m)
    def test_exact_polynomials_and_quartic_error(self):
        F=self.m['F'];q=self.m['integrate']
        for n in [2,4,8]:
            self.assertEqual(q(lambda x:x*x,0,1,n)-F(1,3),F(1,6*n*n))
            for degree in range(4):self.assertEqual(q(lambda x:x**degree,0,1,n,'simpson'),F(1,degree+1))
            self.assertEqual(q(lambda x:x**4,0,1,n,'simpson')-F(1,5),F(2,15*n**4))
        self.assertEqual(q(lambda x:2*x**3,0,1,4,'simpson'),F(1,2))
    def test_orientation_signed_area_and_evaluations(self):
        F=self.m['F'];q=self.m['integrate'];seen=[]
        self.assertEqual(q(lambda x:seen.append(x) or x,0,1,4),F(1,2))
        self.assertEqual(seen,[F(0),F(1,4),F(1,2),F(3,4),F(1)])
        self.assertEqual(q(lambda x:x,1,0,4),F(-1,2))
        self.assertEqual(q(lambda x:x,-1,1,4),0)
        self.assertEqual(q(abs,-1,1,4),1)
        self.assertEqual(q(lambda _:(_ for _ in ()).throw(RuntimeError()),0,0,4),0)
    def test_contract(self):
        q=self.m['integrate']
        for n,method in [(0,'trapezoid'),(True,'trapezoid'),(3,'simpson'),(2,'other'),(1001,'trapezoid')]:
            with self.assertRaises(ValueError):q(lambda x:x,0,1,n,method)
        with self.assertRaises(ValueError):q(lambda x:1.0,0,1,2)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
