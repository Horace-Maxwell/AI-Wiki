"""Independent algebra, enumeration, gradient and boundary checks for012h."""
import unittest
import numpy as np
import causal_masking as c
import positional_encoding as p
import rotary_embeddings as r
import relative_position as s
import encoder_only_models as e
import decoder_only_models as d


def fd(f,x,epsilon=1e-6):
    out=np.empty_like(x)
    for i in range(len(x)):
        a=x.copy();b=x.copy();a[i]+=epsilon;b[i]-=epsilon;out[i]=(f(a)-f(b))/(2*epsilon)
    return out


class Causal(unittest.TestCase):
    def test_rectangular_absolute_indices(self):
        np.testing.assert_array_equal(c.causal_mask([3,4],[0,1,2,3,4]),[[1,1,1,1,0],[1,1,1,1,1]])
    def test_padding_and_noncontiguous_positions(self):
        np.testing.assert_array_equal(c.causal_mask([2,7],[0,2,5],[True,False,True]),[[1,0,0],[1,0,1]])
    def test_uniform_allowed_mean(self):
        y,a=c.attention(np.zeros((2,1)),np.zeros((3,1)),np.array([[2],[4],[8]]),np.array([[1,1,0],[1,1,1]],bool))
        np.testing.assert_allclose(y[:,0],[3,14/3]);self.assertEqual(a[0,2],0)
    def test_all_masked_rejected(self):
        with self.assertRaises(ValueError):c.attention([[1]],[[1]],[[1]],np.zeros((1,1),bool))
    def test_invalid_shape_and_mask(self):
        with self.assertRaises(ValueError):c.causal_mask([.5],[0])
        with self.assertRaises(ValueError):c.attention([[1]],[[1]],[[1]],[[1]])
    def test_multilayer_future_isolation(self):
        result=c.demo();self.assertEqual(result['causal_prefix_change'],0);self.assertGreater(result['unmasked_prefix_change'],.1);self.assertEqual(result['cached_chunk_error'],0)
    def test_residual_bypasses_strict_attention(self):
        x=np.array([1.,-1.,1.]);residual=x.copy();strict=np.tril(np.ones((3,3)),k=-1)
        np.testing.assert_array_equal(np.diag(strict),0);np.testing.assert_array_equal(residual,x)
        self.assertEqual(c.demo()['unshifted_copy_accuracy'],1)
    def test_single_key_and_extreme_logits(self):
        y,a=c.attention([[100]],[[100],[-100]],[[2],[99]],np.ones((1,2),bool));self.assertAlmostEqual(float(y[0,0]),2);self.assertAlmostEqual(float(a.sum()),1)


class Positional(unittest.TestCase):
    def test_zero_and_norm(self):
        z=p.sinusoidal([0,1,200],8);np.testing.assert_allclose(z[0],[0,1]*4);np.testing.assert_allclose(np.sum(z*z,axis=1),4)
    def test_shift_hand_block(self):
        np.testing.assert_allclose(p.shift_matrix(np.pi/2,2),[[0,1],[-1,0]],atol=1e-15)
    def test_shift_composition(self):
        np.testing.assert_allclose(p.shift_matrix(2)@p.shift_matrix(3),p.shift_matrix(5),atol=1e-15)
    def test_dot_cosine_identity(self):
        x=p.sinusoidal([2,9],8);self.assertAlmostEqual(float(x[0]@x[1]),sum(np.cos(7*10000**(-2*i/8)) for i in range(4)))
    def test_permutation_and_content_breaking(self):
        x=p.demo();self.assertLess(x['no_position_permutation_error'],1e-12);self.assertGreater(x['fixed_position_permutation_gap'],.1);self.assertGreater(x['additive_content_dot_shift_gap'],.1)
    def test_defined_positions_not_extrapolation_guarantee(self):
        x=p.demo();self.assertLess(x['train_mse'],1e-20);self.assertGreater(x['future_mse'],.1)
    def test_invalid_width_position_and_base(self):
        for args in [([0],3,10000),([np.nan],2,10000),([0],2,1),([],2,10000)]:
            with self.assertRaises(ValueError):p.sinusoidal(*args)


class Rotary(unittest.TestCase):
    def test_quarter_turn(self):
        np.testing.assert_allclose(r.rotate([[1,0]],[np.pi/2]),[[0,1]],atol=1e-15)
    def test_inverse_and_norm(self):
        x=np.array([[1.,2.,3.,4.]]);rot=r.rotate(x,[13]);np.testing.assert_allclose(r.rotate(rot,[-13]),x,atol=1e-14);self.assertAlmostEqual(float(np.linalg.norm(rot)),float(np.linalg.norm(x)))
    def test_composition(self):
        x=np.array([[2.,3.,4.,5.]]);np.testing.assert_allclose(r.rotate(r.rotate(x,[3]),[5]),r.rotate(x,[8]),atol=1e-14)
    def test_relative_sign(self):
        self.assertAlmostEqual(float(r.scores([[1,0]],[[0,1]],[0],[np.pi/2])[0,0]),-1/np.sqrt(2))
    def test_same_offset_and_cache(self):
        x=r.demo();self.assertLess(x['relative_identity_error'],1e-12);self.assertLess(x['common_offset_error'],1e-12);self.assertEqual(x['cached_offset_error'],0);self.assertGreater(x['wrongly_reset_query_gap'],.1)
    def test_no_monotonic_distance_theorem(self):
        x=r.rotate([[1,0],[1,0]],[np.pi,2*np.pi])[:,0];np.testing.assert_allclose(x,[-1,1],atol=1e-14)
    def test_scale_is_not_translation(self):self.assertGreater(r.demo()['doubled_positions_gap'],.1)
    def test_invalid_shapes_and_base(self):
        for args in [([[1,2,3]],[0]),([[1,2]],[0,1]),([[np.nan,0]],[0]),([[1,0]],[0],1)]:
            with self.assertRaises(ValueError):r.rotate(*args)


class Relative(unittest.TestCase):
    def test_key_minus_query_sign(self):np.testing.assert_array_equal(s.offsets([2],[0,2,8],2),[[0,2,4]])
    def test_scalar_hand_attention(self):
        y,a,score=s.relative_attention([[1]],[[0],[0]],[[2],[4]],[0],[0,1],[[0],[0],[np.log(3)]],[[0],[0],[10]])
        np.testing.assert_allclose(a,[[.25,.75]]);np.testing.assert_allclose(y,[[11]])
    def test_zero_relative_recovers_content(self):
        y,a,z=s.relative_attention([[2]],[[1],[3]],[[4],[7]],[0],[0,1],np.zeros((3,1)),np.zeros((3,1)))
        weights=np.exp([2.,6.]);weights/=weights.sum();np.testing.assert_allclose(z,[[2,6]]);np.testing.assert_allclose(y,[[weights@[4,7]]])
    def test_value_table_changes_output_not_weights(self):
        x=s.demo();self.assertEqual(x['value_terms_weight_error'],0);self.assertGreater(x['value_terms_output_gap'],.1)
    def test_translation_and_clipping(self):
        x=s.demo();self.assertEqual(x['translation_error'],0);np.testing.assert_allclose(x['clipped_logits'][1:],[x['clipped_logits'][1]]*3)
    def test_query_dependent_term_not_static_bias(self):
        x=s.demo()['opposite_query_relative_logits'];self.assertAlmostEqual(x[0],-x[1]);self.assertGreater(x[0],0)
    def test_radius_zero_and_rejections(self):
        np.testing.assert_array_equal(s.offsets([0],[0,1],0),[[0,0]])
        with self.assertRaises(ValueError):s.offsets([.1],[0],2)
        with self.assertRaises(ValueError):s.relative_attention([[1]],[[1]],[[1]],[0],[0],[[0],[0]],[[0],[0]])


class Encoder(unittest.TestCase):
    def test_readout_gradient(self):
        w=np.array([.3,-.4]);h=np.array([-.8,.4,.9]);y=np.array([.1,.3,.9])
        np.testing.assert_allclose(e.loss_gradient(w,h,y)[1],fd(lambda x:e.loss_gradient(x,h,y)[0],w),atol=1e-9)
    def test_mask_is_an_input_token_not_an_attention_mask(self):
        h,a=e.context([[0,2,1]]);self.assertGreater(a[1],0);self.assertAlmostEqual(float(h[0]),a[2]-a[0])
    def test_left_only_cannot_observe_right(self):
        h,a=e.context([[0,2,0],[0,2,1]],False);self.assertEqual(h[0],h[1]);self.assertEqual(a[2],0)
    def test_bidirectional_observes_right(self):
        h,a=e.context([[0,2,0],[0,2,1]]);self.assertAlmostEqual(float(h[1]-h[0]),2*a[2])
    def test_population_optima(self):
        x=e.demo();self.assertAlmostEqual(x['models']['left_only']['loss'],np.log(2));self.assertLess(abs(x['models']['bidirectional']['loss']-(-.9*np.log(.9)-.1*np.log(.1))),1e-6)
    def test_pseudolikelihood_not_joint(self):
        # Two agreeing outcomes: .9*.9 each; two disagreeing outcomes: .1*.1 each.
        self.assertAlmostEqual(e.demo()['product_of_conditionals_mass'],2*.9**2+2*.1**2);self.assertEqual(e.demo()['joint_mass'],1)
    def test_no_cross_row_leakage(self):
        a=e.context([[0,2,1]])[0];b=e.context([[0,2,1],[1,2,0]])[0];self.assertEqual(a[0],b[0])
    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):e.context([[0,3,1]])
        with self.assertRaises(ValueError):e.loss_gradient([0,0],[1],[2])


class Decoder(unittest.TestCase):
    def test_all_parameter_gradients(self):
        x,y,_=d.dataset();w=np.random.default_rng(5).normal(0,.3,19);loss,g=d.objective(w,x[:5],y[:5]);self.assertTrue(np.isfinite(loss));np.testing.assert_allclose(g,fd(lambda t:d.objective(t,x[:5],y[:5])[0],w),atol=2e-9,rtol=2e-5)
    def test_zero_model_uniform(self):
        x,y,bits=d.dataset();z,_=d.forward(np.zeros(19),x);np.testing.assert_array_equal(z,0);self.assertAlmostEqual(d.objective(np.zeros(19),x,y)[0],np.log(2))
    def test_shifted_inputs(self):
        x,y,bits=d.dataset();np.testing.assert_array_equal(x[:,0,0],0);np.testing.assert_array_equal(x[:,1:,0],2*bits[:,:-1]-1);np.testing.assert_array_equal(y[:,0],.5)
    def test_cache_all_chunkings(self):
        x,_,_=d.dataset();w=np.random.default_rng(7).normal(0,.2,19);z,_=d.forward(w,x)
        for cuts in [[0,1,2,3,4],[0,2,4],[0,3,4],[0,4]]:
            past=None;pieces=[]
            for i,j in zip(cuts,cuts[1:]):a,past=d.cached(w,x[:,i:j],past);pieces.append(a)
            np.testing.assert_allclose(np.concatenate(pieces,axis=1),z,atol=1e-14)
    def test_future_isolation_with_nonzero_model(self):
        x,_,_=d.dataset();w=np.random.default_rng(4).normal(0,.5,19);changed=x.copy();changed[:,2:]+=3
        np.testing.assert_allclose(d.forward(w,x)[0][:,:2],d.forward(w,changed)[0][:,:2],atol=0)
    def test_normalized_autoregressive_joint(self):
        x,_,bits=d.dataset();w=np.random.default_rng(11).normal(0,.6,19);p=d.probabilities(d.forward(w,x)[0]);mass=np.prod(np.where(bits,p,1-p),axis=1);self.assertAlmostEqual(float(mass.sum()),1)
    def test_full_prefix_agreement(self):
        x,_,_=d.dataset();w=np.random.default_rng(11).normal(0,.6,19);full=d.forward(w,x)[0]
        for n in range(1,5):np.testing.assert_allclose(d.forward(w,x[:,:n])[0],full[:,:n],atol=1e-14)
    def test_optimization_floor(self):
        result=d.demo();self.assertLess(result['conditional_loss']-result['optimal_conditional_loss'],1e-5);self.assertGreaterEqual(result['conditional_loss']-result['optimal_conditional_loss'],-1e-12);self.assertLess(result['maximum_conditional_probability_error'],.004)
    def test_cache_size(self):self.assertEqual(d.demo()['cache_scalars'],2*16*4*2)
    def test_invalid_parameters_targets_cache(self):
        x,y,_=d.dataset()
        with self.assertRaises(ValueError):d.forward(np.zeros(18),x)
        with self.assertRaises(ValueError):d.objective(np.zeros(19),x,np.full_like(y,2))
        with self.assertRaises(ValueError):d.cached(np.zeros(19),x,(np.zeros((2,1,2)),np.zeros((2,1,2))))


if __name__=='__main__':unittest.main(verbosity=2)
