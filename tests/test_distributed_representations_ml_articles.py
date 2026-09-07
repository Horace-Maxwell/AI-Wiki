from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'distributed-representations.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestDistributedRepresentations(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_rank_coefficients_and_heldout_baseline(self):
        import numpy as np
        n=self.ns;x,y=n['data']();f=np.c_[x,np.ones(8)];train=[0,1,2,4];test=[3,5,6,7];self.assertEqual(np.linalg.matrix_rank(f[train]),4);pred,w=n['fit_predict'](f,y,train);np.testing.assert_allclose(w,[2,-1,.5,0],atol=1e-14);np.testing.assert_allclose(pred,y,atol=1e-14);local,_=n['fit_predict'](np.eye(8),y,train);np.testing.assert_allclose(local[test],0);self.assertAlmostEqual(np.mean((local[test]-y[test])**2),5.25)
    def test_basis_change_preserves_predictions(self):
        import numpy as np
        n=self.ns;x,y=n['data']();r=np.array([[1.,1,0],[0,1,1],[1,0,1]]);pred,w=n['fit_predict'](np.c_[x@r,np.ones(8)],y,[0,1,2,4]);np.testing.assert_allclose(pred,y,atol=1e-13);np.testing.assert_allclose(w[:3],np.linalg.solve(r,[2.,-1,.5]),atol=1e-13)
    def test_interaction_orthogonality_and_feature_repair(self):
        import numpy as np
        n=self.ns;x,y=n['data']();f=np.c_[x,np.ones(8)];target=x[:,0]*x[:,1];np.testing.assert_allclose(f.T@target,0);pred,_=n['fit_predict'](f,target,list(range(8)));self.assertAlmostEqual(np.mean((pred-target)**2),1);fixed,_=n['fit_predict'](np.c_[f,target],target,list(range(8)));np.testing.assert_allclose(fixed,target,atol=1e-14)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
