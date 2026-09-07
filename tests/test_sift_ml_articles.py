from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'sift.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]


class SIFTTests(unittest.TestCase):
    def setUp(self):
        import numpy as np
        self.np=np;self.m={'__name__':'example'};exec(program(),self.m)
        self.ramp=np.tile(np.arange(18.),(18,1))
    def test_descriptor_against_separable_ramp_reference(self):
        np=self.np;x=np.arange(16.);weight=np.exp(-(x-7.5)**2/128)
        sums=np.array([np.sum(weight*np.maximum(1-np.abs((x+.5)/4-.5-j),0)) for j in range(4)])
        hist=np.zeros((4,4,8));hist[:,:,0]=np.outer(sums,sums);v=hist.ravel();v/=np.linalg.norm(v);v=np.minimum(v,.2);v/=np.linalg.norm(v)
        np.testing.assert_allclose(self.m['sift_descriptor'](self.ramp),v,atol=1e-12)
    def test_gain_offset_large_gain_and_zero(self):
        np=self.np;d=self.m['sift_descriptor'](self.ramp)
        np.testing.assert_allclose(d,self.m['sift_descriptor'](3*self.ramp+10),atol=1e-12)
        np.testing.assert_allclose(d,self.m['sift_descriptor'](1e200*self.ramp),atol=1e-12)
        self.assertEqual(np.linalg.norm(self.m['sift_descriptor'](np.ones((18,18)))),0)
    def test_signed_orientation_and_missing_canonicalization(self):
        np=self.np;d=self.m['sift_descriptor'](self.ramp).reshape(4,4,8);reverse=self.m['sift_descriptor'](-self.ramp).reshape(4,4,8)
        np.testing.assert_allclose(d[:,:,0],reverse[:,:,4],atol=1e-12)
        self.assertFalse(np.allclose(d,reverse))
        self.assertFalse(np.allclose(d.ravel(),self.m['sift_descriptor'](np.rot90(self.ramp))))
    def test_final_normalization_can_exceed_clip(self):
        np=self.np;v=self.m['normalise'](np.minimum(self.m['normalise'](np.array([1.,0.])),.2))
        np.testing.assert_allclose(v,[1,0]);self.assertGreater(v.max(),.2)
    def test_bad_patch(self):
        with self.assertRaises(ValueError):self.m['sift_descriptor'](self.np.ones((16,16)))

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
