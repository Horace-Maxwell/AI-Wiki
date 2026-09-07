from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'automated-theorem-proving.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]


class AutomatedTheoremTests(unittest.TestCase):
    def setUp(self):
        self.m={'__name__':'example'};exec(program(),self.m)
    def test_known_refutation(self):
        clauses=[{1},{-1,2},{-2}];found,proof=self.m['prove_unsat'](clauses)
        self.assertTrue(found);self.assertTrue(self.m['verify'](clauses,proof))
    def test_all_two_atom_cnfs_against_truth_tables(self):
        import itertools
        clauses=[frozenset(v for v in pair if v) for pair in itertools.product((0,1,-1),(0,2,-2))]
        for mask in range(1<<len(clauses)):
            cnf=[c for i,c in enumerate(clauses) if mask>>i&1]
            sat=any(all(any((assignment[abs(lit)-1] if lit>0 else not assignment[abs(lit)-1]) for lit in c) for c in cnf) for assignment in itertools.product((False,True),repeat=2))
            found,proof=self.m['prove_unsat'](cnf)
            self.assertEqual(found,not sat)
            self.assertEqual(self.m['verify'](cnf,proof),not sat)
    def test_double_pivot_forgery_and_forward_reference(self):
        self.assertFalse(self.m['verify']([{1,2},{-1,-2}],[(0,1,1,())]))
        self.assertFalse(self.m['verify']([{1},{-1}],[(9,0,1,())]))
        self.assertFalse(self.m['verify']([{1},{-1}],[(0,1,2,())]))
    def test_empty_input_and_empty_axiom(self):
        self.assertFalse(self.m['prove_unsat']([])[0]);self.assertFalse(self.m['verify']([],[]))
        self.assertTrue(self.m['prove_unsat']([set()])[0]);self.assertTrue(self.m['verify']([set()],[]))
    def test_malformed_literals_and_certificate(self):
        for clauses in [[{0}],[{True}],[{1,2,3,4,5,6,7}]]:
            with self.assertRaises(ValueError):self.m['prove_unsat'](clauses)
        self.assertFalse(self.m['verify']([{1},{-1}],[(0,1,1,(True,))]))
    def test_tautology_does_not_refute(self):
        self.assertFalse(self.m['prove_unsat']([{1,-1}])[0])

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
