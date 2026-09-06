from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'layer-normalization.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class LayerNormTests(unittest.TestCase):
    def ns(self):
        n={'__name__':'test'};exec(program(),n);return n
    def test_literal_axes(self):
        n=self.ns();np=n['np'];f=n['layernorm'];x=np.array([[[1,2,3],[11,12,13]],[[2,4,6],[4,8,12]]],float)
        y,m,v=f(x,(3,),[2,1,.5],[0,1,-1],1/3)
        np.testing.assert_allclose(y[0],[[-2,1,-.5],[-2,1,-.5]]);np.testing.assert_allclose(m[...,0],[[2,12],[4,8]])
        _,m,v=f(x,(2,3),np.ones((2,3)),np.zeros((2,3)),1/3)
        np.testing.assert_allclose(m[:,0,0],[7,6]);np.testing.assert_allclose(v[:,0,0],[77/3,32/3])
    def test_locality_and_invariances(self):
        n=self.ns();np=n['np'];f=n['layernorm'];x=np.array([[[1,2,3],[11,12,13]],[[2,4,6],[4,8,12]]],float)
        args=((3,),np.ones(3),np.zeros(3));z,m,v=f(x,*args,eps=.2);changed=x.copy();changed[1]+=17;changed[0,1]*=2
        np.testing.assert_allclose(f(changed,*args,eps=.2)[0][0,0],z[0,0])
        np.testing.assert_allclose(f(x+7,*args,eps=.2)[0],z)
        np.testing.assert_allclose(f(3*x+7,*args,eps=.2)[0],3*np.sqrt(v+.2)/np.sqrt(9*v+.2)*z)
    def test_degeneracy_and_contract(self):
        n=self.ns();np=n['np'];f=n['layernorm'];np.testing.assert_allclose(f([[7]],(1,),[3],[2])[0],[[2]])
        for args in [([[1,2]],(3,),[1,1,1],[0,0,0]),([[1,2]],(1,2),[[1,1]],[[0,0]]),([[float('nan')]],(1,),[1],[0]),([[1,2]],(2,),[1],[0])]:
            with self.assertRaises(ValueError):f(*args)
        with self.assertRaises(ValueError):f([[1]],(1,),[1],[0],0)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
