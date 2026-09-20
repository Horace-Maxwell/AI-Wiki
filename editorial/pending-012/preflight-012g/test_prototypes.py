"""Independent closed forms, exhaustive counts, gradients and boundary checks."""
import itertools
import unittest
import numpy as np
from numpy.testing import assert_allclose as close
import video_generation as v
import multimodal_alignment as a
import generative_evaluation as e
import synthetic_data_generation as s
import generative_memorization as r
import multihead_attention as m


def fd(fun, theta):
    result = np.zeros_like(theta)
    for i in range(len(theta)):
        delta = np.zeros_like(theta); delta[i] = 1e-6
        result[i] = (fun(theta+delta)-fun(theta-delta))/(2e-6)
    return result


class Video(unittest.TestCase):
    def test_01_support_and_counts(self):
        self.assertEqual(len(v.sequences()), 625); self.assertEqual(len({tuple(z) for z in v.clips()}), 10)
        self.assertEqual(int(v.coherent(v.sequences()).sum()), 10)
        for t in range(4):close(np.bincount(v.clips()[:, t]), [2]*5)
    def test_02_closed_form_mass_and_likelihood(self):
        result=v.demo()
        for name,mass,nll in [('independent',10/625,4*np.log(5)),('first',10/40,np.log(40)),('second',1,np.log(10))]:
            x=result['models'][name];self.assertAlmostEqual(x['coherent_mass'],mass);self.assertAlmostEqual(x['nll'],nll);self.assertAlmostEqual(x['total'],1);close(x['marginals'],np.full((4,5),.2))
    def test_03_first_order_learns_two_neighbors(self):
        one=v.fit(v.clips())[1]
        expected=np.zeros((5,5))
        for i in range(5):expected[i,(i-1)%5]=expected[i,(i+1)%5]=.5
        close(one,expected)
    def test_04_second_order_recovers_direction(self):
        two=v.fit(v.clips())[2]
        for i in range(5):
            for d in [-1,1]:self.assertEqual(two[i,(i+d)%5,(i+2*d)%5],1)
        close(two.sum(axis=-1),1)
    def test_05_pair_order_is_not_frame_quality(self):
        fit=v.fit(v.clips());x=np.array([[0,1,0,1]])
        self.assertGreater(v.distribution(x,'first',fit)[0],0);self.assertEqual(v.distribution(x,'second',fit)[0],0)
    def test_06_reversal_scope(self):
        x=v.sequences();learned=v.fit(v.clips());close(v.distribution(x,'second',learned),v.distribution(x[:,::-1],'second',learned))
        right=v.fit(v.clips(1));self.assertAlmostEqual(abs(v.distribution(x,'second',right)-v.distribution(x[:,::-1],'second',right)).sum()/2,1)
    def test_07_unobserved_condition_fallback(self):
        fit=v.fit(np.array([[0,0,0,0]]));close(fit[1][1],np.full(5,.2));close(fit[2][1,1],np.full(5,.2))
        for model in ['independent','first','second']:self.assertAlmostEqual(v.distribution(v.sequences(),model,fit).sum(),1)
    def test_08_sampling_and_pixel_means(self):
        close(v.sample(),v.sample());self.assertTrue(v.coherent(v.sample()).all())
        mean=np.array(v.demo()['given_start_mean']);close(mean.sum(axis=1),1);self.assertEqual(np.count_nonzero(mean[1]),2)
    def test_09_bounds(self):
        for bad in [True,1.,0,2]:
            with self.assertRaises(ValueError):v.clips(bad)
        for bad in [[],[[0,1,2]],[[0,1,2,5]],[[0.,1.,2.,3.]],[[True]*4]]:
            with self.assertRaises(ValueError):v.fit(bad)
        with self.assertRaises(ValueError):v.distribution(v.clips(),'typo',v.fit(v.clips()))


class Alignment(unittest.TestCase):
    def test_01_known_rotation(self):
        anchor=a.geometry();rotation=a.rotation(.81);w,sv=a.align(anchor@rotation,anchor);close(w,rotation.T,atol=1e-14);close(sv,[4,4]);close(w.T@w,np.eye(2),atol=1e-14)
    def test_02_trace_optimum(self):
        rng=np.random.default_rng(3);x=rng.normal(size=(9,3));y=rng.normal(size=(9,3));w,sv=a.align(x,y)
        expected=(np.sum(x*x)+np.sum(y*y)-2*sv.sum())/x.size;self.assertAlmostEqual(a.paired_loss(x,y,w),expected)
    def test_03_reflections_allowed(self):
        x=a.geometry();flip=np.diag([1,-1]);w,_=a.align(x,x@flip);close(w,flip,atol=1e-14);self.assertLess(np.linalg.det(w),0)
    def test_04_common_rotation_gauge(self):
        x=a.geometry();y=x@a.rotation(.3);u=a.rotation(.71);close(a.retrieval(x,y)[1],a.retrieval(x@u,y@u)[1],atol=1e-14)
    def test_05_rank_deficient_nonidentifiability(self):
        observed=np.array([[-1.,0],[1.,0]]);unseen=np.array([[0.,1],[0.,-1]])
        for w in [np.eye(2),np.diag([1,-1])]:self.assertEqual(a.paired_loss(observed,observed,w),0)
        self.assertEqual(a.retrieval(unseen,unseen)[0],1);self.assertEqual(a.retrieval(unseen@np.diag([1,-1]),unseen)[0],0)
    def test_06_pair_permutation(self):
        x=a.geometry();y=x@a.rotation(.3);order=[3,1,6,0,7,4,2,5];close(a.align(x,y)[0],a.align(x[order],y[order])[0],atol=1e-14)
    def test_07_positive_rescaling_retrieval(self):
        x=a.geometry();scale=np.arange(1,9)[:,None];self.assertEqual(a.retrieval(x*scale,x/scale)[0],1)
    def test_08_demo_scope(self):
        d=a.demo();self.assertEqual([d[k] for k in ['before_accuracy','aligned_accuracy','heldout_accuracy','mispaired_accuracy']],[0,1,1,0]);self.assertLess(d['paired_mse'],1e-28)
    def test_09_bounds(self):
        for bad in [[],[[np.nan]],[[np.inf]],np.zeros((257,1))]:
            with self.assertRaises(ValueError):a.matrix(bad)
        with self.assertRaises(ValueError):a.align([[1,2]],[[1]])
        with self.assertRaises(ValueError):a.retrieval([[0,0]],[[1,1]])


class Evaluation(unittest.TestCase):
    def test_01_prd_hand_examples(self):
        p=[.5,.5,0,0];slopes=[.5,1,2]
        aa,bb=e.prd(p,[1,0,0,0],slopes);close(aa,[.25,.5,1]);close(bb,[.5,.5,.5])
        aa,bb=e.prd(p,[.25]*4,slopes);close(aa,[.5,.5,.5]);close(bb,[1,.5,.25])
    def test_02_common_component_witness(self):
        p=np.array([.2,.3,.5]);q=np.array([.5,.4,.1])
        for slope in [.3,1,2.5]:
            aa,bb=e.prd(p,q,[slope]);mu=np.minimum(slope*p,q)/aa[0]
            self.assertAlmostEqual(mu.sum(),1);self.assertTrue(np.all(p-bb[0]*mu>=-1e-14));self.assertTrue(np.all(q-aa[0]*mu>=-1e-14))
    def test_03_total_variation_and_duality(self):
        p=np.array([.2,.3,.5]);q=np.array([.5,.4,.1]);aa,bb=e.prd(p,q,[1]);self.assertAlmostEqual(aa[0],1-abs(p-q).sum()/2)
        aa,bb=e.prd(p,q,[.4,2]);ba,ab=e.prd(q,p,[2.5,.5]);close(aa,ab);close(bb,ba)
    def test_04_identical_and_disjoint(self):
        aa,bb=e.prd([.3,.7],[.3,.7],[.5,1,2]);close(aa,[.5,1,1]);close(bb,[1,1,.5])
        aa,bb=e.prd([1,0],[0,1],[.5,1,2]);close(aa,0);close(bb,0)
    def test_05_same_support_not_same_curve(self):
        aa,bb=e.prd([.5,.5],[.9,.1],[1]);close(aa,[.6]);close(bb,[.6])
    def test_06_psd_root_and_gaussian_hand(self):
        c=np.array([[2.,1.],[1.,2.]]);root=e.psd_root(c);close(root@root,c,atol=1e-13)
        self.assertAlmostEqual(e.gaussian_distance([0,0],np.diag([1,4]),[3,4],np.diag([4,9])),27)
    def test_07_singular_rotation_translation(self):
        c=np.diag([1.,0]);d=np.diag([4.,0]);u=np.array([[0,-1.],[1.,0]])
        result=e.gaussian_distance([0,0],c,[1,2],d);self.assertAlmostEqual(result,6)
        self.assertAlmostEqual(e.gaussian_distance(u@[0,0]+7,u@c@u.T,u@[1,2]+7,u@d@u.T),result)
    def test_08_independent_moment_collision(self):
        d=e.demo()['moment_collision'];self.assertEqual(d['gaussian_distance'],0);self.assertEqual(d['total_variation'],1);self.assertEqual(d['fourth_moment_gap'],3)
        self.assertEqual(.5*1+.5*1,.125*4+.75*0+.125*4)
    def test_09_invalid_inputs(self):
        for bad in [[.2,.2],[-1,2],[np.nan,0]]:
            with self.assertRaises(ValueError):e.probability(bad)
        for bad in [[0],[-1],[np.inf]]:
            with self.assertRaises(ValueError):e.prd([1],[1],bad)
        for c in [[[1,2],[0,1]],[[-1]],[[np.nan]]]:
            with self.assertRaises(ValueError):e.psd_root(c)


class SyntheticData(unittest.TestCase):
    def test_01_joint_counts(self):
        counts=np.array([36,4,4,36,1,9,9,1]);x=np.repeat(s.STATES,counts,axis=0);close(s.fit(x),counts/100);close(s.fit(x)@s.STATES,[.2,.5,.5])
    def test_02_independence_erases_interaction(self):
        p=np.array([36,4,4,36,1,9,9,1])/100;q=s.independent(p);close(q,[.2,.2,.2,.2,.05,.05,.05,.05]);close(p@s.STATES,q@s.STATES);self.assertAlmostEqual(abs(p-q).sum()/2,.4)
    def test_03_prior_changes_only_mixture(self):
        p=np.array([36,4,4,36,1,9,9,1])/100;q=s.change_prior(p,[.5,.5]);close(q[:4],p[:4]*.5/.8);close(q[4:],p[4:]*.5/.2);self.assertAlmostEqual(abs(p-q).sum()/2,.3)
    def test_04_restore_original_prior(self):
        p=np.array([36,4,4,36,1,9,9,1])/100;close(s.change_prior(s.change_prior(p,[.5,.5]),[.8,.2]),p)
    def test_05_expected_utility_not_distribution(self):
        p=np.array([36,4,4,36,1,9,9,1])/100
        for q in [p,s.change_prior(p,[.5,.5])]:self.assertAlmostEqual(s.expected_accuracy(s.classifier(q),p),.9)
        self.assertAlmostEqual(s.expected_accuracy(s.classifier(s.independent(p)),p),.5)
    def test_06_seeded_real_holdout(self):
        d=s.demo();self.assertGreater(d['models']['joint']['heldout_accuracy'],.87);self.assertLess(d['models']['joint']['heldout_accuracy'],.93)
        self.assertLess(d['models']['independent']['population_accuracy'],.9)
        # Exact matches are inevitable on this finite support, even for correct sampling.
        self.assertEqual(d['models']['joint']['exact_training_row_fraction'],1)
    def test_07_fresh_sampling_reproducible(self):
        p=np.ones(8)/8;close(s.sample(p,100,4),s.sample(p,100,4));self.assertFalse(np.array_equal(s.sample(p,100,4),s.sample(p,100,5)))
    def test_08_log_prior_not_uniform_or_raw(self):
        p=np.array(s.demo()['log_condition_prior']);self.assertTrue(.5<p[0]<.8);self.assertAlmostEqual(p.sum(),1)
    def test_09_bounds(self):
        for x in [[],[[0,1]],[[0,1,2]],[[True]*3]]:
            with self.assertRaises(ValueError):s.fit(x)
        with self.assertRaises(ValueError):s.change_prior([1,0,0,0,0,0,0,0],[.5,.5])
        with self.assertRaises(ValueError):s.sample(np.ones(8)/8,True,1)


class Memorization(unittest.TestCase):
    def test_01_ranks_ties_and_exposure(self):
        self.assertEqual(r.exposure([.4,.3,.2,.1],0),(1,2));self.assertEqual(r.exposure([.4,.4,.1,.1],0),(2,1));self.assertEqual(r.exposure([.25]*4,0),(4,0))
    def test_02_canary_closed_counts(self):
        c=np.arange(64,0,-1);q=r.fit_counts(c,64);self.assertAlmostEqual(q[63],65/2144);self.assertEqual(r.exposure(q,63),(1,6));self.assertEqual(r.exposure(r.fit_counts(c,63),63),(2,5));close(c,np.arange(64,0,-1))
    def test_03_order_and_search_space(self):
        self.assertEqual(r.exposure([.6,.4],0)[1],1);self.assertEqual(r.exposure([.6,.2,.1,.1],0)[1],2)
    def test_04_rank_not_generation_probability(self):
        a=r.fit_counts(np.arange(64,0,-1),64);b=r.fit_counts(np.arange(64,0,-1),256);self.assertEqual(r.exposure(a,63),r.exposure(b,63));self.assertGreater(b[63],a[63]*3)
    def test_05_hit_probability_enumerated(self):
        for p in [.1,.4]:
            miss=sum(np.prod([p if bit else 1-p for bit in bits]) for bits in itertools.product([0,1],repeat=4) if any(bits))
            self.assertAlmostEqual(r.hit_probability(p,4),miss)
        self.assertEqual(r.hit_probability(1,0),0);self.assertEqual(r.hit_probability(1,1),1);self.assertEqual(r.hit_probability(0,100),0)
    def test_06_greedy_not_joint_mode(self):
        p=[.30,.29,.01,.40];self.assertEqual(r.greedy_bits(p),0);self.assertEqual(np.argmax(p),3)
    def test_07_population_loss_is_not_canary_exposure(self):
        rows=r.demo()['experiments'];self.assertTrue(np.all(np.diff([z['population_nll'] for z in rows])>0));self.assertEqual(rows[0]['rank'],64);self.assertEqual(rows[-1]['rank'],1)
    def test_08_threshold_and_metric_declared(self):
        close(r.nearest_rates([[-1],[1]],[[-1],[0],[.5]],[0,.49,.5,1]),[1/3,1/3,2/3,1])
    def test_09_bounds(self):
        for p in [[.1,.1],[-1,2],[np.nan,1]]:
            with self.assertRaises(ValueError):r.exposure(p,0)
        with self.assertRaises(ValueError):r.exposure([.5,.5],True)
        with self.assertRaises(ValueError):r.fit_counts([1.,2.],index=0)
        with self.assertRaises(ValueError):r.greedy_bits([1/3]*3)
        with self.assertRaises(ValueError):r.hit_probability(.3,-1)


class Multihead(unittest.TestCase):
    def test_01_all64_parameter_gradients(self):
        rng=np.random.default_rng(13);x=rng.normal(size=(3,3,4));target=rng.normal(size=x.shape);theta=rng.normal(0,.3,64)
        for mask in [None,np.tril(np.ones((3,3),dtype=bool))]:
            analytic=m.objective(theta,x,target,mask)[1];numeric=fd(lambda z:m.objective(z,x,target,mask)[0],theta);close(analytic,numeric,atol=2e-10,rtol=2e-5)
    def test_02_head_loop_reference(self):
        rng=np.random.default_rng(7);x=rng.normal(size=(2,3,4));w=rng.normal(size=(4,4,4));expected=[]
        for row in x:
            outputs=[]
            for h in range(2):
                cols=slice(2*h,2*h+2);q=row@w[0,:,cols];k=row@w[1,:,cols];vv=row@w[2,:,cols];score=q@k.T/np.sqrt(2);pp=np.exp(score-score.max(axis=1,keepdims=True));pp/=pp.sum(axis=1,keepdims=True);outputs.append(pp@vv)
            expected.append(np.concatenate(outputs,axis=1)@w[3])
        close(m.forward(w.ravel(),x)[0],expected,atol=1e-12)
    def test_03_teacher_closed_attention(self):
        expected=1/(1+np.exp(-8/np.sqrt(2)));p=m.forward(m.teacher(),m.data())[1][4]
        close(p[:,0,:,0],expected);close(p[:,1,:,1],expected);close(p.sum(axis=-1),1)
    def test_04_causal_future_isolation(self):
        rng=np.random.default_rng(4);x=rng.normal(size=(2,3,4));w=rng.normal(0,.3,64);mask=np.tril(np.ones((3,3),dtype=bool));alter=x.copy();alter[:,2]+=20
        close(m.forward(w,x,mask)[0][:,:2],m.forward(w,alter,mask)[0][:,:2],atol=1e-13)
        self.assertTrue(np.all(m.forward(w,x,mask)[1][4][:,:,0,1:]==0))
    def test_05_head_permutation_invariant(self):
        rng=np.random.default_rng(2);theta=rng.normal(size=64);close(m.forward(theta,m.data())[0],m.forward(m.permute_heads(theta),m.data())[0],atol=1e-12);close(m.permute_heads(m.permute_heads(theta)),theta)
    def test_06_token_permutation_equivariance(self):
        rng=np.random.default_rng(2);x=rng.normal(size=(2,3,4));theta=rng.normal(size=64);order=[2,0,1];close(m.forward(theta,x[:,order])[0],m.forward(theta,x)[0][:,order],atol=1e-12)
    def test_07_restricted_average_readout_closed_error(self):
        alpha=1/(1+np.exp(-8/np.sqrt(2)));expected=2*(alpha-.5)**2;self.assertAlmostEqual(m.demo()['mean_pool_readout_mse'],expected)
    def test_08_training_and_synthetic_holdout(self):
        d=m.demo();loss=d['training_half_mse'];self.assertTrue(np.all(np.diff(loss)<0));self.assertLess(loss[-1],2e-5);self.assertLess(d['heldout_mse'],2e-5)
    def test_09_all_masked_and_invalid_shapes(self):
        x=m.data();theta=m.teacher()
        for mask in [np.zeros((2,2),dtype=bool),np.ones((2,2)),np.ones((3,3),dtype=bool)]:
            with self.assertRaises(ValueError):m.forward(theta,x,mask)
        with self.assertRaises(ValueError):m.forward(theta[:-1],x)
        with self.assertRaises(ValueError):m.objective(theta,x,np.zeros((2,2,4)))
    def test_10_zero_values_zero_output(self):
        theta=m.teacher().reshape(4,4,4).copy();theta[2]=0;close(m.forward(theta.ravel(),m.data())[0],0)


if __name__=='__main__':unittest.main(verbosity=2)
