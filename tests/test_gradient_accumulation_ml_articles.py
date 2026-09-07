from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'gradient-accumulation.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestGradientAccumulation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_finite_difference_full_objective(self):
        import numpy as np
        n=self.ns;x,y,a,t=n['data']();value,g=n['full'](x,y,a,t);self.assertAlmostEqual(value,2.539)
        numerical=[]
        for i in range(2):
            d=np.eye(2)[i]*1e-6;numerical.append((n['full'](x,y,a,t+d)[0]-n['full'](x,y,a,t-d)[0])/2e-6)
        np.testing.assert_allclose(g,numerical,rtol=1e-8,atol=1e-8)
        np.testing.assert_allclose(g,[-193/75,-11/6],atol=1e-14)
    def test_partitions_and_wrong_average(self):
        import numpy as np
        n=self.ns;x,y,a,t=n['data']();ref=n['full'](x,y,a,t)[1]
        for sizes in ([6],[1,2,3],[2,1,3],[1]*6):np.testing.assert_allclose(n['accumulate'](x,y,a,t,sizes)[0],ref,atol=1e-14)
        actual,wrong=n['accumulate'](x,y,a,t,[1,2,3]);self.assertGreater(np.linalg.norm(actual-wrong),2)
        np.testing.assert_allclose(t-.1*actual,[209/375,-1/60],atol=1e-14)
        np.testing.assert_array_equal(t,[.3,-.2])
    def test_zero_mass_bounds_and_batch_statistics(self):
        import numpy as np
        n=self.ns;x,y,a,t=n['data']()
        with self.assertRaises(ValueError):n['full'](x,y,np.zeros(6),t)
        with self.assertRaises(ValueError):n['accumulate'](x,y,a,t,[2,2])
        with self.assertRaises(ValueError):n['full'](x,y,-a,t)
        whole=n['normalize']([0,2,4,6]);split=np.r_[n['normalize']([0,2]),n['normalize']([4,6])]
        self.assertFalse(np.allclose(whole,split));np.testing.assert_allclose(whole,np.array([-3,-1,1,3])/np.sqrt(6))

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
