from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'image-filtering.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]


class ImageFilteringTests(unittest.TestCase):
    def setUp(self):
        import numpy as np
        self.np=np;self.m={'__name__':'example'};exec(program(),self.m)
    def test_constant_and_boundary_counterexample(self):
        np=self.np;h=np.array([.25,.5,.25]);k=np.outer(h,h)
        self.assertEqual(self.m['filter2d']([[7]],k).item(),7)
        self.assertEqual(self.m['filter2d']([[7]],k,padding='zero').item(),1.75)
    def test_separable_matches_direct_for_rectangles_and_one_pixel(self):
        np=self.np;h=np.array([.2,.3,.5]);v=np.array([.1,.8,.1])
        for shape in [(1,1),(2,5),(5,2),(6,7)]:
            a=np.random.default_rng(3).normal(size=shape)
            for mode in ['edge','zero']:
                np.testing.assert_allclose(self.m['separable'](a,h,v,mode),self.m['filter2d'](a,np.outer(v,h),padding=mode),atol=1e-12)
    def test_nonsymmetric_kernel_matches_literal_index_reference(self):
        np=self.np;a=np.arange(20.).reshape(4,5);k=np.array([[0,1,2],[-1,3,1],[2,0,-2.]])
        expected=np.zeros_like(a)
        for y in range(4):
            for x in range(5):
                for dy in range(-1,2):
                    for dx in range(-1,2):
                        if 0<=y-dy<4 and 0<=x-dx<5:expected[y,x]+=k[dy+1,dx+1]*a[y-dy,x-dx]
        np.testing.assert_allclose(self.m['filter2d'](a,k,'convolution','zero'),expected)
    def test_derivative_sign_and_linearity(self):
        np=self.np;a=np.tile(np.arange(5.),(5,1));k=[[-.5,0,.5]]
        self.assertEqual(self.m['filter2d'](a,k)[2,2],1)
        self.assertEqual(self.m['filter2d'](a,k,'convolution')[2,2],-1)
        np.testing.assert_allclose(self.m['filter2d'](3*a+2,k),3*self.m['filter2d'](a,k))
    def test_invalid_inputs(self):
        for a,k in [([],[[1]]),([[1]],[[1,1]]),([[float('nan')]],[[1]])]:
            with self.assertRaises(ValueError):self.m['filter2d'](a,k)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
