from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'coordinate-descent.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class CoordinateArticles(unittest.TestCase):
    def setUp(self):self.m={'__name__':'example_test'};exec(program(),self.m)
    def test_literal_sweeps_and_closed_recurrence(self):
        F=self.m['F'];rows=self.m['cyclic'](6)
        self.assertEqual(rows[1],(F(1,2),F(-1,4),F(-5,16)))
        self.assertEqual(rows[2][:2],(F(5,8),F(-5,16)))
        for k,(x,y,value) in enumerate(rows):
            self.assertEqual((x,y),(F(2,3)*(1-F(1,4**k)),F(-1,3)*(1-F(1,4**k))))
            self.assertEqual(value+F(1,3),F(1,3*16**k))
            if k:self.assertEqual((2*x+y-1,x+2*y),(-F(1,4**k),0))
    def test_nonsmooth_counterexample_and_other_start(self):
        F=self.m['F'];f=lambda x,y:max(x,y)+(x*x+y*y)/2;t=F(1,4)
        self.assertEqual(f(-t,-t),F(-3,16));self.assertEqual(f(-t,0),F(1,32))
        rows=self.m['cyclic'](5,(7,-3));self.assertTrue(all(b[2]<=a[2] for a,b in zip(rows,rows[1:])))
        self.assertEqual(self.m['cyclic'](0),[(F(0),F(0),F(0))])
    def test_contract(self):
        for n,start in [(True,(0,0)),(-1,(0,0)),(51,(0,0)),(1,(0,)),(1,(True,0)),(1,(1.0,0))]:
            with self.assertRaises(ValueError):self.m['cyclic'](n,start)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
