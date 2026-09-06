from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'sampling-bias.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class SamplingBiasArticles(unittest.TestCase):
    def setUp(self):self.m={'__name__':'test'};exec(program(),self.m)
    def test_literal_design(self):
        F=self.m['F'];f=self.m['one_draw_design'];target,outcomes,naive,ht=f([0,2,8],[F(1,2),F(1,3),F(1,6)])
        self.assertEqual(target,F(10,3));self.assertEqual(outcomes,[0,2,16])
        self.assertEqual(naive,(F(2),F(-4,3),F(8),F(88,9)))
        self.assertEqual(ht,(F(10,3),F(0),F(296,9),F(296,9)))
    def test_design_properties(self):
        F=self.m['F'];f=self.m['one_draw_design']
        for values,pi in [([0,2,8],[F(1,3)]*3),([-5,3],[F(1,4),F(3,4)]),([7],[1])]:
            result=f(values,pi);self.assertEqual(result[3][0],result[0]);self.assertEqual(result[3][1],0)
            self.assertEqual(result[3][3],result[3][2])
        same=f([0,2,8],[F(1,3)]*3);self.assertEqual(same[2],same[3])
    def test_contract(self):
        f=self.m['one_draw_design']
        for values,pi in [([],[]),([1],[0]),([1,2],[1,0]),([1],[2]),([1],[.5]),([True],[1]),([1,2],[1]),([1]*31,[1]*31)]:
            with self.assertRaises(ValueError):f(values,pi)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
