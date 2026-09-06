from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'mutual-information.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class MutualInformationArticles(unittest.TestCase):
    def setUp(self):self.m={'__name__':'test'};exec(program(),self.m)
    def test_literal_information(self):
        f=self.m['mutual_information'];log2=self.m['log2']
        self.assertEqual(f([[1,1],[1,1]]),0);self.assertEqual(f([[1,0],[0,1]]),1)
        self.assertAlmostEqual(f([[3,1],[1,3]]),1+.25*log2(.25)+.75*log2(.75),places=12)
        self.assertAlmostEqual(f([[0,1],[1,0],[0,1]]),log2(3)-2/3,places=12)
        self.assertEqual(f([[1,0],[0,1],[0,1],[1,0]]),1)
    def test_invariances_and_zero_support(self):
        f=self.m['mutual_information'];table=[[1,2,0],[4,1,3]];expected=f(table)
        self.assertAlmostEqual(f(list(zip(*table))),expected,places=12)
        self.assertAlmostEqual(f([row[::-1] for row in table[::-1]]),expected,places=12)
        self.assertAlmostEqual(f([[7*x for x in row] for row in table]),expected,places=12)
        self.assertAlmostEqual(f([row+[0] for row in table]+[[0]*4]),expected,places=12)
        self.assertEqual(f([[1000000]]),0)
    def test_contract(self):
        for table in [[],[[]],[[0]],[[1],[1,2]],[[True]],[[.5]],[[-1]],[[1000001]],[[1]*33],[[1]]*33]:
            with self.assertRaises(ValueError):self.m['mutual_information'](table)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
