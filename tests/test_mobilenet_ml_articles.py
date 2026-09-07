from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'mobilenet.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

import numpy as np
from types import SimpleNamespace
namespace={"__name__":"article_example"};exec(program(),namespace);d=SimpleNamespace(**namespace)
class MobileNetPreflight(unittest.TestCase):
    def test_depthwise_literal_stride_and_no_channel_mixing(self):
        x=np.arange(75.).reshape(5,5,3);w=np.arange(27.).reshape(3,3,3)/29
        expected=np.zeros((3,3,3))
        for i in range(3):
            for j in range(3):
                for a in range(3):
                    for b in range(3):
                        if 0<=2*i+a-1<5 and 0<=2*j+b-1<5:
                            expected[i,j]+=x[2*i+a-1,2*j+b-1]*w[a,b]
        np.testing.assert_allclose(d.depthwise(x,w,2),expected)
        x[:,:,1]=0;self.assertTrue((d.depthwise(x,w)[:,:,1]==0).all())

    def test_linear_separable_equals_factorized_dense_kernel(self):
        rng=np.random.default_rng(2);x=rng.normal(size=(4,4,2))
        dw=rng.normal(size=(3,3,2));pw=rng.normal(size=(2,3));out=np.zeros((4,4,3))
        for i in range(4):
            for j in range(4):
                for a in range(3):
                    for b in range(3):
                        if 0<=i+a-1<4 and 0<=j+b-1<4:
                            for c in range(2):out[i,j]+=x[i+a-1,j+b-1,c]*dw[a,b,c]*pw[c]
        np.testing.assert_allclose(d.pointwise(d.depthwise(x,dw),pw),out)
        self.assertEqual(np.linalg.matrix_rank(dw[:,:,0].reshape(-1,1)*pw[0]),1)
        target=np.zeros((9,2));target[0,0]=target[1,1]=1
        self.assertEqual(np.linalg.matrix_rank(target),2)

    def test_relu_between_factors_breaks_linear_equivalence(self):
        x=-np.ones((1,1,1));dw=np.ones((1,1,1));pw=-np.ones((1,1))
        self.assertEqual(d.pointwise(d.depthwise(x,dw),pw).item(),1)
        self.assertEqual(d.v1(x,dw,pw,[d.norm(1),d.norm(1)]).item(),0)

    def test_projection_can_be_negative(self):
        x=np.ones((1,1,1));weights=(np.ones((1,2)),np.ones((1,1,2)),-np.ones((2,2)))
        y=d.v2(x,weights,[d.norm(2)]*3)
        self.assertTrue((y<0).all())

    def test_zero_residual_identity_and_downsampling(self):
        x=np.linspace(-1,1,100).reshape(5,5,4)
        weights=(np.ones((4,8)),np.ones((3,3,8)),np.zeros((8,4)))
        norms=[d.norm(8),d.norm(8),d.norm(4)]
        np.testing.assert_array_equal(d.v2(x,weights,norms),x)
        y=d.v2(x,weights,norms,2);self.assertEqual(y.shape,(3,3,4));self.assertTrue((y==0).all())

    def test_stride_cost_and_nonquadratic_width(self):
        c=d.costs(5,5,4,8,expansion=2,stride=2)
        self.assertEqual(c['inverted_macs'],25*4*8+9*(9*8+8*8))
        base=d.costs(8,8,4,8);half=d.costs(8,8,2,4)
        self.assertEqual((base['separable_weights'],half['separable_weights']),(68,26))
        self.assertNotEqual(half['separable_weights'],base['separable_weights']/4)

    def test_signed_expansion_reconstruction(self):
        x=np.linspace(-6,6,25);z=np.stack((x,-x),axis=1).clip(0,6)
        np.testing.assert_allclose(z[:,0]-z[:,1],x)
        self.assertEqual(np.clip(-2,0,6),np.clip(-1,0,6))
        # Clipping in wider space is still lossy outside the selected domain.
        self.assertEqual(np.clip(7,0,6),np.clip(8,0,6))

    def test_invalid_contracts(self):
        for stride in (0,-1,True):
            with self.assertRaises(ValueError):d.depthwise(np.ones((2,2,1)),np.ones((3,3,1)),stride)
        with self.assertRaises(ValueError):d.pointwise(np.ones((2,2,1)),np.ones((2,1)))
        with self.assertRaises(ValueError):d.depthwise(np.ones((2,2,1)),np.ones((2,2,1)))
        with self.assertRaises(ValueError):d.bn(np.ones((2,2,1)),(np.ones(1),np.zeros(1),np.zeros(1),-np.ones(1)))

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
