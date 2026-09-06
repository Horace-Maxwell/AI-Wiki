from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'gru.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class GRUTests(unittest.TestCase):
    def ns(self):
        n={'__name__':'test'};exec(program(),n);return n
    def test_literal_reset_order_and_bias(self):
        n=self.ns();np=n['np'];f=n['gru'];wi=np.zeros((6,1));wh=np.zeros((6,2));wh[4:]=[[0,1],[1,0]];bi=[-np.log(3),np.log(3),0,0,0,0];bh=np.zeros(6)
        for mode,pre in [('before',[1.5,.25]),('after',[.5,.75])]:
            r=f([0],[1,2],wi,wh,bi,bh,mode);np.testing.assert_allclose(r['r'],[.25,.75]);np.testing.assert_allclose(r['pre'],pre);np.testing.assert_allclose(r['h'],.5*np.array([1,2])+.5*np.tanh(pre))
        for mode,pre in [('before',2),('after',1.5)]:
            self.assertAlmostEqual(f([0],[1],np.zeros((3,1)),[[0],[0],[2]],[0,0,0],[0,0,1],mode)['pre'][0],pre)
    def test_full_state_jacobian_and_range(self):
        n=self.ns();np=n['np'];f=n['gru'];wi=np.arange(6,dtype=float).reshape(6,1)/20-.1;wh=np.arange(12,dtype=float).reshape(6,2)/30-.2;bi=np.linspace(-.3,.3,6);bh=np.linspace(.2,-.2,6);h=np.array([.2,-.4]);e=1e-5
        for mode in ('before','after'):
            r=f([.3],h,wi,wh,bi,bh,mode)
            for j in range(2):
                a=h.copy();b=h.copy();a[j]+=e;b[j]-=e
                np.testing.assert_allclose((f([.3],a,wi,wh,bi,bh,mode)['h']-f([.3],b,wi,wh,bi,bh,mode)['h'])/(2*e),r['jacobian'][:,j],atol=1e-9)
            for a in (-1,0,1):
                for b in (-1,0,1):self.assertTrue(np.all(np.abs(f([.3],[a,b],wi,wh,bi,bh,mode)['h'])<=1))
    def test_contract_and_stability(self):
        n=self.ns();np=n['np'];f=n['gru'];np.testing.assert_array_equal(n['sigmoid'](np.array([-1000.,1000.])),[0,1])
        args=([0],[0],np.zeros((3,1)),np.zeros((3,1)),np.zeros(3),np.zeros(3))
        with self.assertRaises(ValueError):f(*args,mode='unknown')
        with self.assertRaises(ValueError):f([float('nan')],*args[1:])
        with self.assertRaises(ValueError):f([0],[0],np.zeros((2,1)),*args[3:])

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
