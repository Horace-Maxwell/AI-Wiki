from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'byol.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestByol(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_online_gradient_with_target_fixed(self):
        import numpy as np
        n=self.ns;t=n['initial']();target=t[:4].reshape(2,2).copy();loss,g=n['objective'](t,target)
        for k in range(8):
            d=np.eye(8)[k]*1e-6;self.assertAlmostEqual(g[k],(n['objective'](t+d,target)[0]-n['objective'](t-d,target)[0])/2e-6,places=8)
    def test_training_and_post_step_ema(self):
        import numpy as np
        n=self.ns;t=n['initial']();target=t[:4].reshape(2,2).copy();start=n['objective'](t,target)[0];old=target.copy();new=t-.05*n['objective'](t,target)[1];expected=.9*old+.1*new[:4].reshape(2,2);self.assertFalse(np.allclose(expected,old))
        for _ in range(100):t-=.05*n['objective'](t,target)[1];target=.9*target+.1*t[:4].reshape(2,2)
        self.assertLess(n['objective'](t,target)[0],start);self.assertLess(n['objective'](t,target)[0],.04);self.assertTrue(np.all((n['X1']@t[:4].reshape(2,2)).var(axis=0)>.1))
    def test_constant_zero_loss_and_target_immutability(self):
        import numpy as np
        n=self.ns;t=n['initial']();target=t[:4].reshape(2,2).copy();saved=target.copy();n['objective'](t,target);np.testing.assert_array_equal(target,saved);unit,_=n['normalize'](np.tile([[1.,0]],(4,1)));self.assertEqual(np.mean(2-2*np.sum(unit*unit,axis=1)),0)
        with self.assertRaises(ValueError):n['normalize'](np.zeros((2,2)))

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
