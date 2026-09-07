from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'adam.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class AdamChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)

    def test_history_expansion_and_epsilon_identity(self):
        import numpy as np
        run=self.ns['adam_step'];state=self.ns['initial'](1);gs=[2.,-.5,0.,3.]
        for t,g in enumerate(gs,1):
            old=state[0].copy();state=run(state,[g]);p,m,v,_=state
            self.assertAlmostEqual(m[0],sum(.5**(t-i+1)*gs[i-1] for i in range(1,t+1)))
            self.assertAlmostEqual(v[0],sum(.5**(t-i+1)*gs[i-1]**2 for i in range(1,t+1)))
            c=1-.5**t;rearranged=.1*np.sqrt(c)/c*m/(np.sqrt(v)+.1*np.sqrt(c));np.testing.assert_allclose(old-p,rearranged,atol=1e-16)
            if t==1:self.assertAlmostEqual(p[0],-2/21)
            if t==3:self.assertNotEqual(p[0],old[0])
    def test_constant_gradient_and_resume(self):
        import numpy as np
        run=self.ns['adam_step'];state=self.ns['initial'](1);saved=None
        for t in range(1,7):
            state=run(state,[2.]);self.assertAlmostEqual(state[1][0]/(1-.5**t),2);self.assertAlmostEqual(state[2][0]/(1-.5**t),4)
            if t==3:saved=state
        resumed=saved
        for _ in range(3):resumed=run(resumed,[2.])
        for a,b in zip(state,resumed):np.testing.assert_equal(a,b)
        wrong=run((*saved[:3],0),[2.]);right=run(saved,[2.]);self.assertNotEqual(wrong[0][0],right[0][0])
    def test_fitted_objective_and_input_contract(self):
        import numpy as np
        run=self.ns['adam_step'];state=self.ns['initial']();target=np.array([1.,-1.]);curvature=np.array([1.,4.])
        for _ in range(12):state=run(state,curvature*(state[0]-target))
        self.assertLess(np.sum(curvature*(state[0]-target)**2)/2,.04)
        with self.assertRaises(ValueError):run(self.ns['initial'](),[1.])
        with self.assertRaises(ValueError):run(self.ns['initial'](1),[float('nan')])
        with self.assertRaises(ValueError):run(self.ns['initial'](1),[1.],betas=(1,.5))

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
