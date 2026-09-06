from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'matrix-calculus.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class MatrixCalculusArticles(unittest.TestCase):
    def setUp(self):
        self.m={'__name__':'example_test'};exec(program(),self.m)
    def test_literal_gradient_and_directional_polynomial(self):
        from fractions import Fraction as F
        x,w,y=[[1,2],[0,1]],[[1,-1],[2,0]],[[3,1],[1,-2]]
        f=self.m['loss_gradient'];loss,g=f(x,w,y)
        self.assertEqual((loss,g),(F(13,4),[[F(1),F(-1)],[F(5,2),F(-1)]]))
        for h in [F(-2),F(0),F(1,2),F(3)]:
            moved=[[w[0][0]+h,w[0][1]],[w[1][0],w[1][1]-h]]
            self.assertEqual(f(x,moved,y)[0],F(13,4)+2*h+F(3,2)*h*h)
    def test_rectangular_and_null_direction(self):
        f=self.m['loss_gradient']
        self.assertEqual(f([[1,2,0]],[[1,2],[0,1],[7,9]],[[0,0]]),(self.m['F'](17,2),[[1,4],[2,8],[0,0]]))
        self.assertEqual(f([[1,2,0]],[[1,2],[0,1],[-100,12]],[[0,0]]),f([[1,2,0]],[[1,2],[0,1],[7,9]],[[0,0]]))
    def test_contract(self):
        for x,w,y in [([],[[1]],[[1]]),([[1,2]],[[1]],[[1]]),([[1.0]],[[1]],[[1]]),([[True]],[[1]],[[1]]),([[1],[1,2]],[[1]],[[1],[1]])]:
            with self.assertRaises(ValueError):self.m['loss_gradient'](x,w,y)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
