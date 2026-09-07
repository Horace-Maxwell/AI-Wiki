from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'energy-based-networks.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestEnergyBasedNetworks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_nine_parameter_finite_differences(self):
        import numpy as np
        n=self.ns;t=n['initial']();loss,g,p=n['loss_grad'](t)
        for k in range(9):
            d=np.eye(9)[k]*1e-6;self.assertAlmostEqual(g[k],(n['loss_grad'](t+d)[0]-n['loss_grad'](t-d)[0])/2e-6,places=8)
    def test_uniform_and_constant_shift(self):
        import numpy as np
        n=self.ns;t=np.zeros(9);loss,g,p=n['loss_grad'](t);np.testing.assert_allclose(p,.25);self.assertAlmostEqual(loss,np.log(4));t=n['initial']();loss,g,p=n['loss_grad'](t);t[-1]-=100;nl,ng,np_=n['loss_grad'](t);np.testing.assert_allclose(np_,p,atol=1e-14);self.assertAlmostEqual(nl,loss,places=12);self.assertAlmostEqual(g[-1],0,places=14)
    def test_training_entropy_certificate(self):
        import numpy as np
        n=self.ns;t,start,(end,g,p)=n['train']();q=n['TARGET'];np.testing.assert_allclose(p,q,atol=1e-7);self.assertLess(end,start);self.assertAlmostEqual(end,-q@np.log(q),places=10);self.assertGreaterEqual(end+1e-14,-q@np.log(q));self.assertAlmostEqual(end-(-q@np.log(q)),q@np.log(q/p),places=12)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
