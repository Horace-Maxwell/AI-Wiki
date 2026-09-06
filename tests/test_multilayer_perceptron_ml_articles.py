from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'multilayer-perceptron.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class MLPTests(unittest.TestCase):
    def ns(self):
        ns={'__name__':'test'};exec(program(),ns);return ns
    def test_xor_and_off_grid(self):
        ns=self.ns();f=ns['xor_network'];F=ns['F']
        self.assertEqual([f(x) for x in [(0,0),(0,1),(1,0),(1,1)]],[0,1,1,0])
        self.assertEqual(f([F(1,4),F(3,4)]),F(1,2))
        self.assertEqual([f(x,False) for x in [(0,0),(0,1),(1,0),(1,1),(7,-3)]],[0]*5)
    def test_affine_collapse_with_bias(self):
        ns=self.ns();l=ns['layer']
        for x in [(0,0),(1,2),(-3,4)]:
            out=l(l(x,[[1,2],[3,4]],[5,6]),[[7,8]],[9])
            self.assertEqual(out,[31*x[0]+46*x[1]+92])
    def test_shape_and_value_contract(self):
        l=self.ns()['layer']
        for args in [([],[[1]],[0]),([1],[[1,2]],[0]),([1],[[1]],[]),([1],[[1.5]],[0])]:
            with self.assertRaises(ValueError):l(*args)
        self.assertEqual(l([0],[[1]],[0],True),[0])

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
