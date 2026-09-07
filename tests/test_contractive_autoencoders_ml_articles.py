from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'contractive-autoencoders.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestContractiveAutoencoders(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_eleven_parameter_gradient_includes_tying(self):
        import numpy as np
        n=self.ns;t=n['initial']();loss,g,r,j=n['objective'](t,.7)
        for k in range(11):
            d=np.eye(11)[k]*1e-6;self.assertAlmostEqual(g[k],(n['objective'](t+d,.7)[0]-n['objective'](t-d,.7)[0])/2e-6,places=8)
    def test_input_jacobian_independent_difference(self):
        import numpy as np
        n=self.ns;t=n['initial']();w=t[:6].reshape(2,3);total=0
        for x in n['X']:
            h=n['encode'](x,t);j=(h*(1-h))[:,None]*w.T;numeric=np.column_stack([(n['encode'](x+1e-5*np.eye(2)[k],t)-n['encode'](x-1e-5*np.eye(2)[k],t))/2e-5 for k in range(2)]);np.testing.assert_allclose(j,numeric,atol=1e-10);total+=np.sum(j*j)/4
        self.assertAlmostEqual(n['objective'](t)[3],total,places=14)
    def test_tradeoff_and_constant_stationary_point(self):
        import numpy as np
        n=self.ns;t0,a=n['train'](0.);t1,b=n['train'](1.);self.assertLess(b[3],a[3]/2);self.assertGreater(b[2],a[2]);loss,g,r,j=n['objective'](np.zeros(11),1.);self.assertEqual(loss,1);self.assertEqual(j,0);np.testing.assert_allclose(g,0,atol=1e-15)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
