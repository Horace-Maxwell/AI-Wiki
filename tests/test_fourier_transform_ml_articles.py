from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'fourier-transform.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class FourierArticles(unittest.TestCase):
    def setUp(self):self.m={'__name__':'test'};exec(program(),self.m)
    def test_literal_spectra_and_parseval(self):
        np=self.m['np'];a=self.m['analyze']
        for signal,expected in [([1,0,0,0],[1,1,1,1]),([1,1,1,1],[4,0,0,0]),([1,-1,1,-1],[0,0,4,0])]:
            got,restored=a(signal);np.testing.assert_allclose(got,expected,atol=1e-12,rtol=0)
            self.assertAlmostEqual(float(np.sum(np.abs(got)**2)/len(signal)),float(np.sum(np.abs(signal)**2)))
    def test_complex_odd_length_and_scale(self):
        np=self.m['np']
        for x in [[2+3j],[1j,2,-3j],[1e6,-1e6,0,2]]:
            got,restored=self.m['analyze'](x);np.testing.assert_allclose(restored,x,atol=1e-7,rtol=1e-12)
    def test_contract(self):
        for x in [[],[1]*33,[True],['1'],[[1]], [float('nan')],[float('inf')],[1e7]]:
            with self.assertRaises(ValueError):self.m['analyze'](x)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
