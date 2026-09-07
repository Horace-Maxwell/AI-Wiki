from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'program-synthesis.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]


class ProgramSynthesisTests(unittest.TestCase):
    def setUp(self):
        self.m={'__name__':'example'};exec(program(),self.m);self.domain=(-2,-1,0,1,2)
    def test_counterexample_and_full_declared_domain(self):
        expr,trace=self.m['synthesise'](lambda x:x*x+1,self.domain,[(0,1),(1,2)])
        self.assertEqual(trace[0],('(x + 1)',-2));self.assertIsNone(trace[-1][1])
        self.assertEqual([self.m['run'](expr,x) for x in self.domain],[5,2,1,2,5])
        self.assertEqual(len(trace),2)
    def test_grammar_counts_and_unique_trees(self):
        self.assertEqual(len(self.m['expressions'](1)),3)
        self.assertEqual(len(self.m['expressions'](3)),3+18)
        trees=self.m['expressions'](5);self.assertEqual(len(trees),3+18+216)
        self.assertEqual(len(trees),len(set(trees)))
    def test_ambiguity_of_examples(self):
        a=('+',('x',),('const',1));b=('+',('*',('x',),('x',)),('const',1))
        for x in (0,1):self.assertEqual(self.m['run'](a,x),self.m['run'](b,x))
        self.assertNotEqual(self.m['run'](a,-2),self.m['run'](b,-2))
    def test_bound_failure_and_identity(self):
        self.assertIsNone(self.m['synthesise'](lambda x:x*x+1,self.domain,[(0,1)],3)[0])
        self.assertEqual(self.m['synthesise'](lambda x:x,self.domain,[],1)[0],('x',))
    def test_finite_domain_is_the_guarantee(self):
        expr,_=self.m['synthesise'](lambda x:x*x+1,(0,1),[(0,1),(1,2)],3)
        self.assertEqual(self.m['run'](expr,2),3)
        self.assertNotEqual(self.m['run'](expr,2),5)
    def test_iterator_examples_are_checked(self):
        with self.assertRaises(ValueError):self.m['synthesise'](lambda x:x*x+1,self.domain,iter([(0,99)]))
    def test_invalid_examples_domains_and_bound(self):
        for domain,examples,bound in [((),[],5),((0,0),[],5),(self.domain,[(0,99)],5),(self.domain,[(9,82)],5),(self.domain,[],8)]:
            with self.assertRaises(ValueError):self.m['synthesise'](lambda x:x*x+1,domain,examples,bound)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
