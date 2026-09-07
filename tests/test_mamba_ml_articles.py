from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'mamba.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestMamba(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_prefix_matches_sequential_with_uneven_lengths(self):
        import numpy as np
        n=self.ns
        for length in (1,3,5,8):
            u=np.linspace(-1,1,length);initial=np.array([.3,-.2]);_,states,(a,b,c)=n['selective_scan'](u,initial);tree,calls=n['prefix_states'](a,b,initial)
            np.testing.assert_allclose(tree,states,atol=1e-14);size=1<<(length-1).bit_length();self.assertEqual(calls,2*(size-1)+length)
    def test_associative_but_ordered_maps(self):
        import numpy as np
        n=self.ns;f=(np.array([.5,.25]),np.array([1.,2.]));g=(np.array([.2,.4]),np.array([3.,1.]));h=(np.array([.7,.6]),np.array([-.5,.3]))
        left=n['compose'](n['compose'](f,g),h);right=n['compose'](f,n['compose'](g,h))
        for a,b in zip(left,right):np.testing.assert_allclose(a,b,atol=1e-15)
        self.assertFalse(np.allclose(n['compose'](f,g)[1],n['compose'](g,f)[1]))
    def test_retention_and_nonadditivity(self):
        import numpy as np
        n=self.ns;_,states,_=n['selective_scan']([0,0,0],[1,-1]);np.testing.assert_allclose(states,[[.5,-.25],[.25,-.0625],[.125,-.015625]],atol=1e-15)
        a=np.array([1.,0,0,0]);b=np.array([0.,1,0,0]);difference=n['selective_scan'](a+b)[0]-n['selective_scan'](a)[0]-n['selective_scan'](b)[0]
        self.assertAlmostEqual(difference[1],-.317688511,places=9);self.assertGreater(np.linalg.norm(difference),.3)
        with self.assertRaises(ValueError):n['coefficients']([11])

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
