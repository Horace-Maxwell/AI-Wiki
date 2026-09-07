from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'vgg.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

import numpy as np
m={'__name__':'example'};exec(program(),m)
class VGGChecks(unittest.TestCase):
    def test_paper_table_counts_and_pool_sizes(self):
        for name,count,params in [('D',16,138357544),('E',19,143667240)]:
            layers=m['plan'](name)
            self.assertEqual(sum(l['kind']!='pool' for l in layers),count)
            self.assertEqual(sum(l['parameters'] for l in layers),params)
            self.assertEqual([l['side'] for l in layers if l['kind']=='pool'],[112,56,28,14,7])
    def test_literal_multichannel_correlation(self):
        rng=np.random.default_rng(91);a=rng.normal(size=(3,4,2));w=rng.normal(size=(3,2,3,3));b=rng.normal(size=3)
        expected=np.zeros((3,4,3))
        for y in range(3):
            for x in range(4):
                for o in range(3):
                    expected[y,x,o]=b[o]
                    for c in range(2):
                        for dy in range(-1,2):
                            for dx in range(-1,2):
                                if 0<=y+dy<3 and 0<=x+dx<4:
                                    expected[y,x,o]+=w[o,c,dy+1,dx+1]*a[y+dy,x+dx,c]
        np.testing.assert_allclose(m['conv_same'](a,w,b),expected,atol=1e-12)
    def test_pool_literal_blocks_with_odd_boundary(self):
        a=np.random.default_rng(4).normal(size=(5,7,2));out=m['max_pool'](a)
        self.assertEqual(out.shape,(2,3,2))
        for y in range(2):
            for x in range(3):np.testing.assert_equal(out[y,x],a[2*y:2*y+2,2*x:2*x+2].max(axis=(0,1)))
    def test_complete_tiny_topologies_and_zero_input(self):
        a=np.random.default_rng(5).normal(size=(32,32,3))
        for name in ['D','E']:
            p=m['tiny_vgg'](a,name);self.assertEqual(p.shape,(10,));self.assertTrue(np.isfinite(p).all());self.assertAlmostEqual(p.sum(),1);self.assertTrue((p>=0).all())
            np.testing.assert_allclose(m['tiny_vgg'](np.zeros_like(a),name),np.full(10,.1))
    def test_invalid_models_and_shapes(self):
        for kwargs in [{'configuration':'A'},{'side':31},{'channels':(1,2)},{'hidden':0},{'classes':True}]:
            with self.assertRaises(ValueError):m['plan'](**kwargs)
        with self.assertRaises(ValueError):m['tiny_vgg'](np.zeros((31,32,3)))
        with self.assertRaises(ValueError):m['max_pool'](np.zeros((1,2,1)))
        with self.assertRaises(ValueError):m['conv_same'](np.zeros((2,2,1)),np.zeros((1,2,3,3)),[0])
    def test_theoretical_receptive_field_support(self):
        a=np.zeros((11,11,1));a[5,5,0]=1
        w=np.ones((1,1,3,3))
        for radius in [1,2,3]:
            a=m['conv_same'](a,w,[0]);ys,xs=np.nonzero(a[:,:,0])
            self.assertEqual((ys.min(),ys.max(),xs.min(),xs.max()),(5-radius,5+radius,5-radius,5+radius))
            self.assertEqual(len(ys),(2*radius+1)**2)
    def test_intermediate_relu_cannot_be_dropped(self):
        positive=np.zeros((1,1,3,3));positive[0,0,1,1]=1
        a=np.array([[[-1.]]])
        first=np.maximum(m['conv_same'](a,positive,[0]),0)
        stacked=np.maximum(m['conv_same'](first,-positive,[0]),0)
        merged=np.maximum(m['conv_same'](a,-positive,[0]),0)
        self.assertEqual(stacked.item(),0);self.assertEqual(merged.item(),1)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
