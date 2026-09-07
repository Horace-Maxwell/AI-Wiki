from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'representation-learning.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestRepresentationLearning(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_covariance_and_objective_tradeoff(self):
        import numpy as np
        n=self.ns;x,y=n['data']();np.testing.assert_allclose(x.T@x/4,np.diag([9,1]));np.testing.assert_allclose(x.T@y,[0,4]);np.testing.assert_allclose(n['pca_direction'](x),[1,0]);self.assertAlmostEqual(n['reconstruction_error'](x,np.array([1.,0])),1);self.assertAlmostEqual(n['reconstruction_error'](x,np.array([0.,1])),9)
    def test_label_information_and_probe(self):
        import numpy as np
        n=self.ns;x,y=n['data']()
        for w,expected in [(np.array([1.,0]),.5),(np.array([0.,1]),1.)]:self.assertEqual(n['accuracy'](x,y,w,n['probe'](x,y,w)),expected)
        for value in (-3,3):self.assertEqual(y[x[:,0]==value].sum(),0)
    def test_spurious_shift_and_target_choice(self):
        import numpy as np
        n=self.ns;x,y=n['data']();train=np.array([[-3.,-1],[-3,-1],[3,1],[3,1]]);w=np.array([3.,1])/np.sqrt(10);coef=n['probe'](train,train[:,1],w);self.assertEqual(n['accuracy'](train,train[:,1],w,coef),1);self.assertEqual(n['accuracy'](x,y,w,coef),.5)
        label=np.sign(x[:,0]);w=np.array([1.,0]);self.assertEqual(n['accuracy'](x,label,w,n['probe'](x,label,w)),1)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
