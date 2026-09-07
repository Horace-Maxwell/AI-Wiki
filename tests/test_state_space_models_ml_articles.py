from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'state-space-models.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestStateSpaceModels(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_recurrence_convolution_fft_and_impulse(self):
        import numpy as np
        n=self.ns;u=np.array([1.,0,2,-1,0,.5,0,1]);y,_=n['scan'](u);k=n['impulse_kernel'](8)
        np.testing.assert_allclose(k[:4],[.6,.1,-.07,-.131],atol=1e-15);np.testing.assert_allclose(y,np.convolve(u,k)[:8],atol=1e-14);np.testing.assert_allclose(y,n['fft_convolution'](u,k),atol=1e-14)
        late=np.array([0.,0,0,1]);np.testing.assert_allclose(n['fft_convolution'](late,k[:4]),[0,0,0,.6],atol=1e-14)
    def test_saved_state_and_nonzero_initial_response(self):
        import numpy as np
        n=self.ns;u=np.array([1.,0,2,-1,0,.5,0,1]);y,_=n['scan'](u);a,h=n['scan'](u[:4]);b,_=n['scan'](u[4:],h);np.testing.assert_array_equal(np.r_[a,b],y)
        reset,_=n['scan'](u[4:]);self.assertAlmostEqual(np.max(np.abs(reset-y[4:])),.3823)
        initial=np.array([1.,-2.]);actual,_=n['scan'](np.zeros(4),initial);expected=[n['C']@(n['A']**(t+1)*initial) for t in range(4)];np.testing.assert_allclose(actual,expected)
    def test_zoh_zero_limit_and_semigroup(self):
        import numpy as np
        n=self.ns;aa,bb=n['zoh_diagonal']([-1.,0.],[1.,2.],.5);np.testing.assert_allclose(aa,[np.exp(-.5),1]);np.testing.assert_allclose(bb,[1-np.exp(-.5),1])
        a,b=n['zoh_diagonal']([-1.,0.],[1.,2.],.25);np.testing.assert_allclose(a*a,aa,atol=1e-15);np.testing.assert_allclose(a*b+b,bb,atol=1e-15)
        with self.assertRaises(ValueError):n['zoh_diagonal']([-1],[1],0)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
