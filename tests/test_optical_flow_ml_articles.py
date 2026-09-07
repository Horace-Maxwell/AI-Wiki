from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'optical-flow.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]


class OpticalFlowTests(unittest.TestCase):
    def setUp(self):
        import numpy as np
        self.np=np;self.m={'__name__':'example'};exec(program(),self.m)
    def test_exact_linearized_reference(self):
        np=self.np;y,x=np.mgrid[-2:3,-2:3].astype(float);flow,e=self.m['local_flow_step'](2*x,2*y,-.4*x+.2*y)
        np.testing.assert_allclose(flow,[.2,-.1],atol=1e-12);np.testing.assert_allclose(e,[200,200])
    def test_random_full_rank_against_known_motion(self):
        np=self.np;rng=np.random.default_rng(42)
        for _ in range(20):
            ix,iy=rng.normal(size=(2,4,5));v=rng.normal(size=2);flow,_=self.m['local_flow_step'](ix,iy,-ix*v[0]-iy*v[1])
            np.testing.assert_allclose(flow,v,atol=1e-12)
    def test_aperture_flat_and_weak_cases(self):
        np=self.np;one=np.ones((5,5));zero=np.zeros((5,5))
        self.assertIsNone(self.m['local_flow_step'](one,zero,one)[0])
        self.assertIsNone(self.m['local_flow_step'](zero,zero,zero)[0])
        y,x=np.mgrid[-2:3,-2:3].astype(float)
        self.assertIsNone(self.m['local_flow_step'](1e-5*x,1e-5*y,zero)[0])
    def test_no_change_with_texture_gives_zero(self):
        np=self.np;y,x=np.mgrid[-2:3,-2:3].astype(float)
        np.testing.assert_allclose(self.m['local_flow_step'](x,y,np.zeros_like(x))[0],[0,0],atol=1e-12)
    def test_invalid_fields_and_thresholds(self):
        np=self.np
        with self.assertRaises(ValueError):self.m['local_flow_step'](np.ones((2,2)),np.ones((2,3)),np.ones((2,2)))
        with self.assertRaises(ValueError):self.m['local_flow_step'](np.ones((2,2)),np.ones((2,2)),np.ones((2,2)),max_condition=.5)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
