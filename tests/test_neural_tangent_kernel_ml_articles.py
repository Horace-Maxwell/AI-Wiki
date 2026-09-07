from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'neural-tangent-kernel.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestNeuralTangentKernel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_jacobian_by_finite_differences_and_psd(self):
        import numpy as np
        n=self.ns;t,x,y=n['initial']();f,j=n['value_jacobian'](t,x);columns=[]
        for i in range(6):
            d=np.eye(6)[i]*1e-6;columns.append((n['value_jacobian'](t+d,x)[0]-n['value_jacobian'](t-d,x)[0])/2e-6)
        np.testing.assert_allclose(j,np.column_stack(columns),atol=1e-9)
        v=np.array([1.,-2.,.3]);self.assertAlmostEqual(v@(j@j.T)@v,np.linalg.norm(j.T@v)**2)
    def test_linearized_kernel_and_spectral_solution(self):
        import numpy as np
        n=self.ns;linear,pred,actual,k,kt,trace=n['train']();np.testing.assert_allclose(linear,pred,atol=1e-14)
        t,x,y=n['initial']();f0=n['value_jacobian'](t,x)[0];values,vectors=np.linalg.eigh(k)
        exact=y+vectors@((1-.2*values/3)**20*(vectors.T@(f0-y)));np.testing.assert_allclose(pred,exact,atol=1e-14)
        self.assertLess(.2,6/values.max());self.assertGreater(np.linalg.norm(kt-k)/np.linalg.norm(k),.3)
    def test_null_mode_and_zero_steps(self):
        import numpy as np
        n=self.ns;t,_,_=n['initial']();f,j=n['value_jacobian'](t,np.array([0.,0.]));k=j@j.T;v=np.array([1.,-1.]);np.testing.assert_allclose(k@v,0,atol=1e-15)
        np.testing.assert_allclose((np.eye(2)-.1*k/2)@v,v,atol=1e-15)
        a,b,c,k,kt,trace=n['train'](0);np.testing.assert_array_equal(a,b);np.testing.assert_array_equal(b,c);self.assertEqual(trace,[])
        with self.assertRaises(ValueError):n['value_jacobian']([1,2],[0])

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
