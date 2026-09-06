from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'credible-intervals.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class CredibleArticles(unittest.TestCase):
    def setUp(self):self.m={'__name__':'test'};exec(program(),self.m)
    def test_literal_cdf_and_probability(self):
        F=self.m['F'];cdf=self.m['cdf42']
        self.assertEqual((cdf(0),cdf(1),cdf(F(1,2))),(0,1,F(3,16)))
        self.assertEqual(1-cdf(F(1,2)),F(13,16))
    def test_quantile_brackets_and_mass(self):
        F=self.m['F'];cdf=self.m['cdf42'];q=self.m['quantile_bracket']
        for p in [F(1,20),F(1,2),F(19,20)]:
            lo,hi=q(p);self.assertLessEqual(cdf(lo),p);self.assertGreaterEqual(cdf(hi),p);self.assertEqual(hi-lo,F(1,2**60))
        self.assertGreaterEqual(cdf(q(F(19,20))[1])-cdf(q(F(1,20))[0]),F(9,10))
        self.assertEqual(q(0),(0,0));self.assertEqual(q(1),(1,1))
    def test_contract(self):
        for p,n in [(0.5,60),(True,60),(-1,60),(1,0),(1,True)]:
            with self.assertRaises(ValueError):self.m['quantile_bracket'](p,n)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
