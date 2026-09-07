from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'infonce.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestInfonce(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_scores_temperature_and_shift(self):
        import numpy as np
        n=self.ns;s=np.array([2.,0,-1]);loss,g,p=n['loss_gradient'](s,.5)
        for k in range(3):
            d=np.eye(3)[k]*1e-6;self.assertAlmostEqual(g[k],(n['loss_gradient'](s+d,.5)[0]-n['loss_gradient'](s-d,.5)[0])/2e-6,places=8)
        self.assertAlmostEqual(g.sum(),0,places=14);np.testing.assert_allclose(n['loss_gradient'](s+100,.5)[2],p,atol=1e-14)
    def test_uniform_singleton_and_exact_two_candidates(self):
        import math,numpy as np
        n=self.ns;self.assertAlmostEqual(n['loss_gradient'](np.zeros(4))[0],math.log(4));loss,g,p=n['loss_gradient']([3.]);self.assertEqual(loss,0);np.testing.assert_allclose(g,0);self.assertAlmostEqual(n['exact_binary_bound'](2)[0],math.log(2)/2)
    def test_bound_enumeration_and_cap(self):
        import itertools,math
        n=self.ns
        for k in (1,2,4,6):
            direct=sum(math.log(1+sum(bits)) for bits in itertools.product([0,1],repeat=k-1))/(2**(k-1));loss,bound=n['exact_binary_bound'](k);self.assertAlmostEqual(loss,direct);self.assertLessEqual(bound,math.log(2)+1e-14);self.assertLessEqual(bound,math.log(k)+1e-14)
        bounds=[n['exact_binary_bound'](k)[1] for k in (2,4,16,64)];self.assertTrue(all(a<b for a,b in zip(bounds,bounds[1:])))

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
