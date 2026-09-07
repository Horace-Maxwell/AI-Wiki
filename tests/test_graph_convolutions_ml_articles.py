from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'graph-convolutions.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestGraphConvolutions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_normalization_and_literal_outputs(self):
        import numpy as np
        n=self.ns;a=n['example_adjacency']();s,d=n['normalized_adjacency'](a)
        np.testing.assert_allclose(s,s.T);np.testing.assert_allclose(s@np.sqrt(d),np.sqrt(d));self.assertFalse(np.allclose(s.sum(axis=1),1))
        h=np.array([[1,0],[0,1],[1,1],[2,-1]]);w=np.array([[1,-.5],[-.5,1]])
        out=n['gcn'](a,h,w);np.testing.assert_allclose(out[0],[.5-.5/np.sqrt(6),-.25+1/np.sqrt(6)]);np.testing.assert_allclose(out[3],[2.5,0])
    def test_permutation_and_independent_edge_loop(self):
        import numpy as np
        n=self.ns;a=n['example_adjacency']();s,d=n['normalized_adjacency'](a);h=np.arange(8.).reshape(4,2);w=np.eye(2);expected=np.zeros_like(h)
        for i in range(4):
            for j in range(4):expected[i]+=(a[i,j]+int(i==j))*h[j]/np.sqrt(d[i]*d[j])
        np.testing.assert_allclose(n['gcn'](a,h,w),expected);p=[2,0,3,1];np.testing.assert_allclose(n['gcn'](a[np.ix_(p,p)],h[p],w),expected[p])
    def test_limit_and_input_contract(self):
        import numpy as np
        n=self.ns;h,d=n['smooth']();np.testing.assert_allclose(h,[2/7,np.sqrt(6)/7,2/7,2],atol=1e-10);np.testing.assert_allclose((h/np.sqrt(d))[:3],np.sqrt(2)/7,atol=1e-10)
        for a in (np.eye(2),np.array([[0,1],[0,0]]),np.array([[0,-1],[-1,0]])):
            with self.assertRaises(ValueError):n['normalized_adjacency'](a)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
