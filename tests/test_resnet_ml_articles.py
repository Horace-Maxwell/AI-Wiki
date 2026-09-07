from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'resnet.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

import numpy as np
m={'__name__':'example'};exec(program(),m)
class ResNetTests(unittest.TestCase):
    def test_bn_inference_manual_values(self):
        a=np.array([[[2.,4.]]]);stats=(np.array([1.,2.]),np.array([4.,9.]),np.array([3.,5.]),np.array([7.,11.]))
        np.testing.assert_allclose(m['bn_inference'](a,stats),[[[7+3/np.sqrt(4+m['EPS']),11+10/np.sqrt(9+m['EPS'])]]])
    def test_zero_residual_is_post_activation(self):
        block=m['init_block'](4,4);x=np.random.default_rng(2).normal(size=(3,3,4))
        for w,stats,stride in block['layers']:w.fill(0)
        np.testing.assert_allclose(m['forward'](x,block),np.maximum(x,0));self.assertFalse(np.allclose(m['forward'](x,block),x))
    def test_projection_odd_spatial_dimension(self):
        block=m['init_block'](4,8,2);x=np.random.default_rng(8).normal(size=(7,7,4))
        for w,stats,stride in block['layers']:w.fill(0)
        w,stats,stride=block['shortcut'];w.fill(0)
        for c in range(4):w[c,c,0,0]=1
        stats[2].fill(np.sqrt(1+m['EPS']))
        out=m['forward'](x,block);self.assertEqual(out.shape,(4,4,8))
        np.testing.assert_allclose(out[:,:,:4],np.maximum(x[::2,::2],0));np.testing.assert_equal(out[:,:,4:],0)
    def test_directional_derivative_in_fixed_relu_region(self):
        block=m['init_block'](4,4)
        for scale,(w,stats,stride) in zip([.2,.3],block['layers']):
            w.fill(0)
            for c in range(4):w[c,c,1,1]=scale
            stats[2].fill(np.sqrt(1+m['EPS']))
        x=np.full((3,3,4),2.);v=np.random.default_rng(4).normal(size=x.shape);step=1e-6
        np.testing.assert_allclose(m['forward'](x,block),1.06*x)
        numeric=(m['forward'](x+step*v,block)-m['forward'](x-step*v,block))/(2*step)
        np.testing.assert_allclose(numeric,1.06*v,atol=1e-9)
    def test_bottleneck_shapes_and_parameter_counts(self):
        self.assertEqual(m['parameter_count'](m['init_block'](4,8,2)),944)
        self.assertEqual(m['parameter_count'](m['init_block'](8,8,bottleneck=True)),92)
        b=m['init_block'](4,4,bottleneck=True);self.assertEqual(m['parameter_count'](b),17+12)
        self.assertEqual(m['forward'](np.ones((3,3,4)),b).shape,(3,3,4))
    def test_invalid_stats_and_shapes(self):
        with self.assertRaises(ValueError):m['init_block'](4,6,bottleneck=True)
        with self.assertRaises(ValueError):m['bn_inference'](np.ones((1,1,1)),([0],[-1],[1],[0]))
        with self.assertRaises(ValueError):m['forward'](np.ones((3,3,2)),m['init_block'](4,4))

    def test_literal_strided_multichannel_convolution(self):
        rng=np.random.default_rng(21);a=rng.normal(size=(5,4,2));w=rng.normal(size=(3,2,3,3))
        for stride in [1,2]:
            expected=np.zeros(((5+stride-1)//stride,(4+stride-1)//stride,3))
            for y in range(expected.shape[0]):
                for x in range(expected.shape[1]):
                    for o in range(3):
                        for c in range(2):
                            for dy in range(3):
                                for dx in range(3):
                                    yy,xx=y*stride+dy-1,x*stride+dx-1
                                    if 0<=yy<5 and 0<=xx<4:expected[y,x,o]+=a[yy,xx,c]*w[o,c,dy,dx]
            np.testing.assert_allclose(m['conv'](a,w,stride),expected,atol=1e-12)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
