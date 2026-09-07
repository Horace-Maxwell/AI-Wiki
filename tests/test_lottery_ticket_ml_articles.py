from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'lottery-ticket.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestLotteryTicket(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_mask_counts_ties_and_exact_reset(self):
        import numpy as np
        n=self.ns;mask=n['magnitude_mask'](np.ones(13));np.testing.assert_array_equal(np.flatnonzero(mask[:8]),[0,1,2,3]);self.assertEqual(mask.sum(),9);self.assertTrue(mask[8:].all())
        initial=n['initial']();copy=initial.copy();reset=n['train'](initial,mask,steps=0);np.testing.assert_array_equal(reset,initial*mask);np.testing.assert_array_equal(initial,copy)
        trained=n['train'](initial,mask,steps=5);np.testing.assert_array_equal(trained[~mask],0)
    def test_first_update_against_loss_finite_difference(self):
        import numpy as np
        n=self.ns;t=n['initial']();mask=np.ones(13,dtype=bool);x=np.linspace(-1,1,16);y=x*x
        def value(p):return np.mean((n['forward'](p,x)[0]-y)**2)/2
        grad=[]
        for i in range(13):
            d=np.eye(13)[i]*1e-6;grad.append((value(t+d)-value(t-d))/2e-6)
        np.testing.assert_allclose(n['train'](t,mask,steps=1),t-.1*np.array(grad),atol=1e-10)
    def test_declared_experiment_and_no_regrowth(self):
        import numpy as np
        n=self.ns;t,dense,mask,variants=n['experiment']();np.testing.assert_array_equal(np.flatnonzero(mask[:8]),[0,3,4,7])
        for key in ('reset ticket','fresh initialization'):np.testing.assert_array_equal(variants[key][~mask],0)
        self.assertAlmostEqual(n['diagnostic_mse'](dense),.003236354,places=9);self.assertAlmostEqual(n['diagnostic_mse'](variants['reset ticket']),.001171416,places=9)
        self.assertGreater(np.linalg.norm(t*mask-dense*mask),3)
        with self.assertRaises(ValueError):n['magnitude_mask'](dense,9)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
