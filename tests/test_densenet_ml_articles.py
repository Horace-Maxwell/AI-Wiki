from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'densenet.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

import numpy as np
from types import SimpleNamespace
namespace={"__name__":"article_example"};exec(program(),namespace);d=SimpleNamespace(**namespace)
class DenseNetPreflight(unittest.TestCase):
    def test_literal_cross_correlation(self):
        x = np.arange(18.).reshape(3, 3, 2)
        w = np.arange(36.).reshape(3, 3, 2, 2)/37
        expected = np.zeros((3, 3, 2))
        for i in range(3):
            for j in range(3):
                for a in range(3):
                    for b in range(3):
                        if 0 <= i+a-1 < 3 and 0 <= j+b-1 < 3:
                            for c in range(2):
                                for o in range(2):
                                    expected[i,j,o] += x[i+a-1,j+b-1,c]*w[a,b,c,o]
        np.testing.assert_allclose(d.conv(x,w),expected)

    def test_concatenation_retains_signed_input_and_exact_gradient_path(self):
        x = np.linspace(-1,1,48).reshape(4,4,3)
        layers = d.make_layers(3,3,2,np.random.default_rng(4))
        old = x.copy(); y = d.block(x,layers)
        self.assertEqual(y.shape,(4,4,9))
        np.testing.assert_array_equal(y[:,:,:3],x)
        np.testing.assert_array_equal(x,old)
        # Directly retained output coordinates have Jacobian I even for negatives.
        for index in (0, 17, 47):
            delta = np.zeros_like(x);delta.flat[index] = 1e-5
            jac = (d.block(x+delta,layers)[:,:,:3]-d.block(x-delta,layers)[:,:,:3])/2e-5
            np.testing.assert_allclose(jac,delta/1e-5,atol=1e-10)

    def test_new_features_depend_on_previous_added_channels(self):
        # Positive scalar at the centre; layer 1 writes 2x, layer 2 reads only it.
        x = np.ones((1,1,1))
        n1=d.norm(1);n4=d.norm(4);n2=d.norm(2)
        n1=(np.sqrt(1+1e-5)*n1[0],*n1[1:])
        n4=(np.sqrt(1+1e-5)*n4[0],*n4[1:])
        n2=(np.sqrt(1+1e-5)*n2[0],*n2[1:])
        a=np.zeros((1,1,1,4));a[0,0,0,0]=1
        b=np.zeros((3,3,4,1));b[1,1,0,0]=2
        c=np.zeros((1,1,2,4));c[0,0,1,0]=1
        e=np.zeros((3,3,4,1));e[1,1,0,0]=3
        np.testing.assert_allclose(d.block(x,[(a,b,n1,n4),(c,e,n2,n4)]),[[[1,2,6]]])

    def test_bn_and_transition_hand_calculation(self):
        x=np.arange(1.,10).reshape(3,3,1)
        bn=(np.array([2.]),np.array([1.]),np.array([1.]),np.array([4.-1e-5]))
        # Normalization is exactly x here: 2*(x-1)/2+1.
        np.testing.assert_allclose(d.bn_relu(x,*bn),x)
        w=np.ones((1,1,1,1))*3
        np.testing.assert_allclose(d.transition(x,w,bn),[[[9.]]])
        self.assertEqual(d.compressed(7,.5),3)

    def test_independent_architecture_counts(self):
        p=d.imagenet_plan()
        self.assertEqual(p['widths'],[256,512,1024,1024])
        self.assertEqual(p['depth'],121)
        # Separate per-stage totals, including affine BN and classifier bias.
        self.assertEqual(p['parameters'],9536+335040+33280+919680+132096+2837760+526336+2158080+2048+1025000)
        self.assertEqual(p['parameters'],7978856)
        for counts,growth,depth,widths in [((6,12,32,32),32,169,[256,512,1280,1664]),
                                          ((6,12,48,32),32,201,[256,512,1792,1920]),
                                          ((6,12,36,24),48,161,[384,768,2112,2208])]:
            p=d.imagenet_plan(counts,growth)
            self.assertEqual((p['depth'],p['widths']),(depth,widths))

    def test_bottleneck_is_not_always_cheaper(self):
        # No BN or bias in this comparison: 9mk vs 4mk + 36k^2.
        k=2
        self.assertGreater(4*3*k+36*k*k,9*3*k)
        self.assertLess(4*32*k+36*k*k,9*32*k)

    def test_tiny_classifier_and_contracts(self):
        np.testing.assert_allclose(d.tiny_classifier(np.zeros((4,4,3))),[1/3]*3)
        x=np.arange(48.).reshape(4,4,3)/48
        p=d.tiny_classifier(x)
        self.assertEqual(p.shape,(3,));self.assertAlmostEqual(p.sum(),1)
        np.testing.assert_array_equal(p,d.tiny_classifier(x))
        for args in ((0,.5),(4,0),(4,1.1),(1,.1),(True,.5)):
            with self.assertRaises(ValueError):d.compressed(*args)
        for x in (np.empty((0,3,3)),np.ones((2,2)),np.full((2,2,3),np.nan)):
            with self.assertRaises(ValueError):d.tiny_classifier(x)
        with self.assertRaises(ValueError):d.avg_pool(np.ones((1,2,3)))

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
