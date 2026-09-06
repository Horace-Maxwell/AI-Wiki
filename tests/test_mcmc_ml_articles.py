from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'mcmc.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class MCMCArticles(unittest.TestCase):
    def setUp(self):self.m={'__name__':'test'};exec(program(),self.m);F=self.m['F'];self.w=[1,2,4];self.q=[[F(1,2),F(1,3),F(1,6)] for _ in self.w]
    def test_literal_matrix_balance_and_scale(self):
        F=self.m['F'];build=self.m['metropolis_matrix'];p=build(self.w,self.q);pi=[F(1,7),F(2,7),F(4,7)]
        self.assertEqual(p,[[F(1,2),F(1,3),F(1,6)],[F(1,6),F(2,3),F(1,6)],[F(1,24),F(1,12),F(7,8)]])
        self.assertEqual(build([7,14,28],self.q),p)
        for i in range(3):
            self.assertEqual(sum(p[i]),1)
            for j in range(3):self.assertEqual(pi[i]*p[i][j],pi[j]*p[j][i])
        bad=[[F(1,2),F(1,3),F(1,6)],[F(1,4),F(7,12),F(1,6)],[F(1,8),F(1,6),F(17,24)]];wrong=[F(3,11),F(4,11),F(4,11)]
        self.assertEqual([sum(wrong[i]*bad[i][j] for i in range(3)) for j in range(3)],wrong)
        self.assertNotEqual([sum(pi[i]*bad[i][j] for i in range(3)) for j in range(3)],pi)
    def test_sampler_repetition_and_one_way_support(self):
        sample=self.m['sample_mh'];build=self.m['metropolis_matrix']
        a=sample(self.w,self.q,steps=200,burn=0,seed=7);self.assertEqual(a,sample(self.w,self.q,steps=200,burn=0,seed=7));self.assertEqual(sum(a[0]),200);self.assertLessEqual(a[1],200)
        self.assertEqual(sample([1],[[1]],steps=20,burn=3),([20],0))
        cycle=[[0,1,0],[0,0,1],[1,0,0]];self.assertEqual(build([1,1,1],cycle),[[1,0,0],[0,1,0],[0,0,1]])
        self.assertEqual(sample([1,1,1],cycle,steps=10,burn=0),([10,0,0],0))
    def test_contract(self):
        build=self.m['metropolis_matrix'];sample=self.m['sample_mh']
        for w,q in [([],[]),([0],[[1]]),([True],[[1]]),([1],[[.5]]),([1],[[0]]),([1000001],[[1]]),([1,2],[[1]])]:
            with self.assertRaises(ValueError):build(w,q)
        for options in [{'steps':0},{'steps':True},{'burn':-1},{'seed':True},{'seed':-1},{'start':3}]:
            with self.assertRaises(ValueError):sample(self.w,self.q,**options)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
