from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'pseudo-labeling.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestPseudoLabeling(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)

    def test_frozen_gradient_and_descent(self):
        import numpy as np
        n=self.ns;w=n['initial']();q,mask,p=n['pseudo_targets'](w,.8);loss,g=n['objective'](w,q,mask)
        for i in range(3):
            a=w.copy();b=w.copy();a[i]+=1e-6;b[i]-=1e-6;self.assertAlmostEqual((n['objective'](a,q,mask)[0]-n['objective'](b,q,mask)[0])/2e-6,g[i],places=7)
        self.assertLess(n['objective'](w-.05*g,q,mask)[0],loss)
    def test_thresholds_full_denominator_and_empty_mask(self):
        import numpy as np
        n=self.ns;w=n['initial']();truth=n['WEAK'][:,0]>0
        for threshold,count in ((.8,6),(.9,2),(.95,1),(.99,0)):self.assertEqual(int(n['pseudo_targets'](w,threshold)[1].sum()),count)
        q,mask,p=n['pseudo_targets'](w,.8);self.assertEqual(np.mean(q==truth),2/3);q,mask,p=n['pseudo_targets'](w,.95);empty=np.zeros(6,dtype=bool);base,g0=n['objective'](w,q,empty);total,g=n['objective'](w,q,mask);u=n['STRONG']@w;literal=np.sum(mask*(np.logaddexp(0,u)-q*u))/6;self.assertAlmostEqual(total-base,literal)
        expected=n['LABELED'].T@(n['sigmoid'](n['LABELED']@w)-n['LABELS'])/2;np.testing.assert_allclose(g0,expected)
    def test_confirmation_bias_and_view_semantics(self):
        import numpy as np
        n=self.ns;w=n['initial']();x=n['WEAK'][4];p=n['sigmoid'](x@w);self.assertLess(x[0],0);self.assertGreater(p,.8);nextw=w-.1*(p-1)*x;self.assertGreater(n['sigmoid'](x@nextw),p);np.testing.assert_array_equal(n['WEAK'][:,0],n['STRONG'][:,0]);np.testing.assert_array_equal(n['WEAK'][:,1],-n['STRONG'][:,1])
        with self.assertRaises(ValueError):n['pseudo_targets'](w,1.1)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
