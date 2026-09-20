"""Independent identities, all learned gradients, moment oracles and boundary failures."""
import unittest
import numpy as np
from numpy.testing import assert_allclose as close
import ddpm as d
import ddim as i
import score_matching as m
import score_sde as s


def fd(fn,p,h=1e-6):
    p=np.asarray(p,float);answer=np.zeros_like(p)
    for index in np.ndindex(p.shape):
        delta=np.zeros_like(p);delta[index]=h
        answer[index]=(fn(p+delta)-fn(p-delta))/(2*h)
    return answer


class DDPM(unittest.TestCase):
    def test_forward_marginal_by_recursion(self):
        beta,alpha,abar,_=d.schedule();mean,var=1.3,0.
        for t in range(len(beta)):
            mean,var=np.sqrt(alpha[t])*mean,alpha[t]*var+beta[t]
            close([mean,var],[np.sqrt(abar[t])*1.3,1-abar[t]],atol=1e-14)

    def test_posterior_by_precision_product(self):
        beta,alpha,abar,prev=d.schedule();c0,cx,var=d.coefficients();x0,xt=.4,-.8
        for t in range(1,len(beta)):
            precision=1/(1-prev[t])+alpha[t]/beta[t]
            independent_mean=(np.sqrt(prev[t])*x0/(1-prev[t])+np.sqrt(alpha[t])*xt/beta[t])/precision
            close([c0[t]*x0+cx[t]*xt,var[t]],[independent_mean,1/precision],atol=1e-13)

    def test_clean_endpoint(self):
        c0,cx,var=d.coefficients();close([c0[0],cx[0],var[0]],[1,0,0],atol=1e-14)

    def test_noise_parameterization(self):
        beta,alpha,abar,_=d.schedule();c0,cx,_=d.coefficients();x0=.6;noise=-.3
        xt=np.sqrt(abar)*x0+np.sqrt(1-abar)*noise
        close(c0*x0+cx*xt,(xt-beta/np.sqrt(1-abar)*noise)/np.sqrt(alpha),atol=1e-14)

    def test_all_forty_eight_gradients(self):
        theta=np.random.default_rng(7).normal(0,.1,(24,2));data=d.training_data()
        close(d.objective(theta,data)[1],fd(lambda p:d.objective(p,data)[0],theta),atol=4e-10,rtol=1e-6)

    def test_quadrature_moments(self):
        x,eps,w=d.training_data();_,_,a,_=d.schedule()
        close(w.sum(),1);close(eps@w,0,atol=1e-16);close((eps*eps)@w,1)
        close(x@w,np.sqrt(a)*d.MU);close((x*x)@w,a*(d.VAR+d.MU**2)+1-a)

    def test_closed_optimum_and_training(self):
        fitted,history=d.train();close(fitted,d.optimal(),atol=1e-12)
        close(d.objective(d.optimal(),d.training_data())[1],0,atol=1e-15)
        self.assertLess(history[-1],.3);self.assertTrue(np.all(np.diff(history)<=1e-13))

    def test_weighted_bound_term(self):
        beta,alpha,a,_=d.schedule();c0,cx,var=d.coefficients();t=10;x0=.4;noise=.7;prediction=-.2
        xt=np.sqrt(a[t])*x0+np.sqrt(1-a[t])*noise
        exact=c0[t]*x0+cx[t]*xt;model=(xt-beta[t]/np.sqrt(1-a[t])*prediction)/np.sqrt(alpha[t])
        kl_mean_term=(exact-model)**2/(2*var[t])
        weight=beta[t]**2/(2*var[t]*alpha[t]*(1-a[t]))
        self.assertAlmostEqual(kl_mean_term,weight*(noise-prediction)**2)
        self.assertNotAlmostEqual(weight,1.)

    def test_reverse_gaussian_reference(self):
        close(d.reverse_moments(d.optimal(),'exact-gaussian'),[d.MU,d.VAR],atol=1e-13)
        self.assertLess(d.reverse_moments(d.optimal(),'posterior')[1],d.VAR-.05)

    def test_true_reverse_variance_exceeds_x0_conditioned(self):
        exact=d.reverse_parameters(d.optimal(),'exact-gaussian')[2]
        post=d.coefficients()[2];self.assertTrue(np.all(exact>post));self.assertGreater(exact[0],0)

    def test_sampling_matches_its_model_not_target(self):
        theta=d.optimal();x=d.sample(theta,count=16384);mean,var=d.reverse_moments(theta,terminal='standard')
        self.assertLess(abs(x.mean()-mean),5*np.sqrt(var/len(x)))
        self.assertLess(abs(x.var()-var),5*var*np.sqrt(2/(len(x)-1)))
        self.assertGreater(abs(x.var()-d.VAR),.05)

    def test_invalid_schedules_and_parameters(self):
        for count in [True,1,257,2.5]:
            with self.subTest(count=count),self.assertRaises(ValueError):d.schedule(count)
        with self.assertRaises(ValueError):d.objective(np.zeros((24,3)),d.training_data())
        with self.assertRaises(ValueError):d.reverse_parameters(np.full((24,2),np.nan))
        with self.assertRaises(ValueError):d.reverse_moments(d.optimal(),terminal='unknown')
        with self.assertRaises(ValueError):d.reverse_parameters(d.optimal(),'unknown')


class DDIM(unittest.TestCase):
    def test_oracle_is_conditional_noise_expectation(self):
        t=.4;a=i.alpha(t);x=np.array([-.2,.7,1.5]);mean=np.sqrt(a)*i.MU;v=a*i.VAR+1-a
        close(i.epsilon(x,t),np.sqrt(1-a)/v*(x-mean))

    def test_eta_one_adjacent_matches_posterior_ddpm(self):
        t,earlier=.5,.4;a,ap=i.alpha(t),i.alpha(earlier);beta=1-a/ap;x=np.array([-.7,.2,1.4]);z=np.array([.2,-.4,.1])
        expected=(x-beta/np.sqrt(1-a)*i.epsilon(x,t))/np.sqrt(1-beta)+np.sqrt(beta*(1-ap)/(1-a))*z
        close(i.step(x,t,earlier,1,z),expected,atol=1e-14)

    def test_eta_zero_ignores_transition_noise(self):
        x=np.array([-.3,.4]);close(i.step(x,1,.8,0,10),i.step(x,1,.8,0,-10),atol=0,rtol=0)

    def test_fixed_latent_seed_independence(self):
        x=np.linspace(-2,2,17);close(i.sample(x,16,0,1),i.sample(x,16,0,99),atol=0,rtol=0)

    def test_deterministic_map_still_has_output_variation(self):
        result=i.sample(np.linspace(-2,2,17),16,0)
        self.assertGreater(np.var(result),.1)

    def test_clean_endpoint_ignores_eta(self):
        for eta in [0,.5,1]:close(i.step([.2,.4],.1,0,eta,5),i.step([.2,.4],.1,0,0,0),atol=1e-14)

    def test_single_jump_conditional_mean_loses_variance(self):
        a=i.alpha(1.);expected=a*i.VAR**2/(a*i.VAR+1-a)
        close(i.moments(1),[i.MU,expected],atol=1e-14)
        self.assertLess(expected,.001)

    def test_smaller_steps_reduce_moment_error_in_example(self):
        errors=[abs(i.moments(n)[1]-i.VAR) for n in [4,16,64,256]]
        self.assertTrue(np.all(np.diff(errors)<0));self.assertGreater(errors[-1],0)

    def test_exact_moments_vs_samples(self):
        a=i.alpha(1.);z=np.random.default_rng(4).normal(size=16384);start=np.sqrt(a)*i.MU+np.sqrt(a*i.VAR+1-a)*z
        x=i.sample(start,16,1,5);mean,var=i.moments(16,1)
        self.assertLess(abs(x.mean()-mean),5*np.sqrt(var/len(x)))
        self.assertLess(abs(x.var()-var),5*var*np.sqrt(2/(len(x)-1)))

    def test_standard_prior_is_not_true_terminal(self):
        self.assertGreater(abs(i.moments(16,terminal='standard')[0]-i.MU),.01)

    def test_invalid_inputs(self):
        for t,prev,eta in [(0,0,0),(.2,.3,0),(1,0,-1),(1,0,2),(np.nan,0,0)]:
            with self.subTest(t=t,prev=prev,eta=eta),self.assertRaises(ValueError):i.step([0],t,prev,eta)
        with self.assertRaises(ValueError):i.step([np.nan],1,0)
        with self.assertRaises(ValueError):i.step([0,1],1,0,noise=[0,1,2])
        with self.assertRaises(ValueError):i.grid(True)


class ScoreMatching(unittest.TestCase):
    def test_spatial_score_from_energy(self):
        theta=np.array([.7,-.8,.2]);x=np.array([-2.,-.3,.6,1.7]);a,b,c=theta;h=1e-6
        energy=lambda z:a*z**4/4+b*z*z/2-c*z
        close(m.score(x,theta),-(energy(x+h)-energy(x-h))/(2*h),atol=1e-9)

    def test_all_three_parameter_gradients(self):
        theta=np.array([.4,-.3,.2]);close(m.objective(theta)[1],fd(lambda p:m.objective(p)[0],theta),atol=2e-9)
        close(m.denoising(theta)[1],fd(lambda p:m.denoising(p)[0],theta),atol=2e-9)

    def test_hessian_solution_and_fitting(self):
        exact,h=m.analytic();fit,history=m.train();close(fit,exact,atol=1e-12)
        self.assertTrue(np.all(np.linalg.eigvalsh(h)>0));close(m.objective(exact)[1],0,atol=2e-14)
        self.assertTrue(np.all(np.diff(history)<1e-13))

    def test_quadrature_polynomial_exactness(self):
        theta=np.array([.4,-.3,.2]);values=[]
        for order in [4,8,16,32]:
            x,w=m.quadrature(order=order);values.append(w@(.5*m.score(x,theta)**2-3*theta[0]*x*x-theta[1]))
        close(values,values[0],atol=1e-13)

    def test_fisher_identity_independent_integration(self):
        nodes,weights=np.polynomial.legendre.leggauss(256);x=8*nodes;weights=8*weights
        density,true=m.data_density_score(x);theta=np.array([.4,-.3,.2])
        explicit=weights@(density*.5*(m.score(x,theta)-true)**2)
        constant=weights@(density*.5*true**2)
        self.assertAlmostEqual(explicit,m.objective(theta)[0]+constant,places=9)

    def test_denoising_equivalence_constant_and_gradients(self):
        for theta in [np.array([.4,-.3,.2]),np.array([.2,.5,-.1])]:
            dsm,g=m.denoising(theta,.4);implicit,ig=m.objective(theta,.4)
            self.assertAlmostEqual(dsm-implicit,1/(2*.4**2),places=11);close(g,ig,atol=1e-12)

    def test_smoothing_changes_target_optimum(self):
        original,_=m.analytic();smoothed,_=m.analytic(.4)
        self.assertGreater(np.linalg.norm(original-smoothed),.5)

    def test_boundary_term_cannot_be_discarded(self):
        for a in [-3.,0.,2.]:
            record=m.boundary_example(a);self.assertAlmostEqual(record['implicit']-record['boundary'],record['explicit'])
        self.assertLess(m.boundary_example(-3)['implicit'],m.boundary_example(0)['implicit'])
        self.assertGreater(m.boundary_example(-3)['explicit'],m.boundary_example(0)['explicit'])

    def test_score_is_not_a_probability(self):
        values=m.score(np.array([-2.,0.,2.]),[.7,-.8,.2]);self.assertGreater(values.max(),1);self.assertLess(values.min(),0)

    def test_normalizability_and_noise_boundaries(self):
        for theta in [[0,1,0],[-1,1,0],[1,np.nan,0],[1,2]]:
            with self.subTest(theta=theta),self.assertRaises(ValueError):m.objective(theta)
        for sigma in [0,-1,np.nan,3]:
            with self.subTest(sigma=sigma),self.assertRaises(ValueError):m.denoising([.4,.2,0],sigma)


class ScoreSDE(unittest.TestCase):
    def test_forward_marginal_equations(self):
        t=.7;h=1e-6;mean,var=s.marginal(t);plus=s.marginal(t+h);minus=s.marginal(t-h)
        close((np.array(plus)-minus)/(2*h),[-s.BETA*mean/2,s.BETA*(1-var)],atol=1e-10)

    def test_reverse_moment_derivatives(self):
        for t in [.1,.7,1.8]:
            mean,var=s.marginal(t);a,b=s.coefficients(t,'sde');oa,ob=s.coefficients(t,'ode')
            close([a*mean+b,2*a*var+s.BETA],[s.BETA*mean/2,s.BETA*(var-1)],atol=1e-14)
            close([oa*mean+ob,2*oa*var],[s.BETA*mean/2,s.BETA*(var-1)],atol=1e-14)

    def test_exact_affine_flow_moments(self):
        mt,vt=s.marginal(s.END);points=mt+np.sqrt(vt)*np.array([-1.,1.])
        out=s.exact_flow(points);close([out.mean(),out.var()],[s.MU,s.VAR],atol=1e-14)

    def test_flow_jacobian_and_likelihood_sign(self):
        mt,vt=s.marginal(s.END);x=np.array([mt-.4,mt,mt+.6]);out=s.exact_flow(x)
        jac=np.sqrt(s.VAR/vt)
        close(s.log_normal(x,mt,vt)-np.log(jac),s.log_normal(out,s.MU,s.VAR),atol=1e-14)

    def test_rk4_convergence(self):
        x=np.array([-1.,0.,1.]);exact=s.exact_flow(x);errors=[max(abs(s.flow(x,n)[0]-exact)) for n in [8,32,128]]
        self.assertTrue(np.all(np.diff(errors)<0));self.assertLess(errors[-1],1e-7)

    def test_numerical_density_matches_independent_gaussian(self):
        x,lp=s.flow(np.array([-1.,0.,1.]),128);close(lp,s.log_normal(x,s.MU,s.VAR),atol=1e-7)

    def test_sde_euler_moments_converge(self):
        errors=[np.linalg.norm(s.reverse_moments(n)-[s.MU,s.VAR]) for n in [8,32,128,512]]
        self.assertTrue(np.all(np.diff(errors)<0));self.assertLess(errors[-1],.004)

    def test_stochastic_samples_match_discretized_moments(self):
        mt,vt=s.marginal(s.END);initial=mt+np.sqrt(vt)*np.random.default_rng(31).normal(size=16384)
        x=s.reverse_sample(initial,128);mean,var=s.reverse_moments(128)
        self.assertLess(abs(x.mean()-mean),5*np.sqrt(var/len(x)))
        self.assertLess(abs(x.var()-var),5*var*np.sqrt(2/(len(x)-1)))

    def test_dropping_noise_is_wrong_ode(self):
        mt,vt=s.marginal(s.END);x=mt+np.sqrt(vt)*np.array([-1.,1.])
        right=s.flow(x,128)[0];wrong=s.flow(x,128,kind='sde')[0]
        self.assertAlmostEqual(right.var(),s.VAR,places=6);self.assertLess(wrong.var(),.003)

    def test_same_marginals_do_not_require_same_paths(self):
        mt,vt=s.marginal(s.END);x=np.array([mt,mt])
        deterministic=s.flow(x,32)[0];random=s.reverse_sample(x,32,7)
        self.assertEqual(deterministic[0],deterministic[1]);self.assertNotEqual(random[0],random[1])

    def test_invalid_times_and_steps(self):
        for t in [-1,3,np.nan]:
            with self.subTest(t=t),self.assertRaises(ValueError):s.marginal(t)
        for steps in [True,0,1,2049]:
            with self.subTest(steps=steps),self.assertRaises(ValueError):s.flow([0],steps)
        with self.assertRaises(ValueError):s.flow([np.inf])
        with self.assertRaises(ValueError):s.coefficients(1,'unknown')


if __name__=='__main__':unittest.main(verbosity=2)
