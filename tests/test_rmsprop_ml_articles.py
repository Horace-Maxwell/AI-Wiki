from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'rmsprop.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class RMSPropChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)

    def test_literal_moments_and_centering(self):
        from math import sqrt
        a=self.ns['replay']((4,0,0,1));b=self.ns['replay']((4,0,0,1),True)
        self.assertEqual([v[1] for v in a],[8,4,2,1.5]);self.assertEqual([v[2] for v in a],[2,1,.5,.75])
        self.assertEqual(a[2][0],a[0][0]);self.assertAlmostEqual(a[-1][0]-a[-2][0],-.2/(sqrt(1.5)+.1));self.assertAlmostEqual(b[-1][0]-b[-2][0],-.2/(sqrt(15/16)+.1))
    def test_weighted_reference_and_fit(self):
        grads=(2.,-1.,3.,0.,-2.);rows=self.ns['replay'](grads)
        for t,(_,v,a) in enumerate(rows,1):
            self.assertAlmostEqual(v,sum(.5**(t-i+1)*grads[i-1]**2 for i in range(1,t+1)))
            self.assertAlmostEqual(a,sum(.5**(t-i+1)*grads[i-1] for i in range(1,t+1)));self.assertGreaterEqual(v-a*a,0)
        state=(0.,0.,0.)
        for _ in range(12):state=self.ns['rms_step'](*state,state[0]-1,rate=.1)
        self.assertLess((state[0]-1)**2/2,.01)
    def test_zero_memory_and_contract(self):
        step=self.ns['rms_step'];a=step(0,0,0,2,rho=0,centered=True);self.assertAlmostEqual(a[0],-4);self.assertEqual(a[1:],(4,2))
        for v,a,g in ((-1,0,1),(1,2,1),(0,0,float('inf'))):
            with self.assertRaises(ValueError):step(0,v,a,g)
        with self.assertRaises(ValueError):step(0,0,0,1,rho=1)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
