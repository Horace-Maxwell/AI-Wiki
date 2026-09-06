from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'tensor-products.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TensorProductArticles(unittest.TestCase):
    def setUp(self):self.m={'__name__':'example_test'};exec(program(),self.m)
    def test_literal_rectangular_action_and_order(self):
        np=self.m['np'];a=[[1,2],[-1,0]];x=[[1,2],[3,4]];b=[[1,0],[0,1],[1,-1]]
        direct,explicit,shape=self.m['pair_action'](a,x,b)
        np.testing.assert_array_equal(direct,[[7,10,-3],[-1,-2,1]])
        np.testing.assert_array_equal(explicit,direct);self.assertEqual(shape,(6,4))
        np.testing.assert_array_equal(direct.ravel(order='F'),[7,-1,10,-2,-3,1])
        wrong=(np.kron(b,a)@np.array(x).ravel()).reshape(2,3)
        self.assertFalse(np.array_equal(wrong,direct))
    def test_blocks_and_maximum_bound(self):
        np=self.m['np'];np.testing.assert_array_equal(np.kron([[1,2],[3,4]],[[0,5]]),[[0,5,0,10],[0,15,0,20]])
        v=np.full((16,16),10);a,b,_=self.m['pair_action'](v,v,v)
        np.testing.assert_array_equal(a,np.full((16,16),256000));np.testing.assert_array_equal(a,b)
    def test_contract(self):
        for a,x,b in [([],[[1]],[[1]]),([[1,2]],[[1]],[[1]]),([[1]],[[True]],[[1]]),([[1]],[[11]],[[1]]),([[1]],[[1.0]],[[1]])]:
            with self.assertRaises(ValueError):self.m['pair_action'](a,x,b)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
