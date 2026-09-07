from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'neural-network-debugging.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class DebuggingChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)

    def test_gradients_and_shape_contract(self):
        import numpy as np
        ev=self.ns['evaluate'];num=self.ns['numerical'];x=np.array([-1.,0.,1.]);y=np.array([-.6,.2,.8])
        for p in ([.5,.1,.5,0.],[1.2,-.2,.8,.1],[-.4,.3,1.,-.2]):
            for step in (1e-4,1e-5,1e-6):np.testing.assert_allclose(ev(p,x,y)[1],num(p,x,y,step),rtol=1e-5,atol=1e-8)
        for bad in (y[:,None], [1,2], [float('nan')]*3):
            with self.assertRaises(ValueError):ev([.5,.1,.5,0],x,bad)
    def test_fault_localization_and_update(self):
        import numpy as np
        ev=self.ns['evaluate'];p=np.array([.5,.1,.5,0.]);x=np.array([-1.,0.,1.]);y=.8*np.tanh(1.2*x-.2)+.1
        good=ev(p,x,y)[1];bad=ev(p,x,y,True)[1]
        self.assertGreater(np.max(np.abs(good[:2]-bad[:2])),.01)
        np.testing.assert_array_equal(good[2:],bad[2:])
        after,_=self.ns['fit'](p,x,y,steps=1)
        np.testing.assert_allclose(after-p,-.1*good,atol=1e-16)
        self.assertEqual(ev(p,x,y)[0],ev(p,x,y,True)[0])
    def test_tiny_fit_and_frozen_control(self):
        import numpy as np
        x=np.array([-1.,0.,1.]);y=.8*np.tanh(1.2*x-.2)+.1;p=np.array([.5,.1,.5,0.]);fit=self.ns['fit']
        trained,loss=fit(p,x,y);frozen,stuck=fit(p,x,y,frozen=True)
        self.assertLess(loss[-1],1e-5);self.assertLess(loss[-1],loss[0]/1000)
        np.testing.assert_array_equal(frozen,p);np.testing.assert_array_equal(stuck,np.full(1001,loss[0]))
        exact=self.ns['evaluate']([1.2,-.2,.8,.1],x,y)[0];self.assertEqual(exact,0)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
