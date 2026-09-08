import unittest
import numpy as np
from numpy.testing import assert_allclose,assert_array_equal
import super_resolution as m


def difference(f,a,eps=1e-6):
    result=np.empty_like(a)
    for index in np.ndindex(a.shape):
        old=a[index].copy()
        try:
            a[index]=old+eps;hi=f();a[index]=old-eps;lo=f();result[index]=(hi-lo)/(2*eps)
        finally:a[index]=old
    return result


class SuperResolutionChecks(unittest.TestCase):
    def test_block_average_by_hand_and_adjoint_identity(self):
        x=np.arange(16,dtype=float).reshape(1,4,4,1);actual=m.downsample(x)
        assert_allclose(actual.ravel(),[2.5,4.5,10.5,12.5])
        y=np.array([1.,-2.,.5,3.]).reshape(1,2,2,1)
        self.assertAlmostEqual(float(np.sum(actual*y)),float(np.sum(x*m.downsample_adjoint(y))))

    def test_checkerboard_nullspace_is_a_real_ambiguity(self):
        checker=(-1.)**np.indices((12,12)).sum(axis=0)
        pair=np.stack([.5+.1*checker,.5-.1*checker])[:,:,:,None]
        self.assertGreater(np.max(np.abs(pair[0]-pair[1])),.19)
        assert_array_equal(m.downsample(pair)[0],m.downsample(pair)[1])
        self.assertAlmostEqual(float(np.mean((pair-.5)**2)),.01)

    def test_interpolation_preserves_constants_and_scale_one(self):
        x=np.random.default_rng(1).uniform(size=(2,3,4,2))
        for kind in ['nearest','linear','cubic']:
            assert_allclose(m.resize(np.full_like(x,.7),2,kind)[0],.7,atol=1e-14)
            assert_allclose(m.resize(x,1,kind)[0],x,atol=1e-14)
            assert_allclose(m.resize_matrix(3,2,kind).sum(axis=1),1,atol=1e-14)

    def test_half_pixel_phase_and_repeated_boundary_weights(self):
        linear=m.resize_matrix(2,2,'linear');assert_allclose(linear,[[1,0],[.75,.25],[.25,.75],[0,1]])
        cubic=m.resize_matrix(2,2,'cubic');assert_allclose(cubic,[[1.0703125,-.0703125],[.796875,.203125],[.203125,.796875],[-.0703125,1.0703125]])
        nearest=m.resize_matrix(2,2,'nearest');assert_array_equal(nearest,[[1,0],[1,0],[0,1],[0,1]])

    def test_cubic_overshoot_not_silently_clipped(self):
        image=np.array([0.,1.]).reshape(1,1,2,1);up,_=m.resize(image)
        self.assertLess(up.min(),0);self.assertGreater(up.max(),1)
        assert_allclose(m.cubic_kernel(np.array([0.,1.,2.,3.])),[1,0,0,0])

    def test_resize_vjp_all_twelve_inputs_and_linear_adjoint(self):
        x=np.random.default_rng(2).uniform(size=(1,3,4,1))
        for kind in ['linear','cubic']:
            y,cache=m.resize(x,2,kind);u=np.random.default_rng(4).normal(size=y.shape);g=m.resize_vjp(u,cache)
            self.assertAlmostEqual(float(np.sum(y*u)),float(np.sum(x*g)),places=12)
            assert_allclose(g,difference(lambda:float(np.sum(m.resize(x,2,kind)[0]*u)),x),atol=2e-9,rtol=1e-6)

    def test_convolution_matches_independent_loops(self):
        rng=np.random.default_rng(7);x=rng.normal(size=(2,4,5,2));w=rng.normal(size=(2,3,2,3));b=rng.normal(size=3)
        out,_=m.convolve(x,w,b);expected=np.zeros_like(out)
        for n in range(2):
            for i in range(3):
                for j in range(3):
                    for c in range(3):expected[n,i,j,c]=np.sum(x[n,i:i+2,j:j+3]*w[:,:,:,c])+b[c]
        assert_allclose(out,expected,atol=2e-14)

    def test_convolution_vjp_every_input_weight_and_bias(self):
        rng=np.random.default_rng(9);x=rng.normal(size=(1,3,4,2));w=rng.normal(size=(2,2,2,2));b=rng.normal(size=2)
        out,cache=m.convolve(x,w,b);u=rng.normal(size=out.shape);dx,dw,db=m.convolve_vjp(u,cache)
        f=lambda:float(np.sum(m.convolve(x,w,b)[0]*u))
        for array,gradient in [(x,dx),(w,dw),(b,db)]:assert_allclose(gradient,difference(f,array),atol=2e-8,rtol=1e-6)

    def test_full_157_parameter_loss_gradient_and_input(self):
        rng=np.random.default_rng(13);x=rng.uniform(.2,.8,(1,6,6,1));p=m.initialize();target=rng.uniform(.2,.8,(1,2,2,1))
        value,grad,dx=m.loss(x,target,p);self.assertEqual(sum(v.size for v in p.values()),157)
        _,cache=m.forward(x,p)
        for preactivation in cache[:2]:self.assertGreater(np.min(np.abs(preactivation)),1e-5)
        for key in p:assert_allclose(grad[key],difference(lambda:m.loss(x,target,p)[0],p[key]),atol=2e-9,rtol=5e-5,err_msg=key)
        assert_allclose(dx,difference(lambda:m.loss(x,target,p)[0],x),atol=2e-9,rtol=5e-5)

    def test_valid_crop_aligns_prediction_target_and_baselines(self):
        hr=m.dataset(2,8);up=m.resize(m.downsample(hr))[0];out,_=m.forward(up,m.initialize())
        self.assertEqual(out.shape,(2,8,8,1));self.assertEqual(out.shape,m.center_crop(hr).shape)
        assert_array_equal(m.center_crop(hr),hr[:,2:10,2:10]);assert_array_equal(m.center_crop(hr,0),hr)

    def test_receptive_field_is_five_by_five(self):
        p=m.initialize();x=np.full((1,8,8,1),.5);out,cache=m.forward(x,p);u=np.zeros_like(out);u[0,1,1]=1;_,dx=m.backward(u,cache)
        mask=np.zeros((8,8),bool);mask[1:6,1:6]=True
        assert_array_equal(dx[0,:,:,0][~mask],0);self.assertGreater(np.linalg.norm(dx[0,:,:,0][mask]),0)

    def test_zero_relu_uses_declared_zero_derivative(self):
        p=m.initialize();p['w1'][:]=0;p['b1'][:]=0;x=np.ones((1,6,6,1));out,cache=m.forward(x,p);grad,dx=m.backward(np.ones_like(out),cache)
        assert_array_equal(grad['w1'],0);assert_array_equal(grad['b1'],0);assert_array_equal(dx,0)

    def test_global_and_mean_image_psnr_are_different_aggregations(self):
        target=np.zeros((2,1,1,1));pred=np.array([.1,.2]).reshape(target.shape);score=m.metrics(pred,target)
        self.assertAlmostEqual(score['mse'],.025);self.assertAlmostEqual(score['psnr_from_global_mse'],-10*np.log10(.025))
        self.assertAlmostEqual(score['mean_image_psnr'],(-10*np.log10(.01)-10*np.log10(.04))/2)
        self.assertGreater(score['mean_image_psnr'],score['psnr_from_global_mse'])
        self.assertTrue(np.isinf(m.metrics(target,target)['psnr_from_global_mse']))

    def test_metrics_keep_raw_prediction_and_reject_broadcasting(self):
        x=np.full((1,2,2,1),1.2);target=np.ones_like(x);self.assertAlmostEqual(m.metrics(x,target)['mse'],.04)
        with self.assertRaises(ValueError):m.metrics(x,np.ones((1,1,1,1)))

    def test_training_and_baselines_are_reported_honestly(self):
        result=m.demo();self.assertEqual(result['parameters'],157);self.assertEqual(result['evaluated_size'],8)
        self.assertLess(result['final_train_mse'],result['initial_train_mse']/50)
        self.assertLess(result['learned']['mse'],result['nearest']['mse'])
        # The bicubic baseline wins on this particular synthetic split; preserve that result.
        self.assertGreater(result['learned']['mse'],result['cubic']['mse'])
        train=m.dataset(24,10);test=m.dataset(8,29);self.assertFalse(any(np.array_equal(a,b) for a in train for b in test))
        p,_,_=m.train();initial=m.initialize()
        for key in p:self.assertGreater(np.linalg.norm(p[key]-initial[key]),1e-6,key)

    def test_invalid_shapes_counts_and_ranges(self):
        x=np.zeros((1,6,6,1))
        for scale in [0,True,1.5]:
            with self.assertRaises(ValueError):m.downsample(x,scale)
        with self.assertRaises(ValueError):m.downsample(np.zeros((1,5,6,1)))
        with self.assertRaises(ValueError):m.resize(x,kind='invented')
        with self.assertRaises(ValueError):m.center_crop(x,3)
        with self.assertRaises(ValueError):m.convolve(x,np.zeros((7,7,1,2)),np.zeros(2))
        with self.assertRaises(ValueError):m.dataset(2,1,size=7)
        with self.assertRaises(ValueError):m.train(steps=0)
        with self.assertRaises(ValueError):m.train(rate=float('nan'))
        with self.assertRaises(ValueError):m.forward(x,{})
        with self.assertRaises(ValueError):m.metrics(x,x+np.nan)


if __name__=='__main__':unittest.main()
