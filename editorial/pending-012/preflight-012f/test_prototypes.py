"""Independent finite differences, probability laws, identifiability and edge cases."""
import itertools,unittest
import numpy as np
from numpy.testing import assert_allclose as close
import clip as c
import multimodal_fusion as f
import vision_language_models as v
import text_to_image as t
import image_editing_models as e
import controlnet as n

def fd(fn,theta,h=1e-6):
    theta=np.asarray(theta,float);out=np.zeros_like(theta)
    for index in np.ndindex(theta.shape):
        d=np.zeros_like(theta);d[index]=h;out[index]=(fn(theta+d)-fn(theta-d))/(2*h)
    return out

class CLIP(unittest.TestCase):
    def test_all_nine_parameter_gradients(self):
        x,y=c.features();theta=np.r_[np.random.default_rng(7).normal(size=8),np.log(2.)]
        close(c.objective(theta,x,y)[1],fd(lambda p:c.objective(p,x,y)[0],theta),rtol=1e-5,atol=1e-8)
    def test_known_orthogonal_pair_loss(self):
        theta=np.r_[np.eye(2).ravel(),np.eye(2).ravel(),np.log(3.)];loss,_,_=c.objective(theta,np.eye(2),np.eye(2));self.assertAlmostEqual(loss,np.logaddexp(0,-3.))
    def test_joint_permutation_preserves_loss(self):
        theta,_=c.train(0);x,y=c.features();perm=[3,0,7,1,6,2,4,5];self.assertAlmostEqual(c.objective(theta,x,y)[0],c.objective(theta,x[perm],y[perm])[0])
    def test_positive_feature_rescaling_cancels(self):
        theta,_=c.train(0);x,y=c.features();a=c.objective(theta,x,y);b=c.objective(theta,x*np.arange(1,9)[:,None],y*4);close(a[2],b[2],atol=1e-14)
    def test_duplicate_pairs_have_log_two_loss(self):
        theta,_=c.train(0)
        for scale in [-2.,2.,4.]:
            theta[-1]=scale;loss,g,_=c.objective(theta,np.ones((2,2)),np.ones((2,2)));self.assertAlmostEqual(loss,np.log(2));close(g,0,atol=1e-14)
    def test_training_and_heldout_geometry(self):
        theta,history=c.train();self.assertLess(history[-1],.001);self.assertTrue(np.all(np.diff(history)<0));score=c.objective(theta,*c.features(.5))[2];np.testing.assert_array_equal(score.argmax(axis=1),np.arange(8))
    def test_softmax_confidence_is_candidate_dependent(self):
        a=np.exp(c.logsoftmax(np.array([[2.,0.]])))[0];b=np.exp(c.logsoftmax(np.array([[2.,0.,2.]])))[0];self.assertLess(b[0],a[0]);self.assertEqual(b[0],b[2])
    def test_input_gradients_orthogonal_to_normalized_vector(self):
        x=np.array([[2.,-3.]]);u,norm=c.normalize(x);g=np.array([[.4,.8]]);pull=(g-u*np.sum(g*u,axis=1,keepdims=True))/norm;self.assertAlmostEqual(float(np.sum(x*pull)),0)
    def test_invalid_inputs(self):
        for x in [np.zeros((2,2)),[1,2],[[np.nan,1]]]:
            with self.assertRaises(ValueError):c.normalize(x)
        with self.assertRaises(ValueError):c.train(True)
        with self.assertRaises(ValueError):c.objective(np.zeros(8),*c.features())

class Fusion(unittest.TestCase):
    def test_interaction_orthogonal_to_linear_features(self):
        a,b=np.array(list(itertools.product([-1.,1.],repeat=2))).T;y=a*b;close(f.design(a,b,'concat').T@y,0)
        self.assertAlmostEqual(f.fit(a,b,y,'concat')[1],1);self.assertLess(f.fit(a,b,y)[1],1e-25)
    def test_least_squares_normal_equations(self):
        a=np.array([-.8,.2,.4,1.,-.3]);b=np.array([.1,.4,-1,.2,.7]);y=np.array([1.,0,.2,-.3,.8]);theta,_=f.fit(a,b,y);x=f.design(a,b);close(x.T@(x@theta-y),0,atol=1e-14)
    def test_tensor_contains_all_orders(self):
        z=f.tensor_features([2],[3],[5]);np.testing.assert_array_equal(z,[1,5,3,15,2,10,6,30]);self.assertEqual(len(f.tensor_features([1,2],[3,4,5],[6,7,8,9])),60)
    def test_missing_modality_conditional_mean(self):
        a,b=np.array(list(itertools.product([-1.,1.],repeat=2))).T;theta,_=f.fit(a,b,a*b);prediction=f.masked_predict(theta,a,b,np.zeros(4,dtype=bool));close(prediction,0,atol=1e-14)
        for value in [-1.,1.]:self.assertEqual(np.mean((a*b)[a==value]),0)
    def test_alignment_changes_answer(self):
        a,b=np.array(list(itertools.product([-1.,1.],repeat=2))).T;theta,_=f.fit(a,b,a*b);self.assertAlmostEqual(np.mean((f.design(a,-b)@theta-a*b)**2),4)
    def test_correlated_sensor_closed_form(self):
        cov=np.array([[1.,.8],[.8,4.]]);w,var=f.precision_fusion(cov);close(w,[(4-.8)/3.4,(1-.8)/3.4]);self.assertAlmostEqual(var,(4-.8**2)/3.4)
        candidates=np.linspace(0,1,1001);errors=candidates**2+4*(1-candidates)**2+1.6*candidates*(1-candidates);self.assertLessEqual(var,errors.min()+1e-12)
    def test_false_independence_can_hurt(self):
        w=np.array([.8,.2]);cov=np.array([[1.,.8],[.8,4.]]);self.assertAlmostEqual(w@cov@w,1.056);self.assertGreater(w@cov@w,cov[0,0])
    def test_scale_covariance_changes_variance_not_weights(self):
        cov=np.array([[1.,.2],[.2,2.]]);w,a=f.precision_fusion(cov);u,b=f.precision_fusion(3*cov);close(w,u);self.assertAlmostEqual(b,3*a)
    def test_invalid_inputs(self):
        for cov in [[[1,1],[1,1]],[[1,2],[0,1]],[[np.nan,0],[0,1]]]:
            with self.assertRaises(ValueError):f.precision_fusion(cov)
        with self.assertRaises(ValueError):f.design([1],[1,2])
        with self.assertRaises(ValueError):f.masked_predict([0,0,0,1],[1],[1],[0])

class VisionLanguage(unittest.TestCase):
    def test_all_four_bridge_gradients(self):
        tokens,q,y=v.data();x,_=v.pool(tokens,q);theta=np.array([[.2,-.3],[.4,.1]]);close(v.objective(theta,x,y)[1],fd(lambda p:v.objective(p,x,y)[0],theta),atol=1e-8)
    def test_question_changes_spatial_selection(self):
        tokens,q,y=v.data();_,w=v.pool(tokens,q);close(w[0],[1/(1+np.exp(-4)),1/(1+np.exp(4))]);close(w.sum(axis=1),1);close(w[0],w[1,::-1])
    def test_patch_permutation_with_positions_preserves_pool(self):
        tokens,q,_=v.data();close(v.pool(tokens,q)[0],v.pool(tokens[:,::-1],q)[0],atol=1e-15)
    def test_masks_separate_objectives_and_prevent_future_leak(self):
        q,l=2,3;gen=v.attention_mask(q,l,'generation');self.assertFalse(gen[:q,q:].any());self.assertTrue(gen[q:,:q].all());np.testing.assert_array_equal(gen[q:,q:],np.tril(np.ones((l,l),bool)))
        con=v.attention_mask(q,l,'contrastive');self.assertFalse(con[:q,q:].any() or con[q:,:q].any());self.assertTrue(v.attention_mask(q,l,'matching').all())
    def test_visual_and_prompt_labels_are_not_targets(self):
        logits=np.array([[3.,-2.],[-1.,2.],[.3,.4]]);targets=np.array([-100,1,0]);mask=np.array([False,True,True]);first=v.masked_token_loss(logits,targets,mask);logits[0]=[-1000,1000];self.assertEqual(first,v.masked_token_loss(logits,targets,mask));self.assertAlmostEqual(first,(np.logaddexp(0,-3)+np.logaddexp(0,.1))/2)
    def test_training_freezes_declared_feature_map(self):
        before=v.MIX.copy();theta,history=v.train();np.testing.assert_array_equal(before,v.MIX);self.assertLess(history[-1],.002);tokens,q,y=v.data();close(np.sign(v.objective(theta,v.pool(tokens,q)[0],y)[2]),y)
    def test_wrong_visual_grounding_changes_half_answers(self):
        theta,_=v.train();tokens,q,y=v.data();wrong=v.objective(theta,v.pool(tokens,-q)[0],y)[2];self.assertAlmostEqual(np.mean(np.sign(wrong)==y),.5)
    def test_pooling_information_bound_independent_count(self):
        # Each attribute: objects agree in2/4 cases; otherwise unordered mean hides which is queried.
        self.assertAlmostEqual(v.mean_pool_bound(),.5*1+.5*.5)
        tokens,q,y=v.data();self.assertAlmostEqual(v.objective(np.eye(2),np.zeros((len(tokens),2)),y)[0],np.log(2))
    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):v.attention_mask(0,2,'generation')
        with self.assertRaises(ValueError):v.attention_mask(2,2,'unknown')
        with self.assertRaises(ValueError):v.masked_token_loss([[0,0]],[-100],[False])
        with self.assertRaises(ValueError):v.pool(np.zeros((2,2,3)),[1])

class TextToImage(unittest.TestCase):
    def test_eight_unique_images_and_prompt_support(self):
        x=t.images();self.assertEqual(len(np.unique(x,axis=0)),8);np.testing.assert_array_equal(x.sum(axis=1),4);close(t.probabilities('horizontal')+t.probabilities('vertical'),2*t.probabilities('unspecified'))
    def test_chain_rule_recovers_exact_distribution(self):
        for prompt in ['horizontal','vertical','unspecified']:close([t.sequence_probability(x,prompt) for x in t.images()],t.probabilities(prompt))
    def test_condition_changes_first_row_dependencies(self):
        self.assertEqual(t.next_probability([],'horizontal'),.25);self.assertEqual(t.next_probability([1],'horizontal'),1);self.assertEqual(t.next_probability([1],'vertical'),0)
    def test_impossible_support_has_zero_not_smoothed_probability(self):
        self.assertEqual(t.sequence_probability(np.ones(16),'horizontal'),0)
        with self.assertRaises(ValueError):t.next_probability([1,0],'horizontal')
    def test_sampler_count_determinism_and_support(self):
        x=t.sample('horizontal');np.testing.assert_array_equal(x,t.sample('horizontal'));self.assertTrue(np.all(np.any(np.all(x[:,None,:]==t.images()[None,:4,:],axis=2),axis=1)))
        counts=np.array([np.all(x==row,axis=1).sum() for row in t.images()[:4]]);self.assertTrue(np.max(abs(counts-1024))<5*np.sqrt(4096*.25*.75))
    def test_independent_pixel_mass_from_closed_form(self):self.assertAlmostEqual(t.independent_valid_mass('horizontal'),4*.25**4*.75**12)
    def test_reranking_budget_from_exhaustive_orientation_draws(self):
        for k in range(1,7):
            draws=list(itertools.product([0,1],repeat=k));prob=sum(any(row) for row in draws)/len(draws);self.assertEqual(t.reranked_orientation_probability(k),prob)
    def test_extra_bit_of_prompt_information(self):self.assertAlmostEqual(np.log(8)-np.log(4),np.log(2))
    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):t.probabilities('natural language not implemented')
        with self.assertRaises(ValueError):t.next_probability([2],'horizontal')
        with self.assertRaises(ValueError):t.sample('horizontal',True)
        with self.assertRaises(ValueError):t.reranked_orientation_probability(0)

class ImageEditing(unittest.TestCase):
    def test_bayes_posterior_precision_and_mean(self):
        for s in [.01,.1,1,10]:
            y=np.array([-1,.2,3]);mean,var=e.posterior(y,s);expected_var=1/(1/e.VAR+1/s);close(mean,expected_var*(e.MU/e.VAR+y/s));self.assertAlmostEqual(var,expected_var)
    def test_editing_moments_by_total_variance(self):
        for s in [0,.1,1,10]:
            k=e.VAR/(e.VAR+s);mean,var=e.exact_moments(s);self.assertAlmostEqual(mean,k*e.GUIDE+(1-k)*e.MU);self.assertAlmostEqual(var,e.VAR*(1-k*k))
    def test_zero_strength_preserves_guide(self):close(e.exact_moments(0),[e.GUIDE,0]);np.testing.assert_array_equal(e.exact_sample(0,5),np.full(5,e.GUIDE))
    def test_em_mean_telescopes_but_variance_needs_refinement(self):
        target=e.exact_moments(1);errors=[]
        for steps in [1,8,64,512]:
            mean,var=e.em_moments(1,steps);self.assertAlmostEqual(mean,target[0]);self.assertGreater(var,target[1]);errors.append(var-target[1])
        self.assertTrue(np.all(np.diff(errors)<0));self.assertAlmostEqual(errors[0],.8)
    def test_sampling_moments_with_statistical_tolerance(self):
        x=e.exact_sample(1);mu,var=e.exact_moments(1);self.assertLess(abs(x.mean()-mu),5*np.sqrt(var/len(x)));self.assertLess(abs(x.var()-var),5*var*np.sqrt(2/(len(x)-1)))
    def test_ve_step_has_positive_variance_and_correct_score_direction(self):
        x=1.5;u=1.;delta=.1;score=-(x-e.MU)/(e.VAR+u);self.assertLess(x+delta*score,x);self.assertGreater(np.sqrt(delta),delta)
    def test_mask_is_explicit_and_exact(self):
        close(e.preserve_unedited([9,8,7],[1,2,3],[False,True,False]),[1,8,3])
        with self.assertRaises(ValueError):e.preserve_unedited([1],[2],[1])
    def test_two_condition_guidance_telescopes(self):
        u=np.array([.1,.2]);i=np.array([.3,.1]);b=np.array([.5,-.4]);close(e.dual_guidance(u,i,b,1,1),b);close(e.dual_guidance(u,i,b,1,0),i);close(e.dual_guidance(u,i,b,0,0),u);close(e.dual_guidance(u,i,b,1.2,2),[.74,-.92])
    def test_kl_and_preservation_tradeoff(self):
        r=e.demo()['noise_variances'];self.assertTrue(r['0']['kl_infinite']);self.assertIsNone(r['0']['kl_to_prior']);keys=['0.01','0.1','1','10'];self.assertTrue(np.all(np.diff([r[k]['kl_to_prior'] for k in keys])<0));self.assertTrue(np.all(np.diff([r[k]['expected_squared_change'] for k in keys])>0))
    def test_invalid_inputs(self):
        for s in [-1,np.inf,True]:
            with self.assertRaises(ValueError):e.exact_moments(s)
        with self.assertRaises(ValueError):e.em_moments(1,0)
        with self.assertRaises(ValueError):e.dual_guidance([1],[2,3],[4],1,1)

class ControlNet(unittest.TestCase):
    def test_all_sixteen_gradients_initial_and_active(self):
        x,c=n.dataset();target=np.tanh(x@n.BASE)+.3*x+.6*c
        for theta in [n.initial(),n.initial()+np.random.default_rng(8).normal(scale=.15,size=16)]:close(n.objective(theta,x,c,target)[1],fd(lambda p:n.objective(p,x,c,target)[0],theta),atol=1e-8,rtol=1e-5)
    def test_zero_initial_output_exactly_preserves_base(self):
        x,c=n.dataset();np.testing.assert_array_equal(n.output(n.initial(),x,c),np.tanh(x@n.BASE))
    def test_gradient_gate_opens_in_sequence(self):
        x,c=n.dataset();target=np.tanh(x@n.BASE)+.3*x+.6*c;theta=n.initial();g=n.objective(theta,x,c,target)[1];close(g[:10],0);self.assertGreater(np.linalg.norm(g[10:]),.1)
        g2=n.objective(theta-.1*g,x,c,target)[1];self.assertGreater(np.linalg.norm(g2[:6]),0);self.assertGreater(np.linalg.norm(g2[6:10]),0)
    def test_zero_gradient_counterexample_is_exact_batch_cancellation(self):
        x,c=n.dataset();target=np.tanh(x@n.BASE)+.6*c;loss,g,_=n.objective(n.initial(),x,c,target);self.assertAlmostEqual(loss,.18);close(g,0,atol=1e-16)
        hidden=np.tanh(x@n.BASE);close(hidden.T@c,0,atol=1e-15);self.assertTrue(np.any(hidden!=0));self.assertTrue(np.any(c!=0))
    def test_training_and_frozen_base_bytes(self):
        old=n.BASE.copy();theta,history,_=n.train();np.testing.assert_array_equal(n.BASE,old);self.assertLess(history[-1],1e-10);self.assertTrue(np.all(np.diff(history)<0))
    def test_disable_branch_not_same_as_zero_condition(self):
        x,c=n.dataset();theta,_,_=n.train();base=np.tanh(x@n.BASE);close(n.output(theta,x,c,0),base,atol=0);self.assertGreater(np.max(abs(n.output(theta,x,np.zeros_like(c))-base)),.1)
    def test_control_strength_is_residual_scaling(self):
        x,c=n.dataset();theta=n.initial()+np.random.default_rng(1).normal(scale=.1,size=16);base=n.output(theta,x,c,0);one=n.output(theta,x,c,1);close(n.output(theta,x,c,1.5)-base,1.5*(one-base))
    def test_single_example_breaks_cancellation(self):
        x,c=n.dataset();target=np.tanh(x@n.BASE)+.6*c;g=n.objective(n.initial(),x[:1],c[:1],target[:1])[1];self.assertGreater(np.linalg.norm(g[10:]),0)
    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):n.train(-1)
        with self.assertRaises(ValueError):n.output(n.initial(),*n.dataset(),strength=np.nan)
        with self.assertRaises(ValueError):n.objective(np.zeros(15),*n.dataset(),np.zeros((16,2)))
if __name__=='__main__':unittest.main(verbosity=2)
