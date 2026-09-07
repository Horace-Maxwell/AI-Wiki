from pathlib import Path
import runpy
import unittest
import numpy as np

import re

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'rcnn.mdx').read_text()

api={'__name__':'article_example'}
exec(re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1],api)
encode, decode, pool, loss, anchors, labels, rpn = (api[k] for k in
    ['encode','decode','roi_pool','fast_loss','anchors','anchor_labels','rpn'])


class RCNNTests(unittest.TestCase):
    def test_box_parameters_and_translation(self):
        a=np.array([0.,0.,4.,2.]); b=np.array([1.,1.,7.,5.])
        np.testing.assert_allclose(encode(a,b),[.5,1,np.log(1.5),np.log(2)])
        np.testing.assert_allclose(decode(a,encode(a,b)),b)
        np.testing.assert_allclose(encode(a+7,b+7),encode(a,b))
        np.testing.assert_allclose(encode(2*a,2*b),encode(a,b))

    def test_random_box_roundtrips(self):
        rng=np.random.default_rng(5)
        for _ in range(30):
            lo=rng.uniform(-5,5,(2,2)); size=rng.uniform(.1,4,(2,2))
            a,b=np.c_[lo,lo+size]
            np.testing.assert_allclose(decode(a,encode(a,b)),b,atol=1e-12)

    def test_literal_roi_maxima_and_quantization(self):
        f=np.arange(32.).reshape(4,4,2)/32
        np.testing.assert_array_equal(pool(f,(0,0,4,4))[:,:,0],[[.3125,.4375],[.8125,.9375]])
        np.testing.assert_array_equal(pool(f-2,(0,0,4,4)),pool(f,(0,0,4,4))-2)
        np.testing.assert_array_equal(pool(f,(.1,.1,3.1,3.1)),pool(f,(.2,.2,3.2,3.2)))

    def test_classification_and_background_gate(self):
        value,_,grad=loss([0,1,-1],np.zeros((2,4)),1,[.5,0,0,0])
        self.assertAlmostEqual(value,np.log(1+np.e+1/np.e)-1+.125)
        np.testing.assert_array_equal(grad,[[-.5,0,0,0],[0,0,0,0]])
        value,_,grad=loss([0,1,-1],np.ones((2,4))*10,0)
        self.assertAlmostEqual(value,np.log(1+np.e+1/np.e))
        np.testing.assert_array_equal(grad,np.zeros((2,4)))

    def test_output_gradients_by_finite_differences(self):
        z=np.array([-.4,.2,.7]); d=np.array([[.1,.2,-.3,.4],[.2,1.4,-1.5,.1]])
        target=np.array([.1,.2,-.2,.3]); _,dz,dd=loss(z,d,2,target,weight=.8)
        eps=1e-6
        for i in range(3):
            plus=z.copy();minus=z.copy();plus[i]+=eps;minus[i]-=eps
            self.assertAlmostEqual(dz[i],(loss(plus,d,2,target,.8)[0]-loss(minus,d,2,target,.8)[0])/(2*eps),places=7)
        for index in np.ndindex(d.shape):
            plus=d.copy();minus=d.copy();plus[index]+=eps;minus[index]-=eps
            self.assertAlmostEqual(dd[index],(loss(z,plus,2,target,.8)[0]-loss(z,minus,2,target,.8)[0])/(2*eps),places=7)

    def test_tiny_quadratic_residual_is_not_cancelled(self):
        value,_,gradient=loss([-100,100],np.zeros((1,4)),1,[1e-20,0,0,0])
        self.assertAlmostEqual(value,.5e-40,delta=1e-52)
        self.assertEqual(gradient[0,0],-1e-20)

    def test_anchor_tiling_order(self):
        np.testing.assert_array_equal(anchors(1,2),[[0,0,2,2],[-1,0,3,2],[2,0,4,2],[1,0,5,2]])

    def test_label_boundaries_best_ties_and_empty(self):
        truth=[(0,0,1,1)]
        np.testing.assert_array_equal(labels([(0,0,1,1),(0,0,.7,1),(0,0,.3,1),(0,0,.2,1)],truth),[1,-1,-1,0])
        np.testing.assert_array_equal(labels([(0,0,.1,1),(0,0,.1,1),(0,0,.05,1)],truth),[1,1,0])
        np.testing.assert_array_equal(labels([(0,0,1,1)],[]),[0])
        self.assertEqual(labels([],truth).shape,(0,))

    def test_literal_rpn_head(self):
        f=np.arange(1,5.).reshape(2,2,1)
        base,score,proposal=rpn(f,np.ones((3,3,1,1)),np.array([[0.,.2]]),np.zeros((1,4)),sizes=[(2.,2.)])
        # Every padded 3x3 window covers the four values: sum 10, logits [0,2].
        np.testing.assert_allclose(score,1/(1+np.exp(-2)))
        np.testing.assert_allclose(base,[[0,0,2,2],[2,0,4,2],[0,2,2,4],[2,2,4,4]])
        np.testing.assert_allclose(proposal,base)

    def test_full_small_rpn_shapes(self):
        f=np.arange(32.).reshape(4,4,2)/32
        rng=np.random.default_rng(17)
        base,score,proposal=rpn(f,rng.normal(0,.2,(3,3,2,3)),rng.normal(0,.2,(3,4)),np.zeros((3,8)))
        self.assertEqual(base.shape,(32,4));self.assertEqual(score.shape,(32,));self.assertEqual(proposal.shape,(32,4))
        self.assertTrue(np.isfinite(score).all());self.assertTrue(((score>0)&(score<1)).all())
        np.testing.assert_allclose(proposal,base)

    def test_invalid_geometry_outputs_and_heads(self):
        with self.assertRaises(ValueError): encode((0,0,0,1),(0,0,1,1))
        with self.assertRaises(ValueError): decode((0,0,1,1),(0,0,1000,0))
        with self.assertRaises(ValueError): pool(np.ones((2,2,1)),(-1,0,2,2))
        with self.assertRaises(ValueError): loss([0,1],np.zeros((1,4)),1)
        with self.assertRaises(ValueError): anchors(1,1,sizes=[(-1,2)])
        with self.assertRaises(ValueError): rpn(np.ones((2,2,1)),np.ones((3,3,1,1)),np.zeros((1,3)),np.zeros((1,8)))


    def test_bilingual_equations_code_and_exercises(self):
        en,zh=(article_text(lang) for lang in ['en','zh'])
        for pattern in [r'```python\n(.*?)\n```',r'\$\$(.*?)\$\$']:
            self.assertEqual(re.findall(pattern,en,re.S),re.findall(pattern,zh,re.S))
        for text in [en,zh]:
            self.assertEqual(re.findall(r'<h2 id="([a-z-]+)">',text),['intuition','theory','implementation','limitations','exercises','research'])
            section=text.split('<h2 id="exercises">')[1].split('<h2 id="research">')[0]
            self.assertEqual(len(re.findall(r'^### ',section,re.M)),4)
            self.assertEqual(section.count('<strong>'),4)

if __name__ == '__main__':
    unittest.main()
