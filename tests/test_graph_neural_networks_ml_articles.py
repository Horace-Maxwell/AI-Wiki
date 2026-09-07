from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'graph-neural-networks.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestGraphNeuralNetworks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_literal_messages_and_isolated_node(self):
        import numpy as np
        n=self.ns;h,e,w=n['example']();out=n['layer'](h,e,w);np.testing.assert_allclose(out,np.tanh([[.3,.7],[1.4,.25],[.1,1.3],[.25,.05]]),atol=1e-15)
        empty=n['layer'](h,[],[]);np.testing.assert_allclose(empty,np.tanh(h@n['S']),atol=1e-15)
    def test_node_and_edge_order_symmetry(self):
        import numpy as np
        n=self.ns;h,e,w=n['example']();out=n['layer'](h,e,w);order=np.array([2,0,3,1]);ph,pe=n['permute'](h,e,order);actual=n['layer'](ph,pe,w)
        np.testing.assert_allclose(actual,out[order],atol=1e-15);np.testing.assert_allclose(actual.sum(axis=0),out.sum(axis=0),atol=1e-15);np.testing.assert_allclose(n['layer'](h,e[::-1],w[::-1]),out,atol=1e-15)
    def test_regular_graph_collision_and_parallel_edges(self):
        import numpy as np
        n=self.ns;a=n['cycle_edges']([list(range(6))]);b=n['cycle_edges']([[0,1,2],[3,4,5]])
        for steps in (1,2,4,8):np.testing.assert_allclose(n['graph_embedding'](a,steps),n['graph_embedding'](b,steps),atol=1e-14)
        h,e,w=n['example']();ordinary=n['layer'](h,e,w);duplicated=n['layer'](h,np.vstack((e,e[0])),np.r_[w,w[0]]);self.assertFalse(np.allclose(ordinary[1],duplicated[1]));np.testing.assert_array_equal(ordinary[[0,2,3]],duplicated[[0,2,3]])
        with self.assertRaises(ValueError):n['layer'](h,[[0,9]],[1])

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
