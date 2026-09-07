from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'adamw.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class AdamWChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)

    def test_literal_moment_contamination(self):
        import numpy as np
        f=self.ns['update'];a=f(self.ns['initial'](),[0,0]);b=f(self.ns['initial'](),[0,0],decoupled=False)
        np.testing.assert_allclose(a[0],[1.96,-.98]);np.testing.assert_array_equal(a[1],0);np.testing.assert_array_equal(a[2],0)
        np.testing.assert_allclose(b[0],[1.92,-14/15]);np.testing.assert_allclose(b[1],[.2,-.1]);np.testing.assert_allclose(b[2],[.08,.02])
        np.testing.assert_array_equal(f(a,[0,0],decay=0)[0],a[0]);self.assertFalse(np.array_equal(f(b,[0,0],decay=0,decoupled=False)[0],b[0]))
    def test_mask_product_and_zero_decay_identity(self):
        import numpy as np
        f=self.ns['update'];a=self.ns['initial']()
        for rate in (.1,.2,.05):a=f(a,[0,0],rate=rate,mask=[1,0])
        np.testing.assert_allclose(a[0],[2*.98*.96*.99,-1])
        a=self.ns['initial']();b=self.ns['initial']()
        for g in ([1,-2],[0,3],[-1,0]):
            a=f(a,g,decay=0);b=f(b,g,decay=0,decoupled=False)
            for x,y in zip(a,b):np.testing.assert_array_equal(x,y)
    def test_update_order_and_contract(self):
        import numpy as np
        f=self.ns['update'];state=(np.array([2.]),np.zeros(1),np.zeros(1),0)
        right=f(state,[.3])[0][0];wrong=(2-.1*.75)*.98;self.assertAlmostEqual(right,1.885);self.assertAlmostEqual(wrong-right,.1**2*.2*.75)
        zero=f(state,[1.],rate=0);np.testing.assert_array_equal(zero[0],state[0]);self.assertGreater(zero[1][0],0)
        for mask in ([2],[],[float('nan')]):
            with self.assertRaises(ValueError):f(state,[1],mask=mask)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
