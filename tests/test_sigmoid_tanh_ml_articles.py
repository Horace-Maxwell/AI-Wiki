from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'sigmoid-tanh.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class SigmoidTests(unittest.TestCase):
    def ns(self):
        ns={'__name__':'test'};exec(program(),ns);return ns
    def test_centers_symmetry_and_difference(self):
        ns=self.ns();r=ns['responses'];loss=ns['binary_losses'];eps=1e-5
        self.assertEqual(r(0),(0.5,0.25,0.0,1.0))
        for z in (-3,-0.4,0,0.7,3):
            p,dp,t,dt=r(z)
            self.assertAlmostEqual(p+r(-z)[0],1);self.assertEqual(t,-r(-z)[2])
            self.assertAlmostEqual((r(z+eps)[0]-r(z-eps)[0])/(2*eps),dp,places=9)
            self.assertAlmostEqual((r(z+eps)[2]-r(z-eps)[2])/(2*eps),dt,places=9)
            for y in (0,1):
                for i in (0,1):self.assertAlmostEqual((loss(z+eps,y)[i][0]-loss(z-eps,y)[i][0])/(2*eps),loss(z,y)[i][1],places=8)
    def test_tail_reference_and_loss_distinction(self):
        ns=self.ns();r=ns['responses'];loss=ns['binary_losses']
        self.assertAlmostEqual(r(40)[1]/4.248354255291589e-18,1,places=12)
        self.assertAlmostEqual(r(20)[3]/1.6993417021166355e-17,1,places=12)
        sq,bce=loss(-40,1);self.assertAlmostEqual(bce[0],40);self.assertAlmostEqual(bce[1],-1)
        self.assertLess(abs(sq[1]),1e-17);self.assertLess(loss(40,1)[1][1],0)
        self.assertEqual(loss(-1000,1)[1],(1000.0,-1.0))
        self.assertEqual(r(1000)[1],0)
    def test_invalid_contract(self):
        ns=self.ns()
        for z in (float('nan'),float('inf'),1001,True):
            with self.assertRaises(ValueError):ns['responses'](z)
        for y in (-1,2,0.5,True):
            with self.assertRaises(ValueError):ns['binary_losses'](0,y)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
