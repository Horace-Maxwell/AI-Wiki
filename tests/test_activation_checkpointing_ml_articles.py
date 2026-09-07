from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'activation-checkpointing.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestActivationCheckpointing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_full_and_checkpoint_all_gradients(self):
        import numpy as np
        n=self.ns
        for depth in (1,7,16):
            w=np.linspace(.7,1,depth);b=np.linspace(-.03,.02,depth);ref=n['evaluate'](w,b)
            for block in sorted(set((1,min(4,depth),depth))):
                got=n['evaluate'](w,b,block=block)
                for i in range(4):np.testing.assert_allclose(got[i],ref[i],atol=1e-14)
                self.assertEqual(got[4],2*depth)
    def test_independent_finite_differences(self):
        import numpy as np
        f=self.ns['evaluate'];w=np.array([.8,.9,1.]);b=np.array([.02,-.01,.03]);out=f(w,b,block=2);eps=1e-6
        for i in range(3):
            d=np.eye(3)[i]*eps
            self.assertAlmostEqual(out[1][i],(f(w+d,b)[0]-f(w-d,b)[0])/(2*eps),places=8)
            self.assertAlmostEqual(out[2][i],(f(w,b+d)[0]-f(w,b-d)[0])/(2*eps),places=8)
        self.assertAlmostEqual(out[3],(f(w,b,h0=.3+eps)[0]-f(w,b,h0=.3-eps)[0])/(2*eps),places=8)
    def test_literal_counts_and_invalid_blocks(self):
        import numpy as np
        f=self.ns['evaluate'];w=np.full(16,.9);b=np.full(16,.02);a=f(w,b);c=f(w,b,block=4)
        self.assertEqual(a[4:],(16,17));self.assertEqual(c[4:],(32,10));self.assertAlmostEqual(c[0],.047575947309,places=12)
        self.assertEqual(f(w,b,block=1)[5],19);self.assertEqual(f(w,b,block=16)[5],19)
        for block in (0,17,1.5):
            with self.assertRaises(ValueError):f(w,b,block=block)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
