from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'mixture-of-experts.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestMixtureOfExperts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_literal_dense_and_sparse_outputs(self):
        import numpy as np
        n=self.ns;g,e=n['initial']();dense=n['mixture']([1,-1],g,e);top2=n['mixture']([1,-1],g,e,2);top1=n['mixture']([1,-1],g,e,1)
        self.assertAlmostEqual(dense[0],1.064667325,places=9);self.assertAlmostEqual(top2[0],1.268941421,places=9);self.assertEqual(top1[0],1)
        self.assertEqual(top2[1],[0,1]);np.testing.assert_array_equal(top1[2],[1]);self.assertEqual(g.size+e.size,18)
    def test_all_parameter_gradients_by_finite_difference(self):
        import numpy as np
        n=self.ns;g,e=n['initial']();x=np.array([1.,-1.]);value,dg,de=n['dense_loss_grad'](x,.5,g,e)
        for matrix,ref,is_gate in [(g,dg,True),(e,de,False)]:
            for i in range(3):
                for j in range(3):
                    d=np.zeros((3,3));d[i,j]=1e-6
                    plus=n['dense_loss_grad'](x,.5,g+d if is_gate else g,e if is_gate else e+d)[0]
                    minus=n['dense_loss_grad'](x,.5,g-d if is_gate else g,e if is_gate else e-d)[0]
                    self.assertAlmostEqual(ref[i,j],(plus-minus)/2e-6,places=8)
        np.testing.assert_allclose(dg.sum(axis=0),0,atol=1e-15)
    def test_training_identical_experts_and_invalid_k(self):
        import numpy as np
        n=self.ns;g,e,history,final=n['train']();self.assertLess(final,.03);self.assertLess(final,history[0])
        same=np.tile([1.,0.,0.],(3,1));_,dg,_=n['dense_loss_grad']([1.,-1.],0,g,same);np.testing.assert_allclose(dg,0,atol=1e-15)
        with self.assertRaises(ValueError):n['mixture']([1,-1],g,e,0)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
