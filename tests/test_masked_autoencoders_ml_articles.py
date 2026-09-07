from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'masked-autoencoders.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestMaskedAutoencoders(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)

    def test_all_parameter_gradients(self):
        import numpy as np
        n=self.ns;t=n['initial']();loss,g=n['objective'](t)
        for i in range(39):
            p=t.copy();m=t.copy();p[i]+=1e-6;m[i]-=1e-6
            self.assertAlmostEqual((n['objective'](p)[0]-n['objective'](m)[0])/2e-6,g[i],places=7)
        self.assertGreater(np.linalg.norm(g[:18]),0)
    def test_no_leakage_restore_and_masks(self):
        import numpy as np
        n=self.ns;t=n['initial']();x=np.arange(8.).reshape(4,2)/8;changed=x.copy();changed[[0,1,3]]+=100
        np.testing.assert_array_equal(n['predict'](x,[2],t),n['predict'](changed,[2],t));np.testing.assert_allclose(n['predict'](x,[2,0],t),n['predict'](x,[0,2],t))
        for ids in ([],[1,1],[0,1,2,3],[4]):
            with self.assertRaises(ValueError):n['predict'](x,ids,t)
    def test_training_and_visible_output_scope(self):
        import numpy as np
        n=self.ns;t,start,end=n['train']();self.assertGreater(start,.4);self.assertLess(end,.0021);x=np.array([.5,-.6])+np.array([[-.3,.1],[-.1,-.1],[.1,.2],[.3,-.2]]);pred=n['predict'](x,[2],t);self.assertGreater(np.linalg.norm(pred[2]-x[2]),1)
        filled=pred.copy();filled[2]=x[2];np.testing.assert_array_equal(filled[2],x[2]);self.assertLess(np.mean((filled-x)**2),.02)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
