from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'xavier-initialization.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class XavierTests(unittest.TestCase):
    def ns(self):
        ns={'__name__':'test'};exec(program(),ns);return ns
    def test_literal_moments(self):
        ns=self.ns();F=ns['F'];v,std,a=ns['xavier_parameters'](2,6)
        self.assertEqual(v,F(1,4));self.assertEqual(std,0.5);self.assertAlmostEqual(a*a/3,0.25)
        self.assertEqual(ns['exact_sign_variance'](2,F(1,2)),F(1,2));self.assertEqual(ns['exact_sign_variance'](6,F(1,2)),F(3,2))
        for k in (1,3,8):self.assertEqual(ns['exact_sign_variance'](k,F(1,3)),F(k,9))
    def test_sampling_and_fan_symmetry(self):
        ns=self.ns();f=ns['initialize'];w=f(2,6,7);bound=ns['xavier_parameters'](2,6)[2]
        self.assertEqual((len(w),len(w[0])),(6,2));self.assertEqual(w,f(2,6,7));self.assertNotEqual(w,f(2,6,8))
        self.assertTrue(all(-bound<=v<=bound for row in w for v in row))
        self.assertEqual(ns['xavier_parameters'](2,6),ns['xavier_parameters'](6,2))
        self.assertEqual(ns['xavier_parameters'](4,4)[0],ns['F'](1,4))
    def test_contract(self):
        ns=self.ns()
        for d,h in [(0,2),(2,65),(True,2),(2,1.5)]:
            with self.assertRaises(ValueError):ns['xavier_parameters'](d,h)
        for k in (0,9,True):
            with self.assertRaises(ValueError):ns['exact_sign_variance'](k,1)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
