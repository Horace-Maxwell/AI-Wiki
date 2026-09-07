from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'efficient-architectures.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestEfficientArchitectures(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_literal_output_and_mac_counts(self):
        import numpy as np
        n=self.ns;r=n['separable_and_dense'](*n['example']());np.testing.assert_array_equal(r[0],r[1]);np.testing.assert_array_equal(r[0][2,2],[62,128,-50])
        self.assertEqual(r[3],(600,1350));self.assertEqual(r[4],(24,54));self.assertEqual(r[3][0]/r[3][1],4/9)
    def test_rank_constraint_and_single_channel_counterexample(self):
        import numpy as np
        n=self.ns;x,d,p=n['example']();kernel=n['separable_and_dense'](x,d,p)[2]
        for channel in range(2):self.assertLessEqual(np.linalg.matrix_rank(kernel[:,:,channel,:].reshape(9,3)),1)
        arbitrary=np.zeros((9,2));arbitrary[0,0]=arbitrary[1,1]=1;self.assertEqual(np.linalg.matrix_rank(arbitrary),2)
        self.assertEqual(n['separable_and_dense'](x,d,p[:,:1])[3],(500,450))
    def test_boundary_pixels_and_input_contract(self):
        import numpy as np
        n=self.ns;x=np.array([[[2.]]]);d=np.ones((3,3,1));p=np.array([[3.,-1.]])
        r=n['separable_and_dense'](x,d,p);np.testing.assert_array_equal(r[0],[[[6,-2]]]);np.testing.assert_array_equal(r[0],r[1])
        with self.assertRaises(ValueError):n['separable_and_dense'](x,np.ones((2,2,1)),p)
        with self.assertRaises(ValueError):n['separable_and_dense'](x,d,np.ones((2,2)))

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
