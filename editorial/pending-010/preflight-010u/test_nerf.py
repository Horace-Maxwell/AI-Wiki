import unittest
import numpy as np
from numpy.testing import assert_allclose,assert_array_equal
import nerf as m


def difference(f,a,eps=1e-6):
    result=np.empty_like(a)
    for index in np.ndindex(a.shape):
        old=a[index].copy();a[index]=old+eps;hi=f();a[index]=old-eps;lo=f();a[index]=old;result[index]=(hi-lo)/(2*eps)
    return result


class NerfChecks(unittest.TestCase):
    def test_sigmoid_extremes_and_encoding_values(self):
        assert_allclose(m.sigmoid(np.array([-1000.,0,1000])),[0,.5,1])
        x=np.array([[.5,0,-.5]]);encoded,_=m.encode(x,1)
        assert_allclose(encoded,[[.5,0,-.5,1,0,-1,0,1,0]],atol=1e-15)
        assert_array_equal(m.encode(x,0)[0],x)

    def test_encoding_vjp_all_six_coordinates(self):
        x=np.array([[.2,.4,-.3],[.6,-.1,.8]]);rng=np.random.default_rng(3)
        values,cache=m.encode(x,3);u=rng.normal(size=values.shape)
        assert_allclose(m.encode_vjp(u,cache),difference(lambda:float(np.sum(m.encode(x,3)[0]*u)),x),atol=1e-7)

    def test_density_direction_independence_and_color_dependence(self):
        x=np.array([[.2,.1,0],[-.1,.3,0]]);p=m.initialize();a=np.array([[1.,0,0],[1,0,0]]);b=np.array([[0.,1,0],[0,1,0]])
        sa,ca,_=m.field(x,a,p);sb,cb,_=m.field(x,b,p)
        assert_array_equal(sa,sb);self.assertGreater(np.max(np.abs(ca-cb)),1e-3)
        assert_allclose(m.field(x,7*a,p)[1],ca,atol=1e-15)

    def test_all_85_field_parameters_and_twelve_inputs(self):
        p=m.initialize(hidden=3,position_levels=1,direction_levels=1,seed=8)
        x=np.array([[.1,.2,-.3],[-.2,.1,.4]]);d=np.array([[.5,.2,1.],[-.3,.4,.8]])
        ds=np.array([.7,-.2]);dc=np.array([[.3,-.5,.6],[-.2,.1,.4]])
        _,_,cache=m.field(x,d,p);g,dx,dd=m.field_vjp(ds,dc,cache)
        def objective():
            s,c,_=m.field(x,d,p);return float(s@ds+np.sum(c*dc))
        self.assertEqual(sum(v.size for v in p.values()),85)
        for key in p:assert_allclose(g[key],difference(objective,p[key]),atol=2e-9,rtol=2e-5,err_msg=key)
        assert_allclose(dx,difference(objective,x),atol=2e-9,rtol=2e-5)
        assert_allclose(dd,difference(objective,d),atol=2e-9,rtol=2e-5)

    def test_density_only_has_no_direction_gradient(self):
        p=m.initialize();x=np.array([[.1,.2,.3]]);d=np.array([[.2,.1,.7]])
        _,_,cache=m.field(x,d,p);_,_,dd=m.field_vjp(np.ones(1),np.zeros((1,3)),cache)
        assert_array_equal(dd,np.zeros_like(d))

    def test_closed_form_two_layer_background(self):
        sigma=np.full((1,2),np.log(2));color=np.array([[[1.,0,0],[0,0,1]]])
        rgb,w,_=m.composite(sigma,color,np.ones((1,2)),np.ones(3))
        assert_allclose(w,[[.5,.25]],atol=1e-15);assert_allclose(rgb,[[.75,.25,.5]],atol=1e-15)

    def test_constant_medium_is_exact_for_any_partition(self):
        sigma=np.full((1,3),.7);color=np.broadcast_to([.2,.4,.8],(1,3,3));distance=np.array([[.2,1.3,2.]])
        b=np.array([1.,.8,.6]);rgb,w,cache=m.composite(sigma,color,distance,b)
        trans=np.exp(-.7*3.5);expected=(1-trans)*color[0,0]+trans*b
        assert_allclose(rgb[0],expected,atol=1e-15);assert_allclose(w.sum(axis=1)+cache[7],1,atol=1e-15)

    def test_transparent_medium_and_opaque_first_sample(self):
        color=np.array([[[.2,.4,.6],[.8,.1,.3]]]);b=np.ones(3)
        rgb,w,_=m.composite(np.zeros((1,2)),color,np.ones((1,2)),b)
        assert_array_equal(rgb,b[None]);assert_array_equal(w,[[0,0]])
        rgb,w,cache=m.composite(np.array([[1000.,2]]),color,np.ones((1,2)),b)
        assert_allclose(rgb,color[:,0]);assert_array_equal(w,[[1,0]])
        gradients=m.composite_vjp(np.ones((1,3)),cache)
        for g in gradients:self.assertTrue(np.isfinite(g).all())

    def test_tiny_opacity_uses_expm1(self):
        _,w,_=m.composite(np.array([[1e-14]]),np.ones((1,1,3)),np.ones((1,1)),np.zeros(3))
        self.assertGreater(w[0,0],0);self.assertAlmostEqual(w[0,0]/1e-14,1,places=12)

    def test_all_compositor_density_color_distance_background_derivatives(self):
        sigma=np.array([[.4,.8,.2],[.9,.1,.5]]);distance=np.array([[.3,.7,.4],[.8,.6,.2]])
        color=np.random.default_rng(2).uniform(.1,.9,(2,3,3));b=np.array([.2,.3,.4]);u=np.array([[.3,-.2,.7],[-.4,.6,.1]])
        _,_,cache=m.composite(sigma,color,distance,b);grads=m.composite_vjp(u,cache)
        f=lambda:float(np.sum(m.composite(sigma,color,distance,b)[0]*u))
        self.assertEqual(sigma.size+color.size+distance.size+b.size,33)
        for a,g in zip([sigma,color,distance,b],grads):assert_allclose(g,difference(f,a),atol=2e-9,rtol=1e-5)

    def test_optical_thickness_scaling_and_order_matters(self):
        s=np.array([[.5,1.2]]);c=np.array([[[1.,0,0],[0,0,1]]]);delta=np.array([[.4,.7]])
        a=m.composite(s,c,delta,np.ones(3))[0]
        assert_allclose(m.composite(s*3,c,delta/3,np.ones(3))[0],a,atol=1e-15)
        self.assertGreater(np.linalg.norm(m.composite(s[:,::-1],c[:,::-1],delta[:,::-1],np.ones(3))[0]-a),.01)

    def test_stratified_cells_cover_the_entire_interval(self):
        t=m.stratified(3,5,.5,3.5,np.random.default_rng(9));edges,width=m.cells(t,.5,3.5)
        assert_allclose(width.sum(axis=1),3);assert_array_equal(edges[:,0],.5);assert_array_equal(edges[:,-1],3.5)
        self.assertTrue((width>0).all());self.assertTrue((np.diff(t,axis=1)>0).all())
        assert_allclose(m.stratified(1,2,0,2),[[.5,1.5]])

    def test_pdf_zero_weights_mean_equal_bin_mass(self):
        edges=np.array([[0.,1,3]]);zero=np.zeros((1,2))
        samples=m.sample_pdf(edges,zero,4)
        assert_allclose(samples,[[.25,.75,1.5,2.5]],atol=1e-15)
        self.assertFalse(np.allclose(samples,[[.375,1.125,1.875,2.625]]))

    def test_pdf_concentrates_mass_and_does_not_mutate_weights(self):
        e=np.array([[0.,1,2]]);w=np.array([[1.,0]]);old=w.copy()
        t=m.sample_pdf(e,w,8);self.assertTrue((t<1).all());assert_array_equal(w,old)
        assert_array_equal(m.sample_pdf(e,w,10,np.random.default_rng(7)),m.sample_pdf(e,w,10,np.random.default_rng(7)))
        self.assertTrue(np.isfinite(m.sample_pdf(e,np.full((1,2),1e308),4)).all())

    def test_nonunit_ray_reparameterization_preserves_the_image(self):
        o=np.array([[0.,0,2],[.1,0,2]]);d=np.array([[.1,.2,-1],[.2,.1,-1.]])
        t=m.stratified(2,8,.5,3.);p=m.initialize()
        a=m.render(o.tolist(),d.tolist(),t,p,.5,3.,np.ones(3))[0]
        b=m.render(o,d*4,t/4,p,.5/4,3./4,np.ones(3))[0]
        assert_allclose(a,b,atol=1e-14)

    def test_85_parameter_loss_gradient_at_fixed_sample_positions(self):
        p=m.initialize(hidden=3,position_levels=1,direction_levels=1,seed=7)
        o,d=m.camera_rays(.2,size=2);samples=m.stratified(4,5,.7,3.8);target=np.full((4,3),.4)
        predicted,_,_,cache=m.render(o,d,samples,p,.7,3.8,np.ones(3));loss,g=m.ray_loss(target,cache,predicted)
        f=lambda:float(np.mean((m.render(o,d,samples,p,.7,3.8,np.ones(3))[0]-target)**2))
        for key in p:assert_allclose(g[key],difference(f,p[key]),atol=2e-9,rtol=2e-5,err_msg=key)

    def test_hierarchy_sorted_and_in_bounds(self):
        o,d=m.camera_rays(.1,size=2);a,b,ca,cb,merged=m.hierarchical(o,d,m.initialize(),m.initialize(seed=2))
        self.assertEqual(merged.shape,(4,24));self.assertTrue((np.diff(merged,axis=1)>=0).all())
        self.assertTrue((merged>=.7).all() and (merged<=3.8).all());self.assertEqual(a.shape,b.shape)

    def test_known_camera_rays_point_toward_scene(self):
        o,d=m.camera_rays(0,size=3)
        assert_allclose(np.linalg.norm(d,axis=1),1,atol=1e-15)
        assert_allclose(d[4],-o[4]/np.linalg.norm(o[4]),atol=1e-15)
        self.assertGreater(d[3,2],d[5,2])

    def test_training_improves_train_and_heldout_vs_baseline(self):
        result=m.demo()
        self.assertEqual(result['parameters_per_network'],427)
        self.assertLess(result['final_train_fine_mse'],result['initial_train_fine_mse']/10)
        self.assertLess(result['heldout_fine_mse'],result['training_mean_rgb_baseline_mse']/5)
        self.assertAlmostEqual(result['heldout_psnr'],-10*np.log10(result['heldout_fine_mse']))
        train=m.dataset([0,1.7,3.4,5.1]);test=m.dataset([.8,4.2])
        self.assertFalse(any(np.allclose(a,b) for a in train[0] for b in test[0]))

    def test_invalid_numeric_bounds_and_shapes(self):
        for n in [True,0,1.5]:
            with self.assertRaises(ValueError):m.stratified(1,n,0,1)
        with self.assertRaises(ValueError):m.unit_vectors([[0.,0,0]])
        with self.assertRaises(ValueError):m.field([[0.,0,0]],[[1.,0,0]],{})
        with self.assertRaises(ValueError):m.cells([[.7,.2]],0,1)
        with self.assertRaises(ValueError):m.cells([[.1,1.2]],0,1)
        with self.assertRaises(ValueError):m.sample_pdf([[0.,0,1]],[[.2,.3]],2)
        with self.assertRaises(ValueError):m.sample_pdf([[0.,1,2]],[[.2,-.3]],2)
        with self.assertRaises(ValueError):m.composite([[-1.]],[[[0.,0,0]]],[[1.]],np.ones(3))
        with self.assertRaises(ValueError):m.composite([[1.]],[[[0.,0,0]]],[[-1.]],np.ones(3))
        with self.assertRaises(ValueError):m.composite([[np.inf]],[[[0.,0,0]]],[[1.]],np.ones(3))
        with self.assertRaises(ValueError):m.composite([[1e308]],[[[0.,0,0]]],[[1e308]],np.ones(3))


if __name__=='__main__':unittest.main()
