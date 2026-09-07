from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'message-passing.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestMessagePassing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_filter_gradient_finite_differences(self):
        import numpy as np
        n=self.ns;x,h,t=n['example']();out,jac,_=n['pass_messages'](x,h,t);loss,g=n['loss_grad'](t)
        for k in range(7):
            d=np.eye(7)[k]*1e-6;numeric=(n['pass_messages'](x,h,t+d)[0]-n['pass_messages'](x,h,t-d)[0])/2e-6;np.testing.assert_allclose(jac[:,k],numeric,atol=2e-9);self.assertAlmostEqual(g[k],(n['loss_grad'](t+d)[0]-n['loss_grad'](t-d)[0])/2e-6,places=7)
    def test_batch_partition_and_translation(self):
        import numpy as np
        n=self.ns;x,h,t=n['example']();y,_,_=n['pass_messages'](x,h,t);out,_,count=n['pass_messages'](np.r_[x,x+10],np.r_[h,h],t,[0,0,0,1,1,1]);np.testing.assert_allclose(out,np.r_[y,y]);self.assertEqual(count,12)
        self.assertEqual(n['pass_messages'](np.r_[x,x+10],np.r_[h,h],t)[2],30)
    def test_literal_filter_and_training(self):
        import numpy as np
        n=self.ns;x=np.array([[0.,0],[1,0]]);h=np.array([2.,3.]);t=np.zeros(7);t[-1]=.5;out,_,count=n['pass_messages'](x,h,t);np.testing.assert_allclose(out,[3.5,4]);self.assertEqual(count,2)
        _,_,t=n['example']();start=n['loss_grad'](t)[0]
        for _ in range(60):t-=.01*n['loss_grad'](t)[1]
        self.assertLess(n['loss_grad'](t)[0],start*1e-8)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
