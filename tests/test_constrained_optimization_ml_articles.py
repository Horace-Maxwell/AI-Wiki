from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'constrained-optimization.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class ConstrainedArticles(unittest.TestCase):
    def setUp(self):self.m={'__name__':'example_test'};exec(program(),self.m)
    def test_literal_projections_and_kkt_certificate(self):
        F=self.m['F'];project=self.m['project_simplex'];a=[F(4,5),F(3,10),F(-1,5)]
        x,theta=project(a);self.assertEqual((x,theta),([F(3,4),F(1,4),F(0)],F(1,20)))
        for u,v in zip(x,a):
            lam=max(theta-v,F(0));self.assertEqual(u-v-lam+theta,0);self.assertEqual(lam*u,0)
        self.assertEqual(project([-2,-2]),([F(1,2),F(1,2)],F(-5,2)))
        self.assertEqual(project([5]),([F(1)],F(4)))
        self.assertEqual(project([0,0,0])[0],[F(1,3)]*3)
        self.assertEqual(project([1,0,0])[0],[F(1),F(0),F(0)])
        self.assertEqual(project([a[2],a[0],a[1]])[0],[x[2],x[0],x[1]])
    def test_feasible_trajectory_and_normalization_gap(self):
        F=self.m['F'];a=[F(4,5),F(3,10),F(-1,5)];opt=self.m['project_simplex'](a)[0];loss=self.m['loss']
        self.assertEqual(loss(opt,a),F(9,400))
        self.assertEqual(loss([F(8,11),F(3,11),F(0)],a)-loss(opt,a),F(1,1936))
        self.assertEqual(loss([F(1),F(0),F(0)],a)-loss(opt,a),F(1,16))
        x=[F(1,3)]*3
        for _ in range(8):
            new=self.m['projected_step'](x,a);self.assertEqual(sum(new),1);self.assertGreaterEqual(min(new),0);self.assertLessEqual(loss(new,a),loss(x,a));x=new
        self.assertEqual(self.m['projected_step'](opt,a),opt)
        self.assertEqual(self.m['projected_step']([F(1,3)]*3,a,F(1)),opt)
    def test_contract(self):
        for values in [[],[1]*65,[True],[1.0]]:
            with self.assertRaises(ValueError):self.m['project_simplex'](values)
        for x,a,t in [([0,0],[1,1],1),([1],[1,2],1),([1],[0],0),([1],[0],2),([1],[0],True)]:
            with self.assertRaises(ValueError):self.m['projected_step'](x,a,t)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
