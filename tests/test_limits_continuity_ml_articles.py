from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'limits-continuity.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class LimitsArticles(unittest.TestCase):
    def setUp(self):self.m={'__name__':'example_test'};exec(program(),self.m)
    def test_puncture_and_extension(self):
        F=self.m['F'];f=self.m['punctured_quotient']
        for x in [F(-2),F(0),F(9,10),F(1001,1000),F(7)]:self.assertEqual(f(x),x+1)
        with self.assertRaises(ValueError):f(1)
        self.assertEqual(self.m['continuous_extension'](1),2)
    def test_delta_samples_with_literal_bound(self):
        F=self.m['F']
        for eps in [F(1,100),F(3),F(100)]:
            delta=self.m['square_delta'](eps);self.assertEqual(delta,min(F(1),eps/3))
            for r in [F(-99,100),F(-1,2),F(1,2),F(99,100)]:
                x=1+r*delta;self.assertLess(abs(x*x-1),eps)
        self.assertEqual(self.m['square_delta'](F(1,100)),F(1,300))
    def test_invalid_tolerances_and_input(self):
        for eps in [0,-1,1.0,True]:
            with self.assertRaises(ValueError):self.m['square_delta'](eps)
        with self.assertRaises(ValueError):self.m['punctured_quotient'](1.01)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
