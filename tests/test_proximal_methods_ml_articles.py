from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'proximal-methods.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class ProximalArticles(unittest.TestCase):
    def setUp(self):self.m={'__name__':'example_test'};exec(program(),self.m)
    def test_soft_threshold_values_and_boundaries(self):
        F=self.m['F'];soft=self.m['soft']
        self.assertEqual([soft(v,1) for v in [-2,F(-1,2),0,F(1,2),2]],[-1,0,0,0,1])
        self.assertEqual(soft(1,1),0);self.assertEqual(soft(-1,1),0);self.assertEqual(soft(F(2,3),0),F(2,3))
    def test_trajectory_and_analytic_subgradient_certificate(self):
        F=self.m['F'];update=self.m['update'];objective=self.m['objective'];x=(F(0),F(0))
        self.assertEqual(update(x),(F(1,2),F(1,6)))
        for k in range(12):
            new=update(x);self.assertLessEqual(objective(new),objective(x));x=new
            if k>=2:self.assertEqual(x[1],0)
        opt=(F(3,4),F(0));self.assertEqual(update(opt),opt);self.assertEqual(objective(opt),F(-9,16))
        self.assertEqual((2*opt[0]+opt[1]-2+F(1,2),opt[0]+2*opt[1]-1+F(1,4)),(0,0))
        self.assertLessEqual(F(1,4),F(1,2));self.assertGreaterEqual(objective(x),objective(opt))
    def test_contract(self):
        with self.assertRaises(ValueError):self.m['soft'](1,-1)
        for x,t in [((0,0),0),((0,0),1),((True,0),self.m['F'](1,3)),((0,),self.m['F'](1,3)),((0,0),0.1)]:
            with self.assertRaises(ValueError):self.m['update'](x,t)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
