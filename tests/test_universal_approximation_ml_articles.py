from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'universal-approximation.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class ApproximationTests(unittest.TestCase):
    def ns(self):
        ns={'__name__':'test'};exec(program(),ns);return ns
    def test_knots_and_sharp_midpoints(self):
        ns=self.ns();F=ns['F'];g=ns['interpolate_square']
        for m in (1,2,4,8):
            for k in range(m+1):self.assertEqual(g(F(k,m),m),F(k*k,m*m))
            for k in range(m):
                x=F(2*k+1,2*m);self.assertEqual(g(x,m)-x*x,F(1,4*m*m))
            self.assertEqual(ns['audit'](m),(F(1,4*m*m),)*2)
    def test_cell_identity_and_tolerance(self):
        ns=self.ns();F=ns['F'];g=ns['interpolate_square']
        for m in (3,7):
            for k in range(m):
                a=F(k,m);b=F(k+1,m)
                for t in (F(1,5),F(2,3)):
                    x=a+t*(b-a);self.assertEqual(g(x,m)-x*x,(x-a)*(b-x))
        self.assertEqual(ns['audit'](5)[1],F(1,100));self.assertLess(ns['audit'](6)[1],F(1,100))
    def test_input_contract(self):
        g=self.ns()['interpolate_square']
        for x,m in [(0,0),(0,257),(0,True),(-1,2),(2,2),(0.5,2)]:
            with self.assertRaises(ValueError):g(x,m)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
