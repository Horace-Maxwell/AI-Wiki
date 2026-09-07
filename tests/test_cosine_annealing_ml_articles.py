from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'cosine-annealing.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class CosineChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)

    def test_endpoints_symmetry_and_discrete_budget(self):
        import math
        r=self.ns['rate_at'];self.assertAlmostEqual(r(0),.5);self.assertAlmostEqual(r(2),.3);self.assertAlmostEqual(r(4),.1);self.assertAlmostEqual(r(1),.3+.1*math.sqrt(2))
        for T in (1,2,4,7):
            for t in range(T+1):self.assertAlmostEqual(r(t,period=T)+r(T-t,period=T),.6)
            self.assertAlmostEqual(sum(r(t,period=T) for t in range(T)),T*.3+.2)
    def test_continuous_derivative_and_policies(self):
        import math
        p=self.ns['phase_rate'];u=1.3;h=1e-5
        self.assertAlmostEqual((p(u+h,4,.1,.5)-p(u-h,4,.1,.5))/(2*h),-.4*math.pi/8*math.sin(math.pi*u/4),places=9)
        r=self.ns['rate_at'];self.assertAlmostEqual(r(8,mode='raw'),.5);self.assertAlmostEqual(r(8),.1);self.assertAlmostEqual(r(4,mode='restart'),.5)
    def test_trajectory_resume_and_input_contract(self):
        from math import prod
        train=self.ns['train'];full=train(mode='restart');a=train(steps=4,mode='restart');b=train(steps=4,mode='restart',initial=a[-1][1],start=4)
        self.assertEqual(b,full[4:]);self.assertAlmostEqual(full[-1][1],prod(1-r[0] for r in full));self.assertNotEqual(b[-1][1],train(steps=4,mode='restart',start=4)[-1][1])
        for t in (-1,True,1.5):
            with self.assertRaises(ValueError):self.ns['rate_at'](t)
        with self.assertRaises(ValueError):self.ns['rate_at'](0,period=0)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
