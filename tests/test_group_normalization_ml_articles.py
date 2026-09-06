from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'group-normalization.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class GroupNormTests(unittest.TestCase):
    def ns(self):
        n={'__name__':'test'};exec(program(),n);return n
    def test_literal_groups(self):
        n=self.ns();np=n['np'];f=n['groupnorm'];x=np.array([[[0,2],[4,6],[10,12],[14,16]]],float);args=([1]*4,[0]*4)
        for g,means,variances in [(1,[8],[30]),(2,[3,13],[5,5]),(4,[1,5,11,15],[1,1,1,1])]:
            y,m,v=f(x,g,*args,eps=4);np.testing.assert_allclose(m,[means]);np.testing.assert_allclose(v,[variances])
        np.testing.assert_allclose(f(x,2,*args,eps=4)[0],[[[-1,-1/3],[1/3,1],[-1,-1/3],[1/3,1]]])
        np.testing.assert_allclose(f(x,2,[1,2,1,2],[0,1,0,1],eps=4)[0][0,1],[5/3,3])
    def test_equivalence_and_locality(self):
        n=self.ns();np=n['np'];f=n['groupnorm'];x=np.array([[[0,2],[4,6],[10,12],[14,16]]],float);args=([1]*4,[0]*4)
        z=f(x,1,*args,eps=4)[0];np.testing.assert_allclose(z,(x-8)/np.sqrt(34))
        gamma=np.array([1,2,3,4]);beta=np.array([0,1,0,1]);np.testing.assert_allclose(f(x,1,gamma,beta,eps=4)[0],z*gamma[None,:,None]+beta[None,:,None])
        varying=np.ones((4,2));varying[0,0]=2;self.assertFalse(np.allclose(z*varying,z))
        both=np.concatenate((x,x+10));baseline=f(both,2,*args,eps=4)[0];both[1]*=2;both[0,2:]+=25
        np.testing.assert_allclose(f(both,2,*args,eps=4)[0][0,:2],baseline[0,:2])
    def test_contract_and_degeneracy(self):
        n=self.ns();np=n['np'];f=n['groupnorm'];np.testing.assert_allclose(f([[[7]]],1,[3],[2])[0],[[[2]]])
        for args in [([[[1],[2],[3]]],2,[1]*3,[0]*3),([[[1]]],True,[1],[0]),([[[float('nan')]]],1,[1],[0]),([[[1]]],1,[1,2],[0])]:
            with self.assertRaises(ValueError):f(*args)
        with self.assertRaises(ValueError):f([[[1]]],1,[1],[0],eps=0)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
