from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'batch-normalization.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class BatchNormTests(unittest.TestCase):
    def ns(self):
        n={'__name__':'test'};exec(program(),n);return n
    def test_literal_forward_state_and_eval(self):
        n=self.ns();np=n['np'];f=n['batchnorm'];x=np.array([[1,2],[2,4],[3,6.]])
        gamma=[2,np.sqrt(3)];beta=[1,-1];old_mean=np.zeros(2);old_var=np.ones(2)
        y,m,v=f(x,gamma,beta,old_mean,old_var,eps=1/3,momentum=.5)
        np.testing.assert_allclose(y,[[-1,-3],[1,-1],[3,1]],atol=1e-14);np.testing.assert_allclose(m,[1,2]);np.testing.assert_allclose(v,[1,2.5])
        z,m2,v2=f(x,gamma,beta,m,v,training=False,eps=1/3)
        np.testing.assert_allclose(z[0],[1,-1]);np.testing.assert_array_equal(m,m2);np.testing.assert_array_equal(v,v2)
        np.testing.assert_array_equal(old_mean,[0,0]);np.testing.assert_array_equal(old_var,[1,1]);self.assertFalse(np.shares_memory(m,m2))
    def test_full_jacobian_and_shift(self):
        n=self.ns();np=n['np'];f=n['batchnorm'];x=np.array([[1,2],[2,4],[3,6.]])
        args=([2,np.sqrt(3)],[1,-1],[0,0],[1,1]);J=n['training_jacobians'](x,args[0],1/3);e=1e-5
        for c in range(2):
            for j in range(3):
                plus=x.copy();minus=x.copy();plus[j,c]+=e;minus[j,c]-=e
                diff=(f(plus,*args,eps=1/3)[0][:,c]-f(minus,*args,eps=1/3)[0][:,c])/(2*e)
                np.testing.assert_allclose(diff,J[c,:,j],atol=1e-9)
            np.testing.assert_allclose(J[c].sum(axis=1),0,atol=1e-14)
        np.testing.assert_allclose(f(x+7,*args,eps=1/3)[0],f(x,*args,eps=1/3)[0],atol=1e-14)
    def test_constants_singletons_and_contract(self):
        n=self.ns();np=n['np'];f=n['batchnorm'];args=([1],[2],[0],[1])
        np.testing.assert_allclose(f([[3],[3]],*args)[0],[[2],[2]])
        self.assertEqual(f([[3]],*args,training=False)[0].shape,(1,1))
        for x,kw in [([[3]],{}),([[1],[float('nan')]],{}),([[1],[2]],{'eps':0}),([[1],[2]],{'momentum':2}),([[-9223372036854775808],[0]],{})]:
            with self.assertRaises(ValueError):f(x,*args,**kw)
        with self.assertRaises(ValueError):f([[1],[2]],[1],[0],[0],[-1])

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
