import unittest
import numpy as np
from numpy.testing import assert_allclose,assert_array_equal
import visual_augmentation as m


def difference(f,x,eps=1e-6):
    answer=np.empty_like(x)
    for index in np.ndindex(x.shape):
        old=x[index].copy()
        try:
            x[index]=old+eps;hi=f();x[index]=old-eps;lo=f();answer[index]=(hi-lo)/(2*eps)
        finally:x[index]=old
    return answer


class AugmentationChecks(unittest.TestCase):
    def test_dataset_shape_reproducibility_and_orientation(self):
        x,y=m.dataset(8,1);assert_array_equal(x,m.dataset(8,1)[0]);self.assertEqual(x.shape,(8,8,8,1))
        self.assertTrue(np.all((x>=0)&(x<=1)));self.assertFalse(np.array_equal(x,m.dataset(8,2)[0]))
        for image,label in zip(x,y):
            rows=image[:,:,0].sum(axis=1).max();cols=image[:,:,0].sum(axis=0).max()
            self.assertEqual(int(rows>cols),label)

    def test_zero_fill_translation_and_adjoint_not_wrapping(self):
        x=np.arange(12,dtype=float).reshape(1,3,4,1)
        expected=np.zeros_like(x);expected[:,1:,:3]=x[:,:2,1:];assert_array_equal(m.translate(x,1,-1),expected)
        self.assertFalse(m.translate(x,3,0).any());self.assertFalse(m.translate(x,0,-4).any())
        v=np.random.default_rng(1).normal(size=x.shape)
        self.assertAlmostEqual(float(np.sum(m.translate(x,-1,2)*v)),float(np.sum(x*m.translate(v,1,-2))))
        self.assertFalse(np.array_equal(m.translate(m.translate(x,0,1),0,-1),x))

    def test_half_open_boxes_masks_and_flip_involution(self):
        image=np.arange(24,dtype=float).reshape(3,4,2);mask=np.array([[0,0,2,2],[1,1,2,2],[0,3,3,0]]);boxes=np.array([[0,0,1,3],[1,1,4,2]],float)
        out,seg,b=m.flip_annotations(image,mask,boxes)
        assert_array_equal(b,[[3,0,4,3],[0,1,3,2]]);assert_array_equal(seg,mask[:,::-1]);assert_array_equal(out,image[:,::-1])
        back=m.flip_annotations(out,seg,b)
        for a,w in zip(back,[image,mask,boxes]):assert_array_equal(a,w)
        self.assertEqual(set(seg.ravel()),set(mask.ravel()))

    def test_annotation_rejects_invalid_masks_and_boxes(self):
        x=np.ones((3,4,1));mask=np.zeros((3,4),int)
        for boxes in [[[0,0,5,1]],[[2,0,1,1]],[[0,-1,1,1]]]:
            with self.assertRaises(ValueError):m.flip_annotations(x,mask,boxes)
        with self.assertRaises(ValueError):m.flip_annotations(x,mask.astype(float),np.zeros((0,4)))

    def test_rotation_updates_labels_only_when_requested(self):
        x,y=m.dataset(10,2);wrong,wy=m.augment(x,y,np.random.default_rng(4),'wrong90');right,ry=m.augment(x,y,np.random.default_rng(4),'right90')
        assert_array_equal(wrong,right);assert_array_equal(wy,y);self.assertTrue(np.any(ry!=y))
        for i in range(len(x)):
            if not np.array_equal(right[i],x[i]):self.assertEqual(ry[i],1-y[i]);assert_array_equal(right[i],np.rot90(x[i],axes=(0,1)))
        assert_array_equal(x,m.dataset(10,2)[0])

    def test_random_shifts_replay_without_mutating_source(self):
        x,y=m.dataset(5,2);a,ay=m.augment(x,y,np.random.default_rng(3));b,by=m.augment(x,y,np.random.default_rng(3))
        assert_array_equal(a,b);assert_array_equal(ay,y);assert_array_equal(by,y);assert_array_equal(x,m.dataset(5,2)[0])
        assert_array_equal(m.augment(x,y,np.random.default_rng(3),'shift',0)[0],x)

    def test_mixed_chains_are_convex_reproducible_and_nontrivial(self):
        x,_=m.dataset(4,3);a=m.mixed_views(x,np.random.default_rng(7));b=m.mixed_views(x,np.random.default_rng(7))
        assert_array_equal(a,b);self.assertGreater(np.linalg.norm(a-x),.1);self.assertGreaterEqual(a.min(),0);self.assertLessEqual(a.max(),x.max()+1e-14)
        self.assertFalse(np.array_equal(a,m.mixed_views(x,np.random.default_rng(8))))

    def test_cross_entropy_gradient_and_extreme_logits(self):
        z=np.array([[.3,-.2],[2.,-1.]]);labels=np.array([0,1]);value,g=m.cross_entropy(z,labels)
        assert_allclose(g,difference(lambda:m.cross_entropy(z,labels)[0],z),atol=1e-9)
        value,g=m.cross_entropy(np.array([[1000.,-1000.]]),np.array([1]));self.assertEqual(value,2000);assert_array_equal(g,[[1.,-1.]])

    def test_full_330_parameter_ce_gradient_and_inputs(self):
        x=np.random.default_rng(9).uniform(.2,.8,(2,8,8,1));y=np.array([0,1]);p=m.initialize()
        self.assertEqual(sum(v.size for v in p.values()),330)
        _,cache=m.forward(x,p);self.assertGreater(np.min(np.abs(cache[0])),1e-6)
        value,g,dx=m.loss([x],y,p)
        for key in p:assert_allclose(g[key],difference(lambda:m.loss([x],y,p)[0],p[key]),atol=2e-9,rtol=2e-5,err_msg=key)
        assert_allclose(dx[0],difference(lambda:m.loss([x],y,p)[0],x),atol=2e-9,rtol=2e-5)

    def test_js_all_logits_gradient_and_probability_shift_invariance(self):
        z=np.random.default_rng(1).normal(size=(3,2,3));value,g=m.js_loss(z)
        assert_allclose(g,difference(lambda:m.js_loss(z)[0],z),atol=2e-9,rtol=2e-5)
        assert_allclose(g.sum(axis=-1),0,atol=1e-15);self.assertAlmostEqual(value,m.js_loss(z+7)[0])
        self.assertGreaterEqual(value,0);self.assertLessEqual(value,np.log(3))

    def test_js_identical_views_extremes_and_sharp_bound(self):
        z=np.array([[[2.,-1.]],[[2.,-1.]],[[2.,-1.]]]);v,g=m.js_loss(z);assert_allclose(v,0,atol=1e-15);assert_allclose(g,0,atol=1e-15)
        z=np.array([[[1000.,-1000.]],[[-1000.,1000.]],[[1000.,-1000.]]]);v,g=m.js_loss(z)
        self.assertTrue(np.isfinite(g).all());self.assertLessEqual(v,np.log(2));self.assertGreater(v,0)
        v,g=m.js_loss(z[:1]);assert_allclose(v,0,atol=1e-15);assert_allclose(g,0,atol=1e-15)

    def test_full_three_view_objective_all_parameters_and_one_input_view(self):
        rng=np.random.default_rng(2);views=[rng.uniform(.2,.8,(2,8,8,1)) for _ in range(3)];labels=np.array([0,1]);p=m.initialize()
        for view in views:self.assertGreater(np.min(np.abs(m.forward(view,p)[1][0])),1e-6)
        value,g,inputs=m.loss(views,labels,p,2.)
        for key in p:assert_allclose(g[key],difference(lambda:m.loss(views,labels,p,2.)[0],p[key]),atol=3e-9,rtol=4e-5,err_msg=key)
        assert_allclose(inputs[2],difference(lambda:m.loss(views,labels,p,2.)[0],views[2]),atol=3e-9,rtol=4e-5)

    def test_three_view_ce_applies_only_to_clean_branch(self):
        x,y=m.dataset(2,1);views=[x,x*.9,x*.8];p=m.initialize();a,ga,_=m.loss(views,y,p,0);b,gb,_=m.loss([x],y,p,0)
        self.assertEqual(a,b)
        for k in p:assert_array_equal(ga[k],gb[k])

    def test_training_updates_every_parameter_family(self):
        initial=m.initialize();p,trace=m.train('shift',steps=5)
        for key in p:self.assertGreater(np.linalg.norm(p[key]-initial[key]),1e-9)
        self.assertEqual(len(trace),5);self.assertTrue(np.isfinite(trace).all())

    def test_fixed_experiment_preserves_success_and_failed_augmentations(self):
        r=m.demo()['results'];self.assertEqual(r['shift']['shifted']['accuracy'],1.)
        self.assertLess(r['none']['shifted']['accuracy'],.6);self.assertEqual(r['wrong90']['clean']['accuracy'],1.)
        self.assertEqual(r['wrong90']['rotated_with_correct_labels']['accuracy'],0.)
        self.assertEqual(r['right90']['rotated_with_correct_labels']['accuracy'],1.)
        self.assertLess(r['mixed']['shifted']['accuracy'],r['none']['shifted']['accuracy'])

    def test_invalid_inputs_and_nonfinite_values(self):
        x,y=m.dataset(2,1)
        with self.assertRaises(ValueError):m.dataset(2,1,3)
        with self.assertRaises(ValueError):m.translate(x,.2,0)
        with self.assertRaises(ValueError):m.augment(x,y,np.random.default_rng(1),'unknown')
        with self.assertRaises(ValueError):m.cross_entropy([[1,2]],np.array([.5]))
        with self.assertRaises(ValueError):m.js_loss(np.zeros((2,3)))
        with self.assertRaises(ValueError):m.forward(x,{})
        with self.assertRaises(ValueError):m.loss([x],y,m.initialize(),-1)
        with self.assertRaises(ValueError):m.mixed_views(x,np.random.default_rng(1),width=0)
        with self.assertRaises(ValueError):m.log_probabilities([[np.inf,1.]])


if __name__=='__main__':unittest.main()
