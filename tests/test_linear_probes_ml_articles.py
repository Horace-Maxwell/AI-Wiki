from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'linear-probes.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestLinearProbes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)

    def test_closed_optimum_and_unpenalized_bias(self):
        import numpy as np
        n=self.ns;x=n['features'](n['grid']([-1.,-.5,.5,1.]),True);y=np.arange(len(x))/10;before=x.copy();mean,scale,w=n['fit'](x,y,.1);h=np.c_[(x-mean)/scale,np.ones(len(x))];g=h.T@(h@w-y)/len(x)+.1*np.r_[w[:-1],0.];np.testing.assert_allclose(g,0,atol=1e-14);np.testing.assert_array_equal(x,before)
        constant=n['fit'](x,np.full(len(x),3.),.1);np.testing.assert_allclose(n['predict'](constant,x),3,atol=1e-14);np.testing.assert_allclose(constant[2][:-1],0,atol=1e-14)
    def test_validation_selection_and_test_geometry(self):
        import numpy as np
        n=self.ns;raw=n['experiment'](False);expanded=n['experiment'](True);self.assertEqual(raw[:2],(.01,.5));self.assertEqual(expanded[:2],(.01,1.));self.assertAlmostEqual(expanded[2],.336817959,places=8)
        sets=[{tuple(v) for v in n['grid'](values)} for values in ([-1.,-.5,.5,1.],[-.8,-.2,.2,.8],[-1.2,-.6,.6,1.2])];self.assertFalse(sets[0]&sets[1]);self.assertFalse(sets[0]&sets[2]);self.assertFalse(sets[1]&sets[2])
        self.assertGreater(np.max(np.abs(n['predict'](expanded[3],n['features'](n['grid']([-1.2,-.6,.6,1.2]),True)))),1)
    def test_information_and_train_only_normalization(self):
        import numpy as np
        n=self.ns;x=n['grid']([-1.,1.]);y=n['labels'](x);decision=np.where(x.sum(axis=1)>1,1,-1);self.assertEqual(np.mean(decision==y),.75)
        train=n['grid']([-1.,-.5,.5,1.]);model=n['fit'](train,n['labels'](train));np.testing.assert_allclose(model[0],0);np.testing.assert_allclose(model[1],np.sqrt(.625));snapshot=[v.copy() for v in model];n['predict'](model,train+100)
        for a,b in zip(model,snapshot):np.testing.assert_array_equal(a,b)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
