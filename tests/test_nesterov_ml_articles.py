from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'nesterov.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class NesterovChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)

    def test_independent_reparameterizations(self):
        from fractions import Fraction as F
        for grad,initial in ((lambda x:x,F(1)),(lambda x:x+x**3,F(1,2))):
            a=self.ns['lookahead'](grad,6,initial);b=self.ns['buffer_nag'](grad,6,initial)
            for left,right in zip(a,b):self.assertEqual(left[2],right[0]);self.assertEqual(left[1],-F(1,4)*right[1])
        a=self.ns['lookahead'](lambda x:x,2);cm=self.ns['lookahead'](lambda x:x,2,classic=True)
        self.assertEqual(a[1][0],F(3,4));self.assertEqual(a[1][2],F(5,8));self.assertEqual(a[2][0],F(15,32));self.assertEqual(cm[2][0],F(7,16))
    def test_quadratic_recurrence_and_unstable_choice(self):
        from fractions import Fraction as F
        run=self.ns['lookahead'];h=run(lambda x:x,10)
        for t in range(1,10):self.assertEqual(h[t+1][0],F(9,8)*h[t][0]-F(3,8)*h[t-1][0])
        bad=run(lambda x:4*x,8,rate=F(1),beta=F(1,2));self.assertGreater(abs(bad[-1][0]),1000)
        ordinary=run(lambda x:x,5,beta=0)
        for k,row in enumerate(ordinary):self.assertEqual(row[0],F(3,4)**k)
    def test_scheduled_theorem_instance_and_input_contract(self):
        run=self.ns['accelerated_quadratic'];rows=run((1,1),(1,4),4,32)
        self.assertEqual(rows[1],(.75,0.));self.assertEqual(rows[2],(.5625,0.))
        for k,(x,y) in enumerate(rows[1:],1):self.assertLessEqual((x*x+4*y*y)/2,16/(k+1)**2+1e-14)
        for L in (0,3,float('nan')):
            with self.assertRaises(ValueError):run((1,1),(1,4),L,10)
        with self.assertRaises(ValueError):run((1,),(1,4),4,10)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
