from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'expert-routing.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestExpertRouting(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_capacity_residuals_and_no_overflow_with_larger_buffer(self):
        import numpy as np
        n=self.ns;out,f,aux,state=n['dispatch'](np.arange(1,7),n['example_logits']());choice,accepted,occupied,capacity,calls=state
        np.testing.assert_array_equal(np.bincount(choice,minlength=3),[4,1,1]);np.testing.assert_array_equal(occupied,[2,1,1]);self.assertEqual(capacity,2);self.assertEqual(calls,4)
        np.testing.assert_array_equal(np.flatnonzero(~accepted),[2,3]);np.testing.assert_array_equal(out[~accepted],[3,4]);self.assertAlmostEqual(aux,1.283458966,places=9)
        self.assertEqual(n['dispatch'](np.arange(1,7),n['example_logits'](),2)[3][-1],6)
    def test_balance_gradient_finite_difference(self):
        import numpy as np
        n=self.ns;z=n['example_logits']();p,choice,*_=n['route'](z);f=np.bincount(choice,minlength=3)/6;value,g=n['balance'](p,f)
        for i in range(6):
            for j in range(3):
                d=np.zeros_like(z);d[i,j]=1e-6;plus=n['balance'](n['route'](z+d)[0],f)[0];minus=n['balance'](n['route'](z-d)[0],f)[0]
                self.assertAlmostEqual(g[i,j],(plus-minus)/2e-6,places=8)
        np.testing.assert_allclose(g.sum(axis=1),0,atol=1e-15)
    def test_uniform_tie_counterexample_and_order_policy(self):
        import numpy as np
        n=self.ns;p,choice,accepted,occupied,cap=n['route'](np.zeros((6,3)));value,g=n['balance'](p,np.array([1.,0,0]));self.assertEqual(value,1);self.assertEqual(accepted.sum(),2);self.assertGreater(np.linalg.norm(g),0)
        order=np.array([3,2,1,0,4,5]);a=n['route'](n['example_logits']())[2];b=n['route'](n['example_logits']()[order])[2];self.assertFalse(np.array_equal(a[order],b))
        with self.assertRaises(ValueError):n['route'](np.zeros((6,3)),0)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
