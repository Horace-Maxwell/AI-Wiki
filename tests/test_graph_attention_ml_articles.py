from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'graph-attention.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestGraphAttention(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_mask_literal_output_and_isolated_node(self):
        import numpy as np
        n=self.ns;args=n['example']();out,a=n['gat'](*args);mask=(args[0]>0)|np.eye(4,dtype=bool)
        np.testing.assert_allclose(a.sum(axis=1),1);self.assertTrue(np.all(a[~mask]==0));p=1/(1+np.exp(-1.25));np.testing.assert_allclose(a[0],[p,1-p,0,0]);np.testing.assert_allclose(out[0],[1.5*p-.5,1-.5*p]);np.testing.assert_allclose(out[3],[2.5,0])
    def test_permutation_and_binary_contract(self):
        import numpy as np
        n=self.ns;a,h,w,l,r=n['example']();out,weights=n['gat'](a,h,w,l,r);p=[2,0,3,1];new,nw=n['gat'](a[np.ix_(p,p)],h[p],w,l,r);np.testing.assert_allclose(new,out[p]);np.testing.assert_allclose(nw,weights[np.ix_(p,p)])
        a[0,1]=.5
        with self.assertRaises(ValueError):n['gat'](a,h,w,l,r)
    def test_static_ranking_and_dynamic_counterexample(self):
        import numpy as np
        n=self.ns;c0,d0=n['score_comparison'](-1,[-1,1]);c1,d1=n['score_comparison'](1,[-1,1]);np.testing.assert_allclose(c0,[-.4,0]);np.testing.assert_allclose(c1,[0,2]);np.testing.assert_allclose(d0,[-.4,-2]);np.testing.assert_allclose(d1,[.4,2]);self.assertEqual(np.argmax(c0),np.argmax(c1));self.assertNotEqual(np.argmax(d0),np.argmax(d1))
        for query in (-10,-.5,0,.5,10):self.assertTrue(np.all(np.diff(n['score_comparison'](query,[-2,-1,0,1,2])[0])>0))

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
