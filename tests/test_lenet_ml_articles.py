from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'lenet.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

import numpy as np
m={'__name__':'example'};exec(program(),m)
class LeNetTests(unittest.TestCase):
    def test_original_connection_table(self):
        expected=[(0,1,2),(1,2,3),(2,3,4),(3,4,5),(0,4,5),(0,1,5),(0,1,2,3),(1,2,3,4),(2,3,4,5),(0,3,4,5),(0,1,4,5),(0,1,2,5),(0,1,3,4),(1,2,4,5),(0,2,3,5),(0,1,2,3,4,5)]
        self.assertEqual([tuple(sorted(c)) for c in m['C3']],expected)
        self.assertEqual(sum(map(len,m['C3'])),60)
    def test_parameters_and_full_forward_shapes(self):
        model=m['init_lenet']();d,trace=m['forward'](np.zeros((32,32,1)),model)
        self.assertEqual(m['parameter_count'](model),sum([156,12,1516,32,48120,10164]))
        self.assertEqual([shape for name,shape in trace],[(28,28,6),(14,14,6),(10,10,16),(5,5,16),(1,1,120),(84,),(10,)])
        np.testing.assert_equal(d,np.full(10,84))
        self.assertEqual(model['prototypes'].size,840)
    def test_literal_multichannel_valid_correlation(self):
        rng=np.random.default_rng(2);a=rng.normal(size=(6,7,2));w=rng.normal(size=(3,2,5,5));b=rng.normal(size=3)
        expected=np.zeros((2,3,3))
        for y in range(2):
            for x in range(3):
                for o in range(3):expected[y,x,o]=sum(a[y+dy,x+dx,c]*w[o,c,dy,dx] for c in range(2) for dy in range(5) for dx in range(5))+b[o]
        np.testing.assert_allclose(m['conv_valid'](a,w,b),expected,atol=1e-12)
    def test_trainable_subsampling_and_squash(self):
        a=np.arange(16,dtype=float).reshape(4,4,1)
        expected=np.array([[10,18],[42,50]],dtype=float)[:,:,None]
        np.testing.assert_allclose(m['subsample'](a,[.1],[-.2]),1.7159*np.tanh((2/3)*(.1*expected-.2)))
        np.testing.assert_allclose(m['subsample'](a,[0],[.5]),np.full((2,2,1),1.7159*np.tanh(1/3)))
        self.assertAlmostEqual(float(m['squash'](1)),1,places=5)
        np.testing.assert_allclose(m['squash'](-a),-m['squash'](a))
    def test_original_versus_explicit_dense_softmax_variant_count(self):
        original=m['parameter_count'](m['init_lenet']())
        self.assertEqual(original-44+(16*6*25+16-1516)+(84*10+10),61706)
    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):m['forward'](np.zeros((28,28,1)),m['init_lenet']())
        with self.assertRaises(ValueError):m['subsample'](np.zeros((3,4,1)),[1],[0])
        with self.assertRaises(ValueError):m['subsample'](np.zeros((4,4,1)),[np.nan],[0])
        with self.assertRaises(ValueError):m['conv_valid'](np.zeros((4,4,1)),np.ones((1,1,5,5)),[0])

    def test_competitive_loss_gradient_and_rejection(self):
        d=np.array([1.,2.,3.]);loss,g=m['competitive_loss'](d,1,4)
        self.assertAlmostEqual(loss,2+np.log(sum(np.exp(-np.array([1.,2.,3.,4.])))))
        numeric=[]
        for i in range(3):
            e=np.zeros(3);e[i]=1e-6
            numeric.append((m['competitive_loss'](d+e,1,4)[0]-m['competitive_loss'](d-e,1,4)[0])/2e-6)
        np.testing.assert_allclose(g,numeric,atol=2e-10)
        self.assertAlmostEqual(g.sum(),np.exp(-4)/sum(np.exp(-np.array([1.,2.,3.,4.]))))
    def test_competition_prefers_separated_distances_and_handles_large_values(self):
        collapsed=m['competitive_loss'](np.zeros(10),0)[0]
        separated=m['competitive_loss'](np.r_[0.,np.full(9,100.)],0)[0]
        self.assertGreater(collapsed,separated)
        self.assertTrue(np.isfinite(m['competitive_loss']([1e300,1e300],0)[0]))
        with self.assertRaises(ValueError):m['competitive_loss']([-1,0],0)
        with self.assertRaises(ValueError):m['competitive_loss']([1,2],2)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
