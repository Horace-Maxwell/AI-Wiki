from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'alexnet.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

import numpy as np
m={'__name__':'example'};exec(program(),m)
class AlexNetTests(unittest.TestCase):
    def test_full_plan_parameters_groups_and_padding(self):
        p=m['plan']();weighted=[l for l in p if l['kind'] in ('conv','fc')]
        self.assertEqual([l['parameters'] for l in weighted],[34944,307456,885120,663936,442624,37752832,16781312,4097000])
        self.assertEqual(sum(l['parameters'] for l in p),60965224)
        self.assertEqual([l['groups'] for l in p if l['kind']=='conv'],[1,2,1,2,2])
        self.assertEqual([l['shape'][0] for l in p if l['kind']=='conv'],[55,27,13,13,13])
        self.assertEqual((224-11)//4+1,54);self.assertEqual((227-11)//4+1,55)
    def test_literal_grouped_stride_convolution(self):
        rng=np.random.default_rng(12);a=rng.normal(size=(5,6,4));w=rng.normal(size=(6,2,3,3));b=rng.normal(size=6)
        expected=np.zeros((3,3,6))
        for y in range(3):
            for x in range(3):
                for o in range(6):
                    expected[y,x,o]=b[o]
                    for c in range(2):
                        for dy in range(3):
                            for dx in range(3):
                                yy,xx=2*y+dy-1,2*x+dx-1
                                if 0<=yy<5 and 0<=xx<6:expected[y,x,o]+=a[yy,xx,(o//3)*2+c]*w[o,c,dy,dx]
        np.testing.assert_allclose(m['grouped_conv'](a,w,b,2,1,2),expected,atol=1e-12)
        changed=a.copy();changed[:,:,2:]+=100
        np.testing.assert_allclose(m['grouped_conv'](a,w,b,2,1,2)[:,:,:3],m['grouped_conv'](changed,w,b,2,1,2)[:,:,:3])
    def test_lrn_sum_and_channel_boundaries(self):
        a=np.arange(1,5,dtype=float).reshape(1,1,4)
        expected=a/(2+1e-4*np.array([14,30,30,29]))**.75
        np.testing.assert_allclose(m['lrn'](a),expected)
    def test_overlapping_pool_and_full_tiny_forward(self):
        a=np.arange(25,dtype=float).reshape(5,5,1)
        np.testing.assert_equal(m['max_pool'](a)[:,:,0],[[12,14],[22,24]])
        p,trace=m['tiny_forward'](np.ones((64,64,3)))
        self.assertEqual(p.shape,(10,));self.assertAlmostEqual(p.sum(),1);self.assertTrue(np.isfinite(p).all())
        self.assertEqual([shape for name,shape in trace if name.startswith('pool')],[(7,7,4),(3,3,8),(1,1,8)])
    def test_bad_groups_and_collapsed_shapes(self):
        with self.assertRaises(ValueError):m['plan'](32)
        with self.assertRaises(ValueError):m['plan'](channels=(3,4,6,6,4))
        with self.assertRaises(ValueError):m['grouped_conv'](np.zeros((3,3,3)),np.zeros((4,2,3,3)),np.zeros(4),groups=2)
        with self.assertRaises(ValueError):m['lrn'](np.zeros((3,3)))


    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
