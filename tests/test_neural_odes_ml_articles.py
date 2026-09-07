from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'neural-odes.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestNeuralOdes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_exact_solution_and_convergence(self):
        import numpy as np
        n=self.ns;ref=n['exact'](2.);np.testing.assert_allclose(ref,[1.829479230,.949775103],atol=5e-10);errors=[np.max(np.abs(n['solve'](2.,k)-ref)) for k in (4,8,16)];self.assertGreater(errors[0]/errors[1],10);self.assertGreater(errors[1]/errors[2],10)
        np.testing.assert_allclose(n['solve'](0.,4),[.4,np.tanh(.4)],atol=1e-14)
    def test_discrete_sensitivity_and_reverse_failure(self):
        import numpy as np
        n=self.ns
        for method in ('rk4','euler'):
            for k in (4,16):self.assertAlmostEqual(n['solve'](.7,k,method=method)[1],(n['solve'](.700001,k,method=method)[0]-n['solve'](.699999,k,method=method)[0])/2e-6,places=8)
        terminal=n['solve'](2.,4,method='euler')[0];self.assertAlmostEqual(n['reverse_euler'](2.,4,terminal),.227375176,places=8)
    def test_training_and_zero_state(self):
        import numpy as np
        n=self.ns;t=0.
        for _ in range(150):h,s=n['solve'](t,16);t-=.2*(h-2)*s
        self.assertLess(abs(n['solve'](t,16)[0]-2),1e-8);self.assertLess(abs(t-np.log(np.sinh(2)/np.sinh(.4))),2e-6);np.testing.assert_allclose(n['solve'](2.,8,initial=0),[0,0])

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
