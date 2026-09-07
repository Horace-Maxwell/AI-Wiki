from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'capsule-networks.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestCapsuleNetworks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_squash_and_first_round_literal(self):
        import numpy as np
        n=self.ns;np.testing.assert_allclose(n['squash']([[0.,0],[3,4]]),[[0,0],[15/26,20/26]]);v,c,_=n['route'](n['example'](),1);np.testing.assert_allclose(c,.5);np.testing.assert_allclose(np.linalg.norm(v,axis=1),[1.35**2/(1+1.35**2),.05**2/(1+.05**2)])
    def test_routing_symmetries_and_axis(self):
        import numpy as np
        n=self.ns;u=n['example']();v,c,_=n['route'](u);np.testing.assert_allclose(c.sum(axis=1),1);self.assertFalse(np.allclose(c.sum(axis=0),1));vp,cp,_=n['route'](u[[2,0,1]]);np.testing.assert_allclose(vp,v);np.testing.assert_allclose(cp,c[[2,0,1]]);vp,cp,_=n['route'](u[:,[1,0]]);np.testing.assert_allclose(vp,v[[1,0]]);np.testing.assert_allclose(cp,c[:,[1,0]])
    def test_zero_votes_margin_and_bounds(self):
        import numpy as np
        n=self.ns;v,c,_=n['route'](np.zeros((3,2,2)));np.testing.assert_allclose(v,0);np.testing.assert_allclose(c,.5);self.assertAlmostEqual(n['margin_loss'](v,0),.81)
        for rounds in (1,3,8):self.assertTrue(np.all(np.linalg.norm(n['route'](n['example'](),rounds)[0],axis=1)<1))
        self.assertLess(n['margin_loss'](n['route'](n['example'](),3)[0],0),n['margin_loss'](n['route'](n['example'](),1)[0],0))

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
