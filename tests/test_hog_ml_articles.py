from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'hog.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]


class HOGTests(unittest.TestCase):
    def setUp(self):
        import numpy as np
        self.np=np;self.m={'__name__':'example'};exec(program(),self.m)
        self.ramp=np.tile(np.arange(16.),(16,1))
    def test_horizontal_and_vertical_ramp_reference(self):
        np=self.np;h=np.zeros((4,9));h[:,0]=.5
        np.testing.assert_allclose(self.m['hog'](self.ramp),h.ravel(),atol=1e-12)
        v=np.zeros((4,9));v[:,4:6]=1/np.sqrt(8)
        np.testing.assert_allclose(self.m['hog'](self.ramp.T),v.ravel(),atol=1e-12)
    def test_descriptor_dimensions_and_zero(self):
        np=self.np
        for shape,count in [((16,16),36),((24,16),72),((128,64),3780)]:
            v=self.m['hog'](np.ones(shape));self.assertEqual(v.size,count);self.assertEqual(np.linalg.norm(v),0)
    def test_contrast_gain_and_reversal(self):
        np=self.np;d=self.m['hog'](self.ramp)
        for changed in [3*self.ramp+11,30-self.ramp,1e200*self.ramp]:
            np.testing.assert_allclose(d,self.m['hog'](changed),atol=1e-12)
    def test_normalization_clipping(self):
        np=self.np;np.testing.assert_allclose(self.m['l2_hys'](np.array([1.,0.])),[1,0])
    def test_invalid_shape_and_finite_values(self):
        for a in [self.np.ones((15,16)),self.np.ones((17,16)),self.np.full((16,16),self.np.nan)]:
            with self.assertRaises(ValueError):self.m['hog'](a)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
