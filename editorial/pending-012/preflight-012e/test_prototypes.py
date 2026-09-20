"""Independent probabilities, derivatives, geometry and boundary checks for six models."""
import unittest
import numpy as np
from numpy.testing import assert_allclose as close
import classifier_free_guidance as c
import latent_diffusion as l
import diffusion_transformers as d
import flow_matching as f
import rectified_flow as r
import consistency_models as m

def fd(fn,theta,h=1e-6):
    theta=np.asarray(theta,float);out=np.zeros_like(theta)
    for index in np.ndindex(theta.shape):
        delta=np.zeros_like(theta);delta[index]=h;out[index]=(fn(theta+delta)-fn(theta-delta))/(2*h)
    return out

class CFG(unittest.TestCase):
    def test_exact_score_spatial_derivative(self):
        x=np.linspace(-3,3,17);h=1e-5
        for scale in [0,1,3,7]:close(c.scores(x,scale),(c.potential(x+h,scale)-c.potential(x-h,scale))/(2*h),atol=1e-8)
    def test_implicit_classifier_bayes_identity(self):
        x=np.linspace(-3,3,15);h=1e-5
        classifier=lambda x:c.log_densities(x)[0]-c.log_densities(x)[1]-np.log(2)
        close((classifier(x+h)-classifier(x-h))/(2*h),c.scores(x,1)-c.scores(x,0),atol=1e-9)
    def test_unconditional_mixture_moments(self):
        out=c.moments(0);close([out['mean'],out['variance'],out['log_normalizer']],[0,1.125,0],atol=1e-12)
    def test_unit_scale_conditional_gaussian(self):
        out=c.moments(1);close([out['mean'],out['variance'],out['log_normalizer']],[np.sqrt(.5),.625,0],atol=1e-12)
    def test_quadrature_resolution_and_tail(self):
        for scale in [3,7]:
            x=c.moments(scale);y=c.moments(scale,512,12)
            close([x[k] for k in ['mean','variance','log_normalizer']],[y[k] for k in ['mean','variance','log_normalizer']],atol=1e-11)
    def test_guidance_deforms_distribution_not_just_translates(self):
        a,b=c.moments(1),c.moments(7);self.assertGreater(b['mean'],a['mean']);self.assertLess(b['variance'],a['variance']);self.assertLess(b['mass_negative'],a['mass_negative'])
    def test_noise_convention_s_equals_one_plus_w(self):
        u=np.array([.2,-.3]);v=np.array([.8,.5]);w=2.
        close(c.blend_noise(u,v,1+w),(1+w)*v-w*u);close(c.blend_noise(u,v,0),u);close(c.blend_noise(u,v,1),v)
    def test_invalid_inputs(self):
        for scale in [-1,np.nan,13]:
            with self.assertRaises(ValueError):c.scores([0],scale)
        with self.assertRaises(ValueError):c.blend_noise([1],[1,2],1)
        with self.assertRaises(ValueError):c.moments(1,order=2)

class LatentDiffusion(unittest.TestCase):
    def test_population_eigensystem_and_codec(self):
        close(l.Q.T@l.Q,np.eye(4));close(l.COV@l.Q,l.Q*l.EIGEN)
        b,v,scale=l.codec();close(b.T@b,np.eye(2),atol=1e-14);close(v,[4,1]);self.assertAlmostEqual(scale**2,.4)
    def test_rank_reconstruction_error_is_discarded_variance(self):
        for rank in [1,2,3,4]:
            b,_,_=l.codec(rank);p=b@b.T;self.assertAlmostEqual(np.trace((np.eye(4)-p)@l.COV),l.EIGEN[rank:].sum())
    def test_roundtrip_only_preserves_retained_subspace(self):
        x=np.array([[1,2,3,4],[-1,.5,2,0.]])
        for rank in [2,4]:
            b,_,_=l.codec(rank);close(l.decode(l.encode(x,rank),rank),l.MEAN+(x-l.MEAN)@b@b.T,atol=1e-14)
        self.assertGreater(np.linalg.norm(l.decode(l.encode(x))-x),.1)
    def test_scalar_rescaling_is_not_whitening(self):
        _,v,s=l.codec();close(v*s*s,[1.6,.4]);self.assertAlmostEqual(np.mean(v*s*s),1);self.assertNotAlmostEqual(v[0]*s*s,1)
    def test_wrong_decoder_scale(self):
        z=np.array([[1.,2.],[-.3,.8]]);s=l.codec()[2]
        close(l.decode(z,undo_scale=False)-l.MEAN,s*(l.decode(z)-l.MEAN),atol=1e-14)
    def test_exact_reverse_sampler_moments(self):
        z=l.latent_sample();v=l.codec()[1]*l.codec()[2]**2;n=len(z)
        self.assertTrue(np.all(abs(z.mean(axis=0))<5*np.sqrt(v/n)))
        self.assertTrue(np.all(abs(z.var(axis=0)-v)<5*v*np.sqrt(2/(n-1))))
    def test_attention_hand_calculation(self):
        y,w=l.attention([[1.,0]],[[1.,0],[0.,1]],np.eye(2),np.eye(2),np.eye(2));p=np.exp(1/np.sqrt(2));close(w,[[p/(1+p),1/(1+p)]]);close(y,w)
    def test_invalid_codec_and_image_shape(self):
        for rank in [0,5,True]:
            with self.assertRaises(ValueError):l.codec(rank)
        with self.assertRaises(ValueError):l.encode([[1,2]])
        with self.assertRaises(ValueError):l.decode([[1,2,3]])

class DiT(unittest.TestCase):
    def test_patch_order_and_inverse(self):
        x=np.arange(16.).reshape(1,4,4,1);patch=d.patchify(x);close(patch[0,0],[0,1,4,5]);close(patch[0,3],[10,11,14,15]);close(d.unpatchify(patch),x)
    def test_channel_order_is_preserved(self):
        x=np.arange(32.).reshape(1,4,4,2);close(d.unpatchify(d.patchify(x),channels=2),x)
    def test_zero_gate_is_identity(self):
        x=np.random.default_rng(1).normal(size=(2,4,4));y,a=d.block(x,np.ones((2,4)),d.weights(),True);close(y,x,atol=0,rtol=0);close(a.sum(axis=-1),1)
    def test_attention_constant_values_and_permutation(self):
        x=np.ones((1,4,4));c=np.ones((1,4));y,a=d.block(x,c,d.weights());close(a,np.ones((1,4,4))/4);close(y,y[:,[2,0,3,1]])
        x=np.arange(16.).reshape(1,4,4);order=[2,0,3,1];y,_=d.block(x,c,d.weights());permuted,_=d.block(x[:,order],c,d.weights());close(permuted,y[:,order])
    def test_all_sixteen_readout_gradients(self):
        theta,h,target,_=d.experiment();theta=theta+.03;close(d.readout_objective(theta,h,target)[1],fd(lambda p:d.readout_objective(p,h,target)[0],theta),atol=1e-9)
    def test_readout_matches_independent_least_squares(self):
        theta,h,target,loss=d.experiment();x=h.reshape(-1,4);y=target.reshape(-1,4);opt=np.linalg.lstsq(x,y,rcond=None)[0]
        close(x@theta,x@opt,atol=1e-10);self.assertLess(loss[-1],loss[0]);self.assertGreater(loss[-1],0)
    def test_noise_and_variance_head_layout(self):
        theta,h,_,_=d.experiment();noise=h@theta
        # Pixel-channel packing must interleave the two heads before unpatchifying.
        output=d.decode_heads(h,theta)
        close(output[...,0:1],d.unpatchify(noise));close(output[...,1],0)
    def test_patch_cost_and_invalid_shapes(self):
        r=d.demo()['patch_cost'];self.assertEqual(r['4']['tokens']/r['8']['tokens'],4);self.assertEqual(r['4']['attention_pairs']/r['8']['attention_pairs'],16)
        with self.assertRaises(ValueError):d.patchify(np.zeros((1,4,4,1)),3)
        with self.assertRaises(ValueError):d.unpatchify(np.zeros((1,3,4)))

class FlowMatching(unittest.TestCase):
    def test_path_mean_and_variance(self):
        x,u,w=f.training_data();mean,var=f.path(f.TIMES);close(x@w,mean,atol=1e-15);close((x*x)@w-mean**2,var,atol=1e-14)
    def test_conditional_target_derivative(self):
        x0=.3;x1=-.8;t=.4;h=1e-6;path=lambda t:(1-.9*t)*x0+t*x1
        self.assertAlmostEqual((path(t+h)-path(t-h))/(2*h),x1-.9*x0)
    def test_all_thirty_four_gradients(self):
        theta=np.random.default_rng(1).normal(0,.2,(17,2));data=f.training_data();close(f.objective(theta,data)[1],fd(lambda p:f.objective(p,data)[0],theta),atol=1e-9)
    def test_regression_and_independent_conditional_covariance(self):
        theta,_=f.train();close(theta,f.oracle(f.TIMES),atol=1e-12);x,u,w=f.training_data()
        for i,t in enumerate(f.TIMES):
            design=np.column_stack([x[i],np.ones(25)]);opt=np.linalg.solve(design.T@(w[:,None]*design),design.T@(w*u));close(theta[i],opt,atol=1e-12)
    def test_cfm_fm_gradient_identity_and_constant(self):
        x,u,w=f.training_data();c=f.oracle(f.TIMES);oracle=c[:,0,None]*x+c[:,1,None];theta=np.ones((17,2))*.2
        cf,g1=f.objective(theta,(x,u,w));fm,g2=f.objective(theta,(x,u,w),oracle);close(g1,g2,atol=1e-15)
        t=f.TIMES;a=1-.9*t;cov=t*.49-.9*a;v=a*a+.49*t*t
        self.assertAlmostEqual(cf-fm,np.mean(.49+.9**2-cov*cov/v))
    def test_exact_marginal_flow_solves_velocity(self):
        z=np.array([-2.,.3,1.2]);t=.4;h=1e-5
        exact=lambda t:f.path(t)[0]+np.sqrt(f.path(t)[1])*z
        close((exact(t+h)-exact(t-h))/(2*h),f.velocity(exact(t),t),atol=1e-9)
    def test_solver_error_vs_representation_error(self):
        out=f.demo();self.assertLess(out['oracle_errors']['64'],out['oracle_errors']['4']);self.assertLess(out['oracle_errors']['64'],1e-7)
        self.assertGreater(out['fitted_errors']['256'],.002);self.assertAlmostEqual(out['fitted_errors']['64'],out['fitted_errors']['256'],places=7)
    def test_nonzero_terminal_noise(self):
        self.assertAlmostEqual(f.path(1)[1],.5);self.assertAlmostEqual(f.path(1)[1]-.49,.1**2)
    def test_bounds(self):
        for t in [-.1,1.1,np.nan]:
            with self.assertRaises(ValueError):f.path(t)
        with self.assertRaises(ValueError):f.solve([1],0)

class RectifiedFlow(unittest.TestCase):
    def test_marginal_flow_velocity_derivative(self):
        z=np.array([-2.,0.,1.]);h=1e-5
        for reflow in [False,True]:
            t=.4;close((r.exact(z,t+h,reflow)-r.exact(z,t-h,reflow))/(2*h),r.field(r.exact(z,t,reflow),t,reflow),atol=1e-9)
    def test_field_is_conditional_regression(self):
        x=np.array([-2.,.1,1.5])
        for t in [0,.2,.5,1]:
            for reflow in [False,True]:
                c,_=r.fitted_field(t,reflow);close(c[0]*x+c[1],r.field(x,t,reflow),atol=1e-13)
    def test_one_step_collapse_and_reflow(self):
        x=np.linspace(-2,2,17);close(r.euler(x,1),2);close(r.euler(x,1,True),2+.6*x,atol=1e-15)
    def test_endpoint_marginals_same_but_coupling_changes(self):
        x=np.array([-2.,0.,2.]);close(r.exact(x),r.exact(x,reflow=True));self.assertGreater(np.linalg.norm(r.exact(x,.5)-r.exact(x,.5,True)),.1)
    def test_convex_quadratic_cost_by_coupling_moments(self):
        before=2**2+1+.6**2;after=2**2+1+.6**2-2*.6;self.assertAlmostEqual(before,5.36);self.assertAlmostEqual(after,4.16);self.assertLess(after,before)
    def test_reflow_regression_residual(self):
        for t in [0,.25,.5,.75,1]:
            self.assertGreater(r.fitted_field(t)[1],.3);self.assertLess(r.fitted_field(t,True)[1],1e-25)
    def test_original_solver_convergence(self):
        x=np.array([-2.,0.,2.]);errors=[np.max(abs(r.euler(x,n)-r.exact(x))) for n in [1,4,16,64]];self.assertTrue(np.all(np.diff(errors)<0))
    def test_bounds(self):
        with self.assertRaises(ValueError):r.field([0],-.1)
        with self.assertRaises(ValueError):r.euler([0],True)

class Consistency(unittest.TestCase):
    def test_boundary_fixed_for_arbitrary_parameters(self):
        theta=np.random.default_rng(5).normal(size=(8,2));x=np.array([-2.,.3,1.5]);close(m.model(x,m.EPS,theta),x,atol=0,rtol=0)
    def test_oracle_constant_along_trajectory(self):
        x=np.array([-2.,.3,1.5]);start=.7+np.sqrt(.36+4)*x
        for t in [.1,.4,1.,2.]:
            xt=.7+np.sqrt(.36+t*t)*x;a,b=m.coefficients(t);close(a*xt+b,.7+np.sqrt(.37)*x,atol=1e-15)
    def test_all_sixteen_online_gradients_stopped_target(self):
        rng=np.random.default_rng(4);theta=rng.normal(size=(8,2));target=rng.normal(size=(8,2));dataset=m.data();close(m.objective(theta,target,dataset)[1],fd(lambda p:m.objective(p,target,dataset)[0],theta),atol=2e-9)
    def test_exact_teacher_training_and_ema(self):
        theta,target,loss=m.train();close(theta,m.coefficients(m.TIMES[1:]),atol=1e-12);close(theta,target,atol=1e-12);self.assertLess(loss[-1],1e-25)
    def test_teacher_pair_reaches_earlier_gaussian(self):
        high,low,w=m.data()
        close(low@w,.7,atol=1e-15);close((low*low)@w-.7**2,.36+m.TIMES[:-1]**2,atol=1e-14)
    def test_euler_teacher_can_fit_wrong_continuous_endpoint(self):
        theta,target,history=m.train('euler');self.assertLess(history[-1],1e-25)
        ratio=np.prod([1+(a-b)*b/(.36+b*b) for a,b in zip(m.TIMES[:-1],m.TIMES[1:])]);close(theta[-1],[ratio,.7*(1-ratio)],atol=1e-12)
        self.assertGreater(abs(m.sample_moments(theta)[1]-.37),.05)
    def test_positive_epsilon_not_exact_clean_data(self):
        self.assertAlmostEqual(.36+m.EPS**2,.37);self.assertNotEqual(.36,.37)
    def test_correct_multistep_noise(self):
        for t in [.1,.5,1.,2.]:self.assertAlmostEqual(m.multistep_variance(t),.37)
        self.assertGreater(m.multistep_variance(.8,True),.37)
    def test_standard_prior_is_distinct(self):
        theta=m.coefficients(m.TIMES[1:]);a,b=theta[-1];close(m.sample_moments(theta,'prior'),[b,a*a*4]);self.assertNotAlmostEqual(b,.7)
    def test_constant_consistency_without_boundary_is_degenerate(self):
        high,low,w=m.data();constant=lambda x:np.zeros_like(x);self.assertEqual(np.mean((constant(high)-constant(low))**2),0);self.assertNotEqual(constant(np.array([1.]))[0],1)
    def test_bounds(self):
        with self.assertRaises(ValueError):m.coefficients(0)
        with self.assertRaises(ValueError):m.teacher_step([1],.2,.3)
        with self.assertRaises(ValueError):m.model([1],.5,np.zeros((2,8)))

if __name__=='__main__':unittest.main(verbosity=2)
