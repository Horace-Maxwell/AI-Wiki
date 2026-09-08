import unittest
import numpy as np
from numpy.testing import assert_allclose,assert_array_equal
import image_restoration as m
from test_super_resolution import difference


class RestorationChecks(unittest.TestCase):
    def test_zero_padded_convolution_and_adjoint(self):
        x=np.ones((1,3,3,1));w=np.ones((3,3,1,1));b=np.zeros(1);out,cache=m.same_convolution(x,w,b)
        expected=np.array([[4,6,4],[6,9,6],[4,6,4]])
        assert_array_equal(out[0,:,:,0],expected);assert_array_equal(m.same_vjp(np.ones_like(out),cache)[0][0,:,:,0],expected)
        x=np.random.default_rng(2).normal(size=x.shape);w=np.arange(9,dtype=float).reshape(3,3,1,1)
        out,cache=m.same_convolution(x,w,b);u=np.random.default_rng(3).normal(size=out.shape)
        self.assertAlmostEqual(float(np.sum(out*u)),float(np.sum(x*m.same_vjp(u,cache)[0])),places=12)

    def test_batch_norm_training_moments_and_constant_channel(self):
        x=np.arange(16,dtype=float).reshape(2,2,2,2);out,cache,stats=m.batch_norm(x,np.ones(2),np.zeros(2))
        assert_allclose(out.mean(axis=(0,1,2)),0,atol=1e-14)
        assert_allclose(out.var(axis=(0,1,2)),stats['variance']/(stats['variance']+1e-5),atol=1e-14)
        constant=np.ones_like(x);out,cache,_=m.batch_norm(constant,np.ones(2),np.array([.3,.4]));assert_allclose(out,np.broadcast_to([.3,.4],out.shape))
        u=np.arange(16,dtype=float).reshape(x.shape);dx,_,_=m.batch_norm_vjp(u,cache)
        assert_allclose(dx,(u-u.mean(axis=(0,1,2)))/np.sqrt(1e-5),atol=1e-10)

    def test_batch_norm_all_inputs_and_affine_parameters(self):
        rng=np.random.default_rng(1);x=rng.normal(size=(2,3,3,2));gamma=np.array([.8,1.3]);beta=np.array([.2,-.1]);u=rng.normal(size=x.shape)
        _,cache,_=m.batch_norm(x,gamma,beta);dx,dg,db=m.batch_norm_vjp(u,cache);f=lambda:float(np.sum(m.batch_norm(x,gamma,beta)[0]*u))
        for a,g in [(x,dx),(gamma,dg),(beta,db)]:assert_allclose(g,difference(f,a),atol=3e-9,rtol=1e-5)
        assert_allclose(dx.sum(axis=(0,1,2)),0,atol=1e-14)

    def test_inference_statistics_are_fixed_and_batch_independent(self):
        x=np.arange(16,dtype=float).reshape(2,2,2,2);gamma=np.array([.8,1.3]);beta=np.array([.2,-.1]);stats={'mean':np.array([3.,4.]),'variance':np.array([2.,3.])}
        out,cache,_=m.batch_norm(x,gamma,beta,stats);single=m.batch_norm(x[:1],gamma,beta,stats)[0];assert_array_equal(out[:1],single)
        u=np.arange(16,dtype=float).reshape(x.shape)/10;dx,_,_=m.batch_norm_vjp(u,cache)
        assert_allclose(dx,u*gamma/np.sqrt(stats['variance']+1e-5),atol=1e-14)
        self.assertGreater(np.linalg.norm(m.batch_norm(x,gamma,beta)[0][:1]-m.batch_norm(x[:1],gamma,beta)[0]),.1)

    def test_full_233_parameter_residual_loss_and_inputs(self):
        rng=np.random.default_rng(7);y=rng.uniform(.1,.9,(2,4,4,1));target=rng.normal(0,.08,y.shape);p=m.initialize()
        prediction,cache,_=m.forward(y,p);error=prediction-target;grad,dy=m.backward(2*error/error.size,cache)
        self.assertEqual(sum(v.size for v in p.values()),233)
        for a in cache[:2]:self.assertGreater(np.min(np.abs(a)),1e-6)
        f=lambda:float(np.mean((m.forward(y,p)[0]-target)**2))
        for key in p:assert_allclose(grad[key],difference(f,p[key]),atol=3e-9,rtol=1e-4,err_msg=key)
        assert_allclose(dy,difference(f,y),atol=3e-9,rtol=1e-4)
        assert_allclose(grad['b2'],0,atol=1e-12)  # BN cancels a uniform pre-normalization bias.

    def test_denoised_output_input_gradient_includes_identity(self):
        rng=np.random.default_rng(8);y=rng.uniform(.1,.9,(1,4,4,1));p=m.initialize();_,_,stats=m.forward(y,p);u=rng.normal(size=y.shape)
        _,cache,_=m.forward(y,p,stats);_,residual_gradient=m.backward(u,cache);dy=u-residual_gradient
        f=lambda:float(np.sum(m.denoise(y,p,stats)*u))
        assert_allclose(dy,difference(f,y),atol=2e-9,rtol=1e-5)

    def test_blur_matches_independent_spatial_circular_sum(self):
        x=np.random.default_rng(1).normal(size=(2,4,5,1));kernel=np.array([[0.,.05,.05],[.1,.35,.1],[.05,.1,.2]]);expected=np.zeros_like(x)
        for i in range(3):
            for j in range(3):expected+=kernel[i,j]*np.roll(x,(i-1,j-1),axis=(1,2))
        assert_allclose(m.blur(x,kernel),expected,atol=1e-14)
        assert_allclose(m.blur(np.ones_like(x),kernel),1,atol=1e-14)

    def test_asymmetric_blur_adjoint_is_not_forward_blur(self):
        rng=np.random.default_rng(2);x=rng.normal(size=(1,4,5,1));y=rng.normal(size=x.shape);k=np.array([[0.,.05,.05],[.1,.35,.1],[.05,.1,.2]])
        self.assertAlmostEqual(float(np.sum(m.blur(x,k)*y)),float(np.sum(x*m.blur(y,k,adjoint=True))),places=12)
        self.assertGreater(np.linalg.norm(m.blur(y,k)-m.blur(y,k,adjoint=True)),.1)
        grad=m.blur(m.blur(x,k)-y,k,adjoint=True)
        f=lambda:float(np.sum((m.blur(x,k)-y)**2)/2)
        assert_allclose(grad,difference(f,x),atol=3e-9,rtol=1e-5)

    def test_data_step_matches_dense_normal_equations(self):
        rng=np.random.default_rng(3);y=rng.normal(size=(1,4,4,1));z=rng.normal(size=y.shape);k=np.array([[0.,.1,0],[.05,.6,.05],[0,.1,.1]]);mu=.37
        basis=np.eye(16).reshape(16,4,4,1);matrix=m.blur(basis,k).reshape(16,16).T
        expected=np.linalg.solve(matrix.T@matrix+mu*np.eye(16),matrix.T@y.ravel()+mu*z.ravel())
        actual=m.data_step(y,z,k,mu);assert_allclose(actual.ravel(),expected,atol=2e-14)
        assert_allclose(m.blur(m.blur(actual,k)-y,k,True)+mu*(actual-z),0,atol=1e-14)

    def test_data_step_identity_zero_operator_and_large_penalty(self):
        y=np.random.default_rng(1).normal(size=(1,4,4,1));z=y[::-1]*.3+1
        assert_allclose(m.data_step(y,z,[[1.]],2),(y+2*z)/3,atol=1e-14)
        assert_allclose(m.data_step(y,z,[[0.]],2),z,atol=1e-14)
        assert_allclose(m.data_step(y,z,[[1.]],1e10),z,atol=5e-10)

    def test_quadratic_solution_stationarity_and_constant_preservation(self):
        y=np.random.default_rng(9).normal(size=(2,4,5,1));k=np.array([[0.,.1,0],[.1,.5,.1],[.1,.1,0]]);weight=.02
        x=m.quadratic_restore(y,k,weight);lap=4*x-np.roll(x,1,1)-np.roll(x,-1,1)-np.roll(x,1,2)-np.roll(x,-1,2)
        assert_allclose(m.blur(m.blur(x,k)-y,k,True)+weight*lap,0,atol=1e-13)
        assert_allclose(m.quadratic_restore(np.ones_like(y),k,weight),1,atol=1e-14)
        with self.assertRaises(ValueError):m.quadratic_restore(y,[[0.]],weight)

    def test_training_calibration_and_test_image_separation(self):
        p,stats,clean,history=m.train();calibration=clean+np.random.default_rng(43).normal(0,.08,clean.shape)
        _,_,expected=m.forward(calibration,p)
        for key in stats:assert_array_equal(stats[key],expected[key])
        test=m.dataset(8,61);self.assertFalse(any(np.array_equal(a,b) for a in clean for b in test))
        batch=m.denoise(test,p,stats);single=m.denoise(test[:1],p,stats);assert_allclose(batch[:1],single,atol=1e-14)
        self.assertLess(history[-1],history[0]/3)

    def test_deblurring_and_denoising_metrics_preserve_baseline_failures(self):
        out=m.demo();self.assertEqual(out['parameters'],233)
        self.assertLess(out['denoised']['mse'],out['noisy']['mse']/3)
        self.assertLess(out['learned_plugin']['mse'],out['blurred_noisy']['mse'])
        self.assertGreater(out['quadratic_prior']['mse'],out['blurred_noisy']['mse'])
        # Improved clean-image error does not require a monotonically falling data residual.
        self.assertGreater(out['plugin_data_residual_first_last'][1],out['plugin_data_residual_first_last'][0])

    def test_small_denoiser_jacobian_matches_finite_differences_and_is_not_symmetric(self):
        p,stats,_,_=m.train();y=np.random.default_rng(65).uniform(.1,.9,(1,4,4,1))
        jacobian=m.denoiser_jacobian(y,p,stats)
        numerical=np.stack([difference(lambda i=i:float(m.denoise(y,p,stats).ravel()[i]),y).ravel() for i in range(y.size)])
        assert_allclose(jacobian,numerical,atol=3e-9,rtol=1e-5)
        self.assertGreater(np.max(np.abs(jacobian-jacobian.T)),.01)
        with self.assertRaises(ValueError):m.denoiser_jacobian(np.zeros((1,12,12,1)),p,stats)

    def test_invalid_norm_statistics_shapes_and_operators(self):
        with self.assertRaises(ValueError):m.batch_norm(1.,[1.],[0.])
        with self.assertRaises(ValueError):m.batch_norm(np.ones((1,2,2,1)),[1.],[0.],{'mean':[0.],'variance':[-1.]})
        with self.assertRaises(ValueError):m.transfer(np.ones((2,2)),(4,4))
        with self.assertRaises(ValueError):m.transfer(np.ones((5,5)),(4,4))
        with self.assertRaises(ValueError):m.data_step(np.ones((1,4,4,1)),np.zeros((1,1,1,1)),[[1.]],.3)
        with self.assertRaises(ValueError):m.data_step(np.ones((1,4,4,1)),np.ones((1,4,4,1)),[[1.]],0)
        with self.assertRaises(ValueError):m.quadratic_restore(np.ones((1,4,4,1)),[[1.]],0)
        with self.assertRaises(ValueError):m.train(sigma=-.1)
        with self.assertRaises(ValueError):m.learned_restore(np.ones((1,4,4,1)),[[1.]],m.initialize(),{},steps=0)


if __name__=='__main__':unittest.main()
