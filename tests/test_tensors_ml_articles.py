from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'tensors.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TensorShapeArticles(unittest.TestCase):
    def setUp(self):self.m={'__name__':'example_test'};exec(program(),self.m)
    def test_literal_values_and_batch_independence(self):
        np=self.m['np'];x=np.arange(12).reshape(2,3,2);w=[[1,-1],[2,0]]
        expected=[[[2,0],[8,-2],[14,-4]],[[20,-6],[26,-8],[32,-10]]]
        np.testing.assert_array_equal(self.m['project_tokens'](x,w),expected)
        x[1]=99;np.testing.assert_array_equal(self.m['project_tokens'](x,w)[0],expected[0])
        np.testing.assert_array_equal(self.m['project_tokens'](np.ones((1,1,32),dtype=int)*100,np.ones((32,1),dtype=int)*100),[[[320000]]])
    def test_axis_semantics_not_just_shape(self):
        np=self.m['np'];x=np.arange(12).reshape(2,3,2)
        a=x.transpose(1,0,2);b=x.reshape(3,2,2)
        self.assertEqual(a.shape,b.shape);self.assertEqual((a[1,0,0],b[1,0,0]),(2,4))
        np.testing.assert_array_equal(a.transpose(1,0,2),x)
    def test_contract(self):
        np=self.m['np'];f=self.m['project_tokens']
        for x,w in [(np.zeros((1,1)),[[1]]),(np.zeros((1,1,1),dtype=int),[[1],[2]]),([[[True]]],[[1]]),([[[101]]],[[1]]),(np.zeros((1,0,1),dtype=int),[[1]])]:
            with self.assertRaises(ValueError):f(x,w)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
