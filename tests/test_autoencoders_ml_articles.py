from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'autoencoders.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestAutoencoders(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_four_parameter_gradient(self):
        import numpy as np
        n=self.ns;x=n['data']();a=np.array([.4,.1]);b=np.array([.2,.3]);loss,ga,gb=n['loss_grad'](x,a,b)
        for k in range(2):
            d=np.eye(2)[k]*1e-6;self.assertAlmostEqual(ga[k],(n['loss_grad'](x,a+d,b)[0]-n['loss_grad'](x,a-d,b)[0])/2e-6,places=8);self.assertAlmostEqual(gb[k],(n['loss_grad'](x,a,b+d)[0]-n['loss_grad'](x,a,b-d)[0])/2e-6,places=8)
    def test_singular_value_certificate_and_training(self):
        import numpy as np
        n=self.ns;x=n['data']();s=np.linalg.svd(x,compute_uv=False);np.testing.assert_allclose(s*s,[20,.16]);a,b,start,end=n['train']();self.assertGreater(end,.16/12);self.assertLess(end-.16/12,2e-6);self.assertLess(end,start);v=np.array([1.,1])/np.sqrt(2);self.assertAlmostEqual(n['loss_grad'](x,v,v)[0],.16/12,places=14)
    def test_latent_scale_and_orthogonal_diagnostic(self):
        import numpy as np
        n=self.ns;x=n['data']();a,b,_,_=n['train']();np.testing.assert_allclose(np.outer(x@a,b),np.outer(x@(10*a),b/10),atol=1e-14);v=np.array([1.,1])/np.sqrt(2);point=np.array([[1.,-1]]);self.assertAlmostEqual(n['loss_grad'](point,v,v)[0],1);self.assertGreater(np.linalg.norm(np.outer(point@a,b)-point)**2,1.99)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
