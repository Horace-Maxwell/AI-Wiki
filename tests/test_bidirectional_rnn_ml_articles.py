from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'bidirectional-rnn.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class BidirectionalChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)

    def test_alignment_and_endpoints(self):
        import numpy as np
        run=self.ns['birnn'];x=[1,0,-1,2];a,end,j=run(x)
        b,_,_=run(x[::-1],(-.4,.5,.1),(.5,.25,0))
        np.testing.assert_allclose(a,b[::-1,::-1],atol=1e-15)
        np.testing.assert_allclose(end,[a[-1,0],a[0,1]])
        self.assertNotAlmostEqual(end[1],a[-1,1])
        one,end,_=run([2]);np.testing.assert_allclose(one[0],end)
    def test_input_jacobian_and_causality(self):
        import numpy as np
        run=self.ns['birnn'];x=np.array([1.,0.,-1.,2.]);a,_,j=run(x)
        for k in range(4):
            shift=np.zeros(4);shift[k]=1e-6
            np.testing.assert_allclose(j[:,:,k],(run(x+shift)[0]-run(x-shift)[0])/2e-6,atol=1e-9)
        for k in range(4):
            np.testing.assert_array_equal(j[k,0,k+1:],0)
            np.testing.assert_array_equal(j[k,1,:k],0)
        changed=run([1,0,-1,3])[0];self.assertEqual(a[0,0],changed[0,0]);self.assertNotEqual(a[0,1],changed[0,1])
    def test_literal_and_input_contract(self):
        import numpy as np,math
        run=self.ns['birnn'];a,_,_=run([1,0])
        self.assertAlmostEqual(a[0,0],math.tanh(.5))
        self.assertAlmostEqual(a[1,1],math.tanh(.1))
        self.assertAlmostEqual(a[0,1],math.tanh(-.3+.5*math.tanh(.1)))
        for x in ([],[[1]], [float('nan')], [9],list(range(33))):
            with self.assertRaises(ValueError):run(x)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
