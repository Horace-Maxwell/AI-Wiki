from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'factor-graphs.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class FactorGraphArticles(unittest.TestCase):
    def setUp(self):self.m={'__name__':'test'};exec(program(),self.m);self.f=[((0,),[1,2]),((0,1),[3,1,1,3]),((1,2),[2,1,1,2])]
    def test_literal_chain_and_hard_constraints(self):
        F=self.m['F'];solve=self.m['tree_marginals'];m,z=solve(3,self.f)
        self.assertEqual(z,36);self.assertEqual(m,[(F(1,3),F(2,3)),(F(5,12),F(7,12)),(F(17,36),F(19,36))])
        m,z=solve(3,self.f+[((1,),[0,1])]);self.assertEqual(z,21);self.assertEqual(m,[(F(1,7),F(6,7)),(0,1),(F(1,3),F(2,3))])
        m,z=solve(3,[((0,1,2),[1,0,0,1,0,1,1,0])]);self.assertEqual(z,4);self.assertEqual(m,[(F(1,2),F(1,2))]*3)
        self.assertEqual(solve(1,[]),([(F(1,2),F(1,2))],2))
    def test_bayesian_collider_and_enumeration(self):
        F=self.m['F'];solve=self.m['tree_marginals'];product=self.m['product']
        factors=[((0,),[F(4,5),F(1,5)]),((1,),[F(9,10),F(1,10)]),((0,1,2),list(map(F,['.99','.01','.3','.7','.2','.8','.05','.95']))),((2,),[0,1])]
        m,z=solve(3,factors);self.assertEqual(z,F(1131,5000));self.assertEqual(m[0][1],F(815,1131));self.assertEqual(m[1][1],F(125,377))
        masses={}
        for state in product((0,1),repeat=3):
            w=F(1)
            for scope,table in factors:
                index=0
                for v in scope:index=2*index+state[v]
                w*=table[index]
            masses[state]=w
        for v in range(3):
            for x in (0,1):self.assertEqual(m[v][x],sum(w for s,w in masses.items() if s[v]==x)/sum(masses.values()))
    def test_contract_cycles_and_zero_mass(self):
        solve=self.m['tree_marginals']
        cases=[(True,[]),(9,[]),(2,[]),(2,[((0,1),[1]*4)]*2),(1,[((0,),[0,0])]),(1,[((0,),[-1,1])]),(1,[((0,),[True,1])]),(1,[((0,),[1001,1])]),(2,[((0,0),[1]*4)]),(1,[((1,),[1,1])]),(1,[((0,),[1])])]
        for n,factors in cases:
            with self.assertRaises(ValueError):solve(n,factors)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
