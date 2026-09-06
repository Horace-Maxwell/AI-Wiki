from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'p-values.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class PValueArticles(unittest.TestCase):
    def setUp(self):self.m={'__name__':'test'};exec(program(),self.m)
    def test_literal_pvalues_and_size(self):
        F=self.m['F'];p=self.m['pvalues']
        self.assertEqual(p(10,9),(F(11,1024),F(11,512),F(5,512)))
        self.assertEqual(p(10,8)[0],F(7,128));self.assertEqual(self.m['null_size'](10,F(1,20)),F(11,1024))
        self.assertEqual(p(10,0)[0],1);self.assertEqual(p(10,5)[1],1)
    def test_exact_null_calibration_at_attainable_thresholds(self):
        for n in [1,4,10]:
            self.assertEqual(sum(self.m['fair_masses'](n)),1)
            for k in range(n+1):
                alpha=self.m['pvalues'](n,k)[0]
                self.assertLessEqual(self.m['null_size'](n,alpha),alpha)
    def test_contract(self):
        for n,k in [(0,0),(True,0),(101,0),(10,-1),(10,11),(10,True)]:
            with self.assertRaises(ValueError):self.m['pvalues'](n,k)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
