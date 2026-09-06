from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'belief-propagation.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class BeliefPropagationArticles(unittest.TestCase):
    def setUp(self):self.m={'__name__':'test'};exec(program(),self.m);self.u=[[1,2],[1,1],[1,1]];self.chain={(0,1):[[3,1],[1,3]],(1,2):[[2,1],[1,2]]}
    def test_tree_exactness_and_orientation(self):
        run=self.m['belief_propagation'];exact=self.m['exact_reference'];F=self.m['F'];b,it,res,done=run(self.u,self.chain)
        self.assertTrue(done);self.assertEqual(it,3)
        for row,want in zip(b,[F(2,3),F(7,12),F(19,36)]):self.assertAlmostEqual(row[1],float(want),places=12)
        edges={(0,1):[[1,2],[3,4]]};u=[[2,1],[1,3]];b,*_=run(u,edges)
        for row,want in zip(b,exact(u,edges)):self.assertAlmostEqual(row[1],float(want[1]),places=12)
    def test_loopy_stopping_is_not_accuracy(self):
        run=self.m['belief_propagation'];F=self.m['F'];triangle={**self.chain,(0,2):[[3,1],[1,3]]}
        b,it,res,done=run(self.u,triangle);exact=self.m['exact_reference'](self.u,triangle)
        self.assertEqual([r[1] for r in exact],[F(2,3),F(47,78),F(47,78)])
        self.assertTrue(done);self.assertLessEqual(res,1e-12);self.assertGreater(abs(b[0][1]-2/3),.02)
        self.assertFalse(run(self.u,triangle,max_steps=1)[3])
        damped,*_=run(self.u,triangle,rate=.5)
        for row,ref in zip(damped,b):self.assertAlmostEqual(row[1],ref[1],places=9)
    def test_contract(self):
        run=self.m['belief_propagation']
        for u,e in [([],{}),([[0,1]],{}),([[True,1]],{}),([[1,1]],{(0,0):[[1,1],[1,1]]}),([[1,1],[1,1]],{(1,0):[[1,1],[1,1]]})]:
            with self.assertRaises(ValueError):run(u,e)
        for options in [{'rate':0},{'rate':True},{'tolerance':0},{'max_steps':0},{'max_steps':True}]:
            with self.assertRaises(ValueError):run(self.u,self.chain,**options)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
