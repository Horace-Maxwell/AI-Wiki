from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'cutmix.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestCutmix(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_clipped_area_and_pixels(self):
        import numpy as np
        n=self.ns;a=np.ones((4,4,3));b=np.zeros_like(a);out,q,lam,box=n['cutmix'](a,b,[1,0],[0,1],(-1,-1,2,2))
        self.assertEqual(box,(0,0,2,2));self.assertEqual(lam,.75);np.testing.assert_array_equal(q,[.75,.25])
        self.assertEqual(np.count_nonzero(out!=a),12);np.testing.assert_array_equal(a,np.ones_like(a));np.testing.assert_array_equal(out[2:],a[2:])
    def test_empty_full_and_same_pixels(self):
        import numpy as np
        n=self.ns;a=np.ones((4,4,1));b=np.zeros_like(a)
        for box in [(5,5,9,9),(2,2,2,3)]:self.assertEqual(n['cutmix'](a,b,[1,0],[0,1],box)[2],1)
        out,q,lam,_=n['cutmix'](a,b,[1,0],[0,1],(-9,-9,9,9));self.assertEqual(lam,0);np.testing.assert_array_equal(out,b);np.testing.assert_array_equal(q,[0,1])
        same,q,_,_=n['cutmix'](a,a,[1,0],[0,1],(-1,-1,2,2));np.testing.assert_array_equal(same,a);np.testing.assert_array_equal(q,[.75,.25])
    def test_loss_identity_and_invalid_boxes(self):
        import numpy as np
        n=self.ns;ce=n['cross_entropy'];self.assertAlmostEqual(ce([2,-1],[.75,.25]),.75*ce([2,-1],[1,0])+.25*ce([2,-1],[0,1]));self.assertAlmostEqual(ce([2,-1],[.75,.25]),.798587352,places=9)
        a=np.ones((4,4,1))
        for box in [(2,0,1,3),(0,0,2.5,3),(0,0,100,3)]:
            with self.assertRaises(ValueError):n['cutmix'](a,a,[1,0],[0,1],box)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
