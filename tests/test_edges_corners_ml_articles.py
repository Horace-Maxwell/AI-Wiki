from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'edges-corners.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]


class EdgesCornersTests(unittest.TestCase):
    def setUp(self):
        import numpy as np
        self.np=np;self.m={'__name__':'example'};exec(program(),self.m)
    def test_flat_edge_corner_eigenvalues_and_response(self):
        np=self.np;a=np.ones((5,5));b=np.zeros((5,5));b[:,2:]=1;c=np.zeros((5,5));c[2:,2:]=1
        for image,eigen,r in [(a,[0,0],0),(b,[0,1.5],-.09),(c,[.75,1.25],.7775)]:
            response,m=self.m['harris'](image)
            np.testing.assert_allclose(np.linalg.eigvalsh(m[2,2]),eigen,atol=1e-12)
            self.assertAlmostEqual(response[2,2],r)
    def test_det_trace_matches_eigenvalue_reference(self):
        np=self.np;r,m=self.m['harris'](np.random.default_rng(5).normal(size=(7,9)))
        eigen=np.linalg.eigvalsh(m)
        np.testing.assert_allclose(r,eigen[:,:,0]*eigen[:,:,1]-.04*eigen.sum(axis=-1)**2,atol=1e-12)
    def test_quarter_rotation_and_intensity_scaling(self):
        np=self.np;a=np.random.default_rng(2).normal(size=(7,7));r,_=self.m['harris'](a)
        np.testing.assert_allclose(self.m['harris'](np.rot90(a))[0],np.rot90(r),atol=1e-12)
        np.testing.assert_allclose(self.m['harris'](3*a+9)[0],81*r,atol=1e-10)
    def test_invalid_input(self):
        with self.assertRaises(ValueError):self.m['harris']([[1]])
        with self.assertRaises(ValueError):self.m['harris'](self.np.ones((5,5)),k=.3)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
