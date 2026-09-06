from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'semi-supervised-learning.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class SemiSupervisedTests(unittest.TestCase):
    def setUp(self):self.ns={'__name__':'test'};exec(program(),self.ns)
    def test_analytic_graphs_and_labels(self):
        fn=self.ns['propagate'];chain=self.ns['chain']
        for w,expected in [(chain(),[0,.25,.5,.75,1]),(chain(10),[0,1/34,1/17,3/34,1])]:
            f,done,_,_=fn(w,{0:0,4:1});self.assertTrue(done)
            for a,b in zip(f,expected):self.assertAlmostEqual(a,b,places=10)
            self.assertEqual([f[0],f[4]],[0,1])
    def test_boundary_scaling_and_budget(self):
        fn=self.ns['propagate'];w=self.ns['chain']();a=fn(w,{0:0,4:1})[0];b=fn([[7*v for v in row] for row in w],{0:0,4:1})[0]
        for x,y in zip(a,b):self.assertAlmostEqual(x,y,places=11)
        self.assertFalse(fn(w,{0:0,4:1},max_steps=1)[1])
        self.assertEqual(fn([[0]],{0:1})[0],[1])
        self.assertEqual(fn([[0,1],[1,0]],{0:1})[0],[1,1])
    def test_invalid_contracts(self):
        fn=self.ns['propagate']
        for w,labels in [([[0,0],[0,0]],{0:0}),([[0,1],[0,0]],{0:0}),([[1]],{0:0}),([[0]],{}),([[0]],{0:True}),([[0,float('nan')],[float('nan'),0]],{0:0})]:
            with self.assertRaises(ValueError):fn(w,labels)
        for kwargs in [dict(tol=0),dict(max_steps=True)]:
            with self.assertRaises(ValueError):fn(self.ns['chain'](),{0:0,4:1},**kwargs)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
