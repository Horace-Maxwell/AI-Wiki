"""Independent identities, all-parameter finite differences and bounded-input checks."""
import json
import unittest
import numpy as np
from numpy.testing import assert_allclose as close
import elbo as e
import reparameterization as r
import vae as v
import pixelcnn as p


def differences(fn, params, h=1e-5):
    params = np.array(params, float); result = []
    for i in range(len(params)):
        d = np.zeros_like(params); d[i] = h
        result.append((fn(params+d)-fn(params-d))/(2*h))
    return np.array(result)


class ELBO(unittest.TestCase):
    def test_01_hand_bound(self):
        close(e.discrete([.1,.4],[.5,.5])['elbo'], np.log(.4))
    def test_02_posterior_tight(self):
        a=e.discrete([.1,.4],[.2,.8]); close(a['elbo'],np.log(.5)); close(a['gap'],0)
    def test_03_gap_grid(self):
        for q in np.linspace(.01,.99,31):
            a=e.discrete([.1,.4],[q,1-q]); close(a['log_evidence']-a['elbo'],a['gap']); self.assertGreaterEqual(a['gap'],-1e-15)
    def test_04_restricted_support(self):
        a=e.discrete([.1,.4],[1,0]); close(a['elbo'],np.log(.1)); close(a['gap'],np.log(5))
    def test_05_impossible_support(self):
        a=e.discrete([0,.5],[.5,.5]); self.assertIsNone(a['elbo']); self.assertIn('infinity',a['reason'])
    def test_06_nonfinite(self):
        for x in [np.nan,np.inf,-np.inf]:
            with self.assertRaises(ValueError): e.discrete([x,.4],[.5,.5])
    def test_07_shapes(self):
        for j,q in [([],[]),([.2],[.5,.5]),([[.2]],[[1]]),([.001]*65,[1/65]*65)]:
            with self.assertRaises(ValueError): e.discrete(j,q)
    def test_08_invalid_probabilities(self):
        for j,q in [([.1,.4],[.4,.4]),([-.1,.4],[.5,.5]),([.1,.4],[-1,2]),([.6,.6],[.5,.5])]:
            with self.assertRaises(ValueError): e.discrete(j,q)
    def test_09_zero_evidence(self):
        with self.assertRaises(ValueError): e.discrete([0,0],[.5,.5])
    def test_10_mc_counterexample(self):
        a=e.discrete([.1,.4],[.5,.5]); self.assertGreater(max(a['single_sample_terms']),a['log_evidence']); close(np.mean(a['single_sample_terms']),a['elbo'])
    def test_11_gaussian_tight(self):
        a=e.gaussian(mean=.8,variance=.2); close(a['gap'],0,atol=1e-15); close(a['elbo'],a['log_evidence'])
    def test_12_gaussian_gap(self):
        for mean in [-2,0,.8,2]:
            for variance in [.01,.2,1,4]:
                a=e.gaussian(mean=mean,variance=variance); close(a['log_evidence']-a['elbo'],a['gap'],atol=1e-14)
    def test_13_independent_quadrature(self):
        n,w=np.polynomial.hermite.hermgauss(24); z=.3+np.sqrt(2*.7)*n
        log_joint=-.5*(np.log(2*np.pi)+z*z)-.5*(np.log(2*np.pi*.25)+(1-z)**2/.25)
        log_q=-.5*(np.log(2*np.pi*.7)+(z-.3)**2/.7)
        close(w@(log_joint-log_q)/np.sqrt(np.pi),e.gaussian(mean=.3,variance=.7)['elbo'])
    def test_14_gaussian_domain(self):
        for kw in [dict(x=np.nan),dict(mean=21),dict(variance=0),dict(noise_variance=-1),dict(variance=101)]:
            with self.assertRaises(ValueError): e.gaussian(**kw)
    def test_15_density_not_probability(self):
        a=e.gaussian(x=0,mean=0,variance=.001,noise_variance=.001); self.assertGreater(a['reconstruction'],0)
    def test_16_joint_scaling(self):
        a=e.discrete([.1,.4],[.5,.5]); b=e.discrete([.2,.8],[.5,.5]); close(b['elbo']-a['elbo'],np.log(2)); close(a['gap'],b['gap'])


class Reparameterization(unittest.TestCase):
    def test_01_mean(self):
        a=r.exact(); b=r.quadrature(); close(b['objective'],a['objective']); close(b['path_mean'],a['gradient']); close(b['score_mean'],a['gradient'])
    def test_02_path_variance(self):
        close(r.quadrature()['path_variance'],r.exact()['path_variance'])
    def test_03_score_variance(self):
        close(r.quadrature()['score_variance'],r.exact()['score_variance'])
    def test_04_baseline_variance(self):
        a=r.exact(); b=r.quadrature(baseline=a['objective']); close(b['score_mean'],a['gradient']); close(b['score_variance'],a['mean_baseline_score_variance'])
    def test_05_common_noise_mu(self):
        eps=np.array([-.7,.1,1.2]); fd=differences(lambda t:r.estimates(eps,mu=t[0])[0].mean(),[.7]); close(fd,[r.estimates(eps)[1][:,0].mean()],rtol=1e-8)
    def test_06_common_noise_rho(self):
        eps=np.array([-.7,.1,1.2]); fd=differences(lambda t:r.estimates(eps,rho=t[0])[0].mean(),[-.3]); close(fd,[r.estimates(eps)[1][:,1].mean()],rtol=1e-8)
    def test_07_parameter_grid(self):
        for mu in [-1,0,1]:
            for rho in [-1,0,1]:
                a=r.exact(mu,rho,0); b=r.quadrature(mu,rho,0)
                for method in ['path','score']:
                    close(b[method+'_mean'],a['gradient'],atol=1e-13); close(b[method+'_variance'],a[method+'_variance'])
    def test_08_centered_special_case(self):
        a=r.exact(mu=0,rho=0,target=0); close(a['gradient'],[0,2]); close(a['score_variance'],[15,74]); close(a['path_variance'],[4,8])
    def test_09_constant_baselines(self):
        for b in [-10,0,10]: close(r.quadrature(baseline=b)['score_mean'],r.exact()['gradient'],atol=1e-13)
    def test_10_discrete_path_failure(self):
        a=r.bernoulli(); self.assertEqual(a['true_derivative_p'],1); self.assertEqual(a['naive_path_derivative_almost_everywhere'],0)
    def test_11_discrete_score(self):
        for q in [.01,.3,.5,.99]:
            a=r.bernoulli(q); close(a['score_expectation'],1); close(a['fixed_baseline_expectation'],1)
    def test_12_same_batch_baseline_bias(self):
        for q in [.01,.3,.5,.99]: close(r.bernoulli(q)['same_batch_mean_baseline_expectation'],.5)
    def test_13_invalid_p(self):
        for q in [0,1,-.1,np.nan,np.inf]:
            with self.assertRaises(ValueError): r.bernoulli(q)
    def test_14_invalid_noise(self):
        for noise in [[],[[1]],[np.nan],[21],np.zeros(100001)]:
            with self.assertRaises(ValueError): r.estimates(noise)
    def test_15_invalid_parameters(self):
        for kw in [dict(mu=np.nan),dict(rho=6),dict(target=101),dict(baseline=np.inf)]:
            with self.assertRaises(ValueError): r.estimates([0],**kw)
    def test_16_serializable_exact_output(self):
        self.assertEqual(json.loads(json.dumps(r.demo(),allow_nan=False))['discrete']['true_derivative_p'],1)


class VAE(unittest.TestCase):
    def test_01_exact_quadrature(self):
        close(v.objective(v.INITIAL)[0],v.analytic(v.INITIAL)['negative_elbo'])
    def test_02_all_six_gradients(self):
        q=np.array([.6,.1,.3,-.2,-.4,.1]); close(v.objective(q)[1],differences(lambda t:v.objective(t)[0],q),atol=1e-9,rtol=1e-7)
    def test_03_fixed_noise_all_six(self):
        q=np.array([.6,.1,.3,-.2,-.4,.1]); noise=np.random.default_rng(7).normal(size=(6,9))
        close(v.objective(q,eps=noise)[1],differences(lambda t:v.objective(t,eps=noise)[0],q),atol=1e-9,rtol=1e-7)
    def test_04_independent_analytic_gradient(self):
        q=np.array([.7,-.1,.4,.1,-.3,.2]); close(v.objective(q)[1],differences(lambda t:v.analytic(t)['negative_elbo'],q),atol=1e-9,rtol=1e-7)
    def test_05_zero_prior_kl(self):
        q=np.array([.6,.1,0,0,0,0]); close(v.analytic(q)['kl_prior'],0)
    def test_06_exact_posterior_encoder(self):
        a,c=1.,.2; w=a/(a*a+v.TAU2); q=[a,c,w,-w*c,np.log(v.TAU2/(a*a+v.TAU2)),0]
        result=v.analytic(q); close(result['posterior_kl'],0,atol=1e-14); close(result['negative_elbo'],result['marginal_nll'])
    def test_07_gap_grid(self):
        for a in [-1,0,1]:
            result=v.analytic([a,.1,.3,-.2,-.4,.1]); close(result['negative_elbo']-result['marginal_nll'],result['posterior_kl'])
    def test_08_training(self):
        q,history=v.fit(); self.assertTrue(np.all(np.diff(history)<0)); self.assertLess(history[-1],1.70); self.assertGreater(v.analytic(q)['posterior_kl'],0)
    def test_09_zero_steps_and_no_mutation(self):
        old=v.INITIAL.copy(); q,history=v.fit(0); close(q,old); close(v.INITIAL,old); self.assertEqual(len(history),1)
    def test_10_parameters_domain(self):
        for q in [[],[0]*5,[np.nan]*6,[11]*6]:
            with self.assertRaises(ValueError): v.objective(q)
    def test_11_data_domain(self):
        for x in [[],[[1]],[5],[np.nan],np.zeros(129)]:
            with self.assertRaises(ValueError): v.objective(v.INITIAL,x)
    def test_12_noise_domain(self):
        for n in [[],np.zeros((5,2)),np.zeros((6,0)),np.ones((6,2))*np.inf,np.ones((6,2))*21]:
            with self.assertRaises(ValueError): v.objective(v.INITIAL,eps=n)
    def test_13_log_variance_domain(self):
        with self.assertRaises(ValueError): v.objective([1,0,1,0,0,5])
    def test_14_training_domain(self):
        for args in [(-1,.01),(1.5,.01),(True,.01),(5001,.01),(1,0),(1,np.nan)]:
            with self.assertRaises(ValueError): v.fit(*args)
    def test_15_batch_mean_scaling(self):
        a,g=v.objective(v.INITIAL); b,h=v.objective(v.INITIAL,np.tile(v.DATA,2)); close(a,b); close(g,h,atol=1e-14)
    def test_16_mc_is_not_pointwise_bound(self):
        q,_=v.fit(); noise=np.random.default_rng(12).normal(size=(6,32)); self.assertLess(v.objective(q,eps=noise)[0],v.analytic(q)['marginal_nll'])


class PixelCNN(unittest.TestCase):
    def test_01_target_normalization(self):
        weights=p.target_density(); close(weights.sum(),1); self.assertTrue((weights>0).all())
    def test_02_model_normalization(self):
        for q in [p.initial(),np.zeros(61),np.random.default_rng(8).normal(0,.5,61),p.fit()[0]]: close(p.density(q).sum(),1,atol=1e-13)
    def test_03_zero_model_hand_loss(self):
        close(p.objective(np.zeros(61))[0],6*np.log(2)); close(p.density(np.zeros(61)),np.full(64,1/64))
    def test_04_all_61_gradients(self):
        q=p.initial(); w=p.target_density(); close(p.objective(q,weights=w)[1],differences(lambda t:p.objective(t,weights=w)[0],q),atol=2e-9,rtol=2e-6)
    def test_05_masked_gradients(self):
        grad=p.objective(p.initial(),weights=p.target_density())[1]; wa,_,wb,_,_,_=p.unpack(grad)
        close(wa*(1-p.MASK_A[:,:,None,None]),0); close(wb*(1-p.MASK_B[:,:,None,None]),0)
    def test_06_exhaustive_causality(self):
        q=p.initial(); base=p.forward(q)[0].reshape(64,6)
        for bit in range(6):
            changed=p.IMAGES.copy().reshape(64,6); changed[:,bit]=1-changed[:,bit]
            logits=p.forward(q,changed.reshape(64,2,3))[0].reshape(64,6)
            close(logits[:,:bit+1],base[:,:bit+1],atol=1e-15,rtol=0)
    def test_07_bad_first_layer_counterexample(self):
        x=np.zeros((1,2,3,1)); y=x.copy(); y[0,0,0,0]=1; w=np.ones((3,3,1,1))
        a=p.convolution(x,w,0,p.MASK_B)[0]; b=p.convolution(y,w,0,p.MASK_B)[0]; self.assertNotEqual(a[0,0,0,0],b[0,0,0,0])
    def test_08_independent_scalar_convolution(self):
        rng=np.random.default_rng(8); x=rng.normal(size=(2,2,3,2)); w=rng.normal(size=(3,3,2,2)); bias=np.array([.1,.2]); ref=np.zeros_like(x)
        for n,row,col,out in np.ndindex(ref.shape):
            ref[n,row,col,out]=bias[out]
            for di,dj,ch in np.ndindex(3,3,2):
                rr,cc=row+di-1,col+dj-1
                if 0<=rr<2 and 0<=cc<3: ref[n,row,col,out]+=x[n,rr,cc,ch]*w[di,dj,ch,out]*p.MASK_B[di,dj]
        close(p.convolution(x,w,bias,p.MASK_B)[0],ref,atol=1e-14)
    def test_09_training_entropy_floor(self):
        q,h=p.fit(); entropy=-p.target_density()@np.log(p.target_density()); self.assertLess(h[-1],2.73); self.assertTrue(np.all(np.diff(h)<0)); self.assertGreaterEqual(h[-1],entropy-1e-13)
    def test_10_sampler_replay(self):
        q=p.initial(); rng=np.random.default_rng(12); x=np.zeros((8,2,3))
        for row,col in np.ndindex(2,3):
            logits=p.forward(q,x)[0]; x[:,row,col]=(rng.random(8)<1/(1+np.exp(-logits[:,row,col])))
        close(p.sample(q),x); self.assertTrue(np.isin(p.sample(q),[0,1]).all())
    def test_11_masks(self):
        self.assertEqual(p.MASK_A.sum(),4); self.assertEqual(p.MASK_B.sum(),5); self.assertEqual(p.MASK_A[1,1],0); self.assertEqual(p.MASK_B[1,1],1)
    def test_12_blind_spot(self):
        for depth in [1,2,4,8,20]:
            nodes=p.receptive(depth); self.assertNotIn((3,4),nodes); self.assertTrue(all(row<4 or (row==4 and col<1) for row,col in nodes))
        self.assertIn((3,2),p.receptive(8)); json.dumps(p.demo(),allow_nan=False)
    def test_13_parameters_domain(self):
        for q in [[],[0]*60,[np.nan]*61,[21]*61]:
            with self.assertRaises(ValueError): p.forward(q)
    def test_14_images_domain(self):
        for x in [[],np.zeros((1,3,2)),np.zeros((257,2,3)),np.full((1,2,3),.5),np.full((1,2,3),np.nan)]:
            with self.assertRaises(ValueError): p.forward(p.initial(),x)
    def test_15_weights_domain(self):
        for w in [[],np.ones(64),np.full(64,np.nan),np.r_[-1,np.full(63,2/63)]]:
            with self.assertRaises(ValueError): p.objective(p.initial(),weights=w)
    def test_16_controls_domain(self):
        for n in [0,257,1.5,True]:
            with self.assertRaises(ValueError): p.sample(p.initial(),n)
        for n in [-1,2001,1.5,True]:
            with self.assertRaises(ValueError): p.fit(n)
        for n in [0,21,1.5,True]:
            with self.assertRaises(ValueError): p.receptive(n)


if __name__=='__main__':
    unittest.main()
