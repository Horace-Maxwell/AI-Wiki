from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'inception.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

import numpy as np
m={'__name__':'example'};exec(program(),m)
class InceptionTests(unittest.TestCase):
    def test_independent_convolution_reference(self):
        rng=np.random.default_rng(2);a=rng.normal(size=(3,4,2))
        for k in (1,3,5):
            w=rng.normal(size=(3,2,k,k));b=rng.normal(size=3);expected=np.zeros((3,4,3));r=k//2
            for y in range(3):
                for x in range(4):
                    for o in range(3):
                        expected[y,x,o]=b[o]
                        for c in range(2):
                            for dy in range(k):
                                for dx in range(k):
                                    yy,xx=y+dy-r,x+dx-r
                                    if 0<=yy<3 and 0<=xx<4:expected[y,x,o]+=a[yy,xx,c]*w[o,c,dy,dx]
            np.testing.assert_allclose(m['conv_same'](a,w,b),expected,atol=1e-12)
    def test_pool_ignores_outside_not_zero(self):
        np.testing.assert_equal(m['pool_same'](np.array([[[-3.]]])),[[[-3.]]])
        a=-np.arange(1,13,dtype=float).reshape(3,4,1);p=m['pool_same'](a)
        for y in range(3):
            for x in range(4):self.assertEqual(p[y,x,0],a[max(0,y-1):y+2,max(0,x-1):x+2,0].max())
    def test_branches_and_concatenation(self):
        a=np.random.default_rng(4).normal(size=(9,9,8));out,b=m['forward'](a,m['init_module']())
        self.assertEqual([x.shape[-1] for x in b],[2,4,3,2]);self.assertEqual(out.shape,(9,9,11));start=0
        for part in b:
            np.testing.assert_equal(out[:,:,start:start+part.shape[2]],part);start+=part.shape[2]
        self.assertTrue((out>=0).all());self.assertTrue(np.isfinite(out).all())
    def test_independent_parameter_arithmetic(self):
        self.assertEqual(m['counts'](m['init_module'](),9,9),(330+16,81*330))
        w=192*64+192*96+9*96*128+192*16+25*16*32+192*32
        self.assertEqual(m['counts'](m['init_module'](192,(64,96,128,16,32,32)),28,28),(w+368,784*w))
        self.assertLess(8*2+25*2*4,25*8*4);self.assertGreater(8*32+25*32*4,25*8*4)
    def test_invalid_dimensions(self):
        with self.assertRaises(ValueError):m['init_module'](8,(1,2))
        with self.assertRaises(ValueError):m['conv_same'](np.zeros((3,3,1)),np.zeros((1,1,2,2)),[0])
        with self.assertRaises(ValueError):m['counts'](m['init_module'](),0,2)


    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
