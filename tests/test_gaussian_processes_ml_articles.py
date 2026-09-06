from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'gaussian-processes.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class GaussianProcessTests(unittest.TestCase):
    def setUp(self):
        self.ns={'__name__':'test'};exec(program(),self.ns)
        from math import sqrt,log
        self.length=sqrt(1/(2*log(2)))
    def test_two_point_analytic_prediction(self):
        import numpy as np
        m,v,o=self.ns['gp_predict']([0,1],[1,-1],[0,1],length=self.length)
        np.testing.assert_allclose(m,[2/3,-2/3],atol=1e-12,rtol=0)
        np.testing.assert_allclose(v,[4/21]*2,atol=1e-12,rtol=0)
        np.testing.assert_allclose(o,[37/84]*2,atol=1e-12,rtol=0)
    def test_interpolation_invariance_and_singularity(self):
        import numpy as np
        fn=self.ns['gp_predict'];a=fn([0,1],[1,-1],[0,.5,1],length=self.length)
        for b in [fn([1,0],[-1,1],[0,.5,1],length=self.length),fn([0,100],[1,-1],[0,50,100],length=100*self.length)]:
            for u,v in zip(a,b):np.testing.assert_allclose(u,v,atol=1e-12,rtol=0)
        m,v,_=fn([0,1],[1,-1],[0,1],length=self.length,noise_variance=0)
        np.testing.assert_allclose(m,[1,-1],atol=1e-12,rtol=0);self.assertLess(max(v),1e-12)
        with self.assertRaises(np.linalg.LinAlgError):fn([0,0],[1,1],[0],noise_variance=0)
        _,v,o=fn([0,0],[1,1],[0],noise_variance=0,jitter=.001)
        self.assertGreater(v[0],0);np.testing.assert_equal(v,o)
    def test_invalid_contracts(self):
        fn=self.ns['gp_predict']
        for x,y,t in [([],[],[0]),([0],[1,2],[0]),([0],[1],[]),([False],[1],[0]),([float('nan')],[1],[0]),([[0]],[1],[0])]:
            with self.assertRaises(ValueError):fn(x,y,t)
        for kwargs in [dict(length=0),dict(signal_variance=0),dict(noise_variance=-1),dict(jitter=.1),dict(length=True)]:
            with self.assertRaises(ValueError):fn([0],[1],[0],**kwargs)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
