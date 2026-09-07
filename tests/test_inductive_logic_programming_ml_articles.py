from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'inductive-logic-programming.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]


class ILPTests(unittest.TestCase):
    def setUp(self):
        self.m={'__name__':'example'};exec(program(),self.m)
        self.edges=[('a','b'),('b','c'),('c','d'),('x','y')]
        self.pos=[('a','c'),('b','d')];self.neg=[('a','b'),('c','a'),('a','d')]
    def test_unique_join_rule_and_held_out_entities(self):
        learned=self.m['learn'](self.edges,self.pos,self.neg)
        self.assertEqual(learned,[(('X','Y'),('Y','Z'))])
        self.assertEqual(self.m['consequences'](learned[0],{('p','q'),('q','r'),('r','s')},('p','q','r','s')),{('p','r'),('q','s')})
    def test_all_small_graphs_against_two_edge_composition(self):
        import itertools
        nodes=('a','b','c');possible=list(itertools.product(nodes,repeat=2));body=(('X','Y'),('Y','Z'))
        for mask in range(1<<len(possible)):
            edges={edge for i,edge in enumerate(possible) if mask>>i&1}
            reference={(a,d) for a,b in edges for c,d in edges if b==c}
            self.assertEqual(self.m['consequences'](body,edges,nodes),reference)
    def test_no_labels_are_ambiguous(self):
        self.assertEqual(len(self.m['hypotheses']()),28)
        self.assertEqual(len(self.m['learn'](self.edges,[],[])),28)
        self.assertEqual(len(set(self.m['hypotheses']())),28)
    def test_renaming_preserves_rule(self):
        rename=lambda rows:[('node-'+a,'node-'+b) for a,b in rows]
        self.assertEqual(self.m['learn'](rename(self.edges),rename(self.pos),rename(self.neg)),[(('X','Y'),('Y','Z'))])
    def test_no_background_cannot_cover_required_example(self):
        self.assertEqual(self.m['learn']([],[('a','b')],[]),[])
    def test_conflicts_and_invalid_facts(self):
        with self.assertRaises(ValueError):self.m['learn'](self.edges,[('a','c')],[('a','c')])
        with self.assertRaises(ValueError):self.m['learn']([('a',)],[],[])
        with self.assertRaises(ValueError):self.m['learn']([(str(i),str(i+1)) for i in range(9)],[],[])

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
