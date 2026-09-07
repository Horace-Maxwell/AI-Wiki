from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'momentum.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class MomentumChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)

    def test_closed_form_and_nonmonotonic_loss(self):
        from fractions import Fraction as F
        run=self.ns['heavy_ball'];h=run((1,1),(1,9),[F(1,4)]*12)
        for t,(position,velocity,loss) in enumerate(h):
            self.assertEqual(position,((1+F(t,2))*F(1,2)**t,(1+F(3*t,2))*F(-1,2)**t))
            self.assertEqual(loss,(position[0]**2+9*position[1]**2)/2)
        self.assertEqual(h[1][2],F(117,16));self.assertGreater(h[1][2],h[0][2]);self.assertEqual(h[6][2],F(229,2048))
        gd=run((1,1),(1,9),[F(1,5)]*6,beta=0);self.assertEqual(gd[-1][2],5*F(4,5)**12);self.assertLess(h[6][2],gd[-1][2])
    def test_resume_and_gradient_buffer_conventions(self):
        from fractions import Fraction as F
        run=self.ns['heavy_ball'];rates=[F(1,4)]*6;h=run((1,1),(1,9),rates)
        resumed=run(h[3][0],(1,9),rates[3:],velocity=h[3][1]);self.assertEqual(resumed,h[3:]);self.assertNotEqual(run(h[3][0],(1,9),rates[3:])[-1],h[-1])
        self.assertEqual([r[0][0] for r in run((1,),(1,),rates)],self.ns['gradient_buffer'](rates))
        variable=[F(1,4),F(1,8)];self.assertEqual(run((1,),(1,),variable)[-1][0][0],F(19,32));self.assertEqual(self.ns['gradient_buffer'](variable)[-1],F(5,8))
    def test_characteristic_stability_and_contract(self):
        import cmath
        from fractions import Fraction as F
        for beta,eta_lam,stable in ((.25,2.25,True),(.25,2.6,False),(0.,1.9,True),(0.,2.1,False)):
            a=1+beta-eta_lam;roots=((a+cmath.sqrt(a*a-4*beta))/2,(a-cmath.sqrt(a*a-4*beta))/2)
            self.assertEqual(max(abs(r) for r in roots)<1,stable)
        run=self.ns['heavy_ball']
        for lam,rates,beta in (((0,),[F(1,4)],0),((1,),[0],0),((1,),[F(1,4)],1)):
            with self.assertRaises(ValueError):run((1,),lam,rates,beta)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
