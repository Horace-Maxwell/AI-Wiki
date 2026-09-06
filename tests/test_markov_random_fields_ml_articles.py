from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'markov-random-fields.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class MarkovFieldArticles(unittest.TestCase):
    def setUp(self):self.m={'__name__':'test'};exec(program(),self.m);self.j,self.z=self.m['chain_joint']([1,2],[[3,1],[1,3]],[[2,1],[1,2]])
    def test_literal_joint_and_conditionals(self):
        F=self.m['F'];p=self.m['conditional'];self.assertEqual(self.z,36)
        self.assertEqual([self.j[s] for s in sorted(self.j)],[F(w,36) for w in [6,3,1,2,4,2,6,12]])
        self.assertEqual(p(self.j,{0:1,2:1}),F(7,18));self.assertEqual(p(self.j,{0:1})*p(self.j,{2:1}),F(19,54))
        self.assertEqual(p(self.j,{1:1},{0:0,2:0}),F(1,7))
    def test_separator_and_scale_invariance(self):
        p=self.m['conditional'];build=self.m['chain_joint']
        for a,b,c in self.j:self.assertEqual(p(self.j,{0:a,2:c},{1:b}),p(self.j,{0:a},{1:b})*p(self.j,{2:c},{1:b}))
        scaled,z=build([1,2],[[21,7],[7,21]],[[2,1],[1,2]])
        self.assertEqual(z,252);self.assertEqual(scaled,self.j)
        flat,z=build([1,1],[[1,1],[1,1]],[[1,1],[1,1]])
        self.assertTrue(all(v==self.m['F'](1,8) for v in flat.values()))
    def test_contract(self):
        build=self.m['chain_joint'];p=self.m['conditional']
        for unary in [[0,1],[-1,1],[True,1],[.5,1],[1001,1],[1]]:
            with self.assertRaises(ValueError):build(unary,[[1,1],[1,1]],[[1,1],[1,1]])
        with self.assertRaises(ValueError):build([1,1],[[1]],[[1,1],[1,1]])
        for q in [{3:0},{True:0},{0:True},{0:2}]:
            with self.assertRaises(ValueError):p(self.j,q)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
