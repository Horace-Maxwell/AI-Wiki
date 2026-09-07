from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'efficientnet.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

import numpy as np
from types import SimpleNamespace
namespace={"__name__":"article_example"};exec(program(),namespace);d=SimpleNamespace(**namespace)
class EfficientNetPreflight(unittest.TestCase):
    def test_rounding_and_discontinuities(self):
        self.assertEqual(d.round_channels(24,1.1),24)
        self.assertEqual(d.round_channels(16,1.1),16)
        self.assertEqual(d.round_channels(9,1),16)  # 8 is more than 10% below 9.
        self.assertEqual([d.repeats(n,1.1) for n in (1,2,3,4)],[2,3,4,5])
        self.assertAlmostEqual(1.2*1.1**2*1.15**2,1.92027)

    def test_independent_b0_shape_and_parameter_ledger(self):
        p=d.plan()
        self.assertEqual(p['stages'],[(16,1,112),(24,2,56),(40,2,28),(80,3,14),(112,3,14),(192,4,7),(320,1,7)])
        # Separate shape enumeration; allocate no B0 activations.
        shapes=[(3,3,3,32),(32,),(32,)]
        cin=32
        for kernel,ratio,cout,count in [(3,1,16,1),(3,6,24,2),(5,6,40,2),(3,6,80,3),(5,6,112,3),(5,6,192,4),(3,6,320,1)]:
            for _ in range(count):
                e=ratio*cin;r=max(1,cin//4)
                if ratio!=1:shapes.extend([(cin,e),(e,),(e,)])
                shapes.extend([(kernel,kernel,e),(e,),(e,),(e,r),(r,),(r,e),(e,),(e,cout),(cout,),(cout,)])
                cin=cout
        shapes.extend([(320,1280),(1280,),(1280,),(1280,1000),(1000,)])
        count=sum(int(np.prod(s)) for s in shapes)
        self.assertEqual(p['parameters'],count);self.assertEqual(count,5288548)
        # MAC count reconstructed per component for the first MBConv1 alone.
        first=112*112*(9*32+32*16)+2*32*8
        self.assertEqual(first,10035712)
        self.assertEqual(d.plan(1.,1.1,240)['blocks'],23)

    def test_depthwise_literal_with_odd_sides(self):
        x=np.arange(50.).reshape(5,5,2);w=np.ones((3,3,2));y=d.depthwise(x,w,2)
        self.assertEqual(y.shape,(3,3,2))
        np.testing.assert_allclose(y[0,0],x[:2,:2].sum(axis=(0,1)))
        np.testing.assert_allclose(y[2,2],x[3:,3:].sum(axis=(0,1)))

    def test_se_uses_global_context_and_expanded_gate(self):
        x=np.array([[[1.,2.],[3.,4.]]])
        red=np.array([[1.],[0.]]);exc=np.array([[1.,-1.]])
        h=2/(1+np.exp(-2))
        expected=x*np.array([1/(1+np.exp(-h)),1/(1+np.exp(h))])
        np.testing.assert_allclose(d.se(x,red,np.zeros(1),exc,np.zeros(2)),expected)
        w=d.make_block(8,8,6)
        self.assertEqual(w['reduce'].shape,(48,2))
        # Uniform half gate for zero excitation weights.
        np.testing.assert_allclose(d.se(x,red,np.zeros(1),np.zeros((1,2)),np.zeros(2)),x/2)

    def test_zero_residual_and_no_projection_relu(self):
        x=np.linspace(-1,1,100).reshape(5,5,4);w=d.make_block(4,4,2)
        w['project'].fill(0)
        np.testing.assert_array_equal(d.mbconv(x,w),x)
        y=d.mbconv(x,w,2);self.assertEqual(y.shape,(3,3,4));self.assertTrue((y==0).all())
        w=d.make_block(1,2,1,kernel=1);w['dw'].fill(1);w['project'].fill(-1)
        self.assertTrue((d.mbconv(np.ones((1,1,1)),w)<0).all())

    def test_swish_stability_and_derivative(self):
        x=np.array([-1000.,0.,1000.]);y=d.swish(x)
        self.assertTrue(np.isfinite(y).all());np.testing.assert_allclose(y,[0,0,1000],atol=1e-12)
        x=np.array([-2.,.5,3.]);h=1e-5;s=1/(1+np.exp(-x))
        numerical=(d.swish(x+h)-d.swish(x-h))/(2*h)
        np.testing.assert_allclose(numerical,s+x*s*(1-s),rtol=1e-7)

    def test_compute_not_latency_or_exact_power_law(self):
        b0=d.plan();b1=d.plan(1.,1.1,240)
        ratio=b1['macs']/b0['macs']
        self.assertNotAlmostEqual(ratio,2.)
        self.assertGreater(ratio,1.)

    def test_invalid_inputs(self):
        for v in (0,-1,float('nan')):
            with self.assertRaises(ValueError):d.round_channels(8,v)
            with self.assertRaises(ValueError):d.repeats(2,v)
        with self.assertRaises(ValueError):d.make_block(4,4,kernel=2)
        with self.assertRaises(ValueError):d.plan(resolution=0)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
