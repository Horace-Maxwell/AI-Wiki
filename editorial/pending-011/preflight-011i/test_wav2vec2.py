import unittest
import numpy as np
import wav2vec2 as m


class Wav2VecChecks(unittest.TestCase):
    def test_convolution_geometry_and_finite_end_effect(self):
        self.assertEqual(m.geometry(16000),dict(frames=49,stride_samples=320,receptive_field_samples=400))
        self.assertEqual(m.geometry(400)['frames'],1);self.assertEqual(m.geometry(719)['frames'],1);self.assertEqual(m.geometry(720)['frames'],2)
    def test_overlapping_spans_are_a_union(self):
        starts=[2,4];mask=m.span_mask(12,starts,4)
        np.testing.assert_array_equal(np.flatnonzero(mask),np.arange(2,8));self.assertEqual(starts,[2,4]);self.assertEqual(int(mask.sum()),6)
    def test_product_codes_concatenate_group_entries(self):
        r=m.demo();e=np.array(r['books']);choices=np.array(r['quantized']['choices'])
        expected=np.array([np.concatenate([e[g,k] for g,k in enumerate(row)]) for row in choices])
        np.testing.assert_array_equal(r['quantized']['features'],expected)
    def test_temperature_changes_soft_weights_but_not_fixed_noise_argmax(self):
        l=np.array([[[.2,-.1]]]);e=np.array([[[-1.],[1.]]]);a=m.quantize(l,e,.2);b=m.quantize(l,e,2.)
        np.testing.assert_array_equal(a['choices'],b['choices']);self.assertGreater(a['probabilities'][0,0,0],b['probabilities'][0,0,0])
    def test_explicit_gumbel_noise_matches_inverse_transform(self):
        l=np.zeros((1,1,2));e=np.array([[[-1.],[1.]]]);u=np.array([[[.2,.8]]]);r=m.quantize(l,e,.5,u)
        np.testing.assert_allclose(r['probabilities'],m.softmax(-np.log(-np.log(u))/.5));self.assertEqual(r['choices'][0,0],1)
    def test_soft_quantizer_vjp_by_central_difference(self):
        l=np.array([[[.2,-.1,.3]],[[.4,.1,-.2]]]);e=np.array([[[1.,.2],[-.3,1.],[.5,-.8]]]);u=np.array([[.3,-.2],[-.1,.4]]);g=m.quantizer_vjp(l,e,u,hard=False);eps=1e-5
        for key,x in [('logits',l),('books',e)]:
            for i in np.ndindex(x.shape):
                plus=x.copy();minus=x.copy();plus[i]+=eps;minus[i]-=eps
                f=lambda v:float(np.sum(m.quantize(v if key=='logits' else l,v if key=='books' else e,hard=False)['features']*u))
                self.assertAlmostEqual(g[key][i],(f(plus)-f(minus))/(2*eps),delta=2e-10)
    def test_straight_through_is_not_hard_forward_derivative(self):
        l=np.array([[[.2,-.1]]]);e=np.array([[[-1.],[1.]]]);g=m.quantizer_vjp(l,e,[[1.]])['logits'];plus=l.copy();minus=l.copy();plus[0,0,0]+=1e-5;minus[0,0,0]-=1e-5
        derivative=(m.quantize(plus,e)['features']-m.quantize(minus,e)['features'])/(2e-5)
        np.testing.assert_array_equal(derivative,0);self.assertGreater(abs(g[0,0,0]),.5)
    def test_diversity_gradient_by_central_difference(self):
        l=np.random.default_rng(3).normal(size=(3,2,3));g=m.diversity(l)['gradient'];eps=1e-5
        for i in np.ndindex(l.shape):
            a=l.copy();b=l.copy();a[i]+=eps;b[i]-=eps;self.assertAlmostEqual(g[i],(m.diversity(a)['loss']-m.diversity(b)['loss'])/(2*eps),delta=2e-10)
        np.testing.assert_allclose(g.sum(axis=-1),0,atol=1e-14)
    def test_entropy_of_average_is_not_average_entropy(self):
        l=np.array([[[8.,-8.]],[[-8.,8.]]]);r=m.diversity(l);p=m.softmax(l)
        self.assertAlmostEqual(r['entropy'][0],np.log(2));self.assertLess(float(-(p*np.log(p)).sum(axis=-1).mean()),1e-4);self.assertAlmostEqual(r['loss'],0)
    def test_probability_perplexity_is_not_deterministic_code_usage(self):
        r=m.diversity(np.zeros((4,2,3)));self.assertAlmostEqual(r['probability_perplexity'],6);self.assertAlmostEqual(r['code_perplexity'],2);self.assertAlmostEqual(r['loss'],0)
    def test_two_orthogonal_targets_by_hand(self):
        r=m.contrastive([[1,0],[0,1]],[[1,0],[0,1]],[[1],[0]],kappa=1)
        self.assertAlmostEqual(r['loss'],np.log1p(np.exp(-1)))
    def test_cosine_context_and_target_gradients_by_central_difference(self):
        c=np.array([[1.,.2],[.2,1.],[-.7,.4]]);q=np.array([[.8,.3],[-.2,.9],[-1.,-.2]]);ix=[[1,2],[0,2],[0,1]];g=m.contrastive(c,q,ix);eps=1e-5
        for key,x in [('context_gradient',c),('target_gradient',q)]:
            for i in np.ndindex(x.shape):
                a=x.copy();b=x.copy();a[i]+=eps;b[i]-=eps
                f=lambda v:m.contrastive(v if key=='context_gradient' else c,v if key=='target_gradient' else q,ix)['loss']
                self.assertAlmostEqual(g[key][i],(f(a)-f(b))/(2*eps),delta=3e-9)
    def test_equal_positive_negatives_are_removed(self):
        r=m.demo()['duplicate_example'];self.assertEqual(r['loss'],0);np.testing.assert_array_equal(np.array(r['probabilities'])[:,1],0);np.testing.assert_array_equal(r['context_gradient'],0)
    def test_repeated_negative_indices_count_with_multiplicity(self):
        r=m.contrastive([[1,0],[0,1]],[[1,0],[0,1]],[[1,1],[0,0]],kappa=1)
        self.assertAlmostEqual(r['loss'],np.log1p(2*np.exp(-1)))
    def test_training_decreases_only_the_declared_context_objective(self):
        r=m.demo();self.assertTrue((np.diff(r['training_losses'])<0).all());self.assertAlmostEqual(r['training_losses'][-1],.46435581738626663)
    def test_reject_invalid_shapes_probabilities_and_parameters(self):
        l=np.zeros((1,1,2));e=np.ones((1,2,1))
        for tau in [0,True,float('nan'),'bad']:
            with self.assertRaises(ValueError):m.quantize(l,e,tau)
        for bad in [np.zeros_like(l),np.ones_like(l),np.full_like(l,np.nan)]:
            with self.assertRaises(ValueError):m.quantize(l,e,uniforms=bad)
        with self.assertRaises(ValueError):m.span_mask(8,[1,1],2)
        with self.assertRaises(ValueError):m.contrastive([[0,0],[1,0]],[[1,0],[0,1]],[[1],[0]])
        with self.assertRaises(ValueError):m.contrastive([[1,0],[0,1]],[[1,0],[0,1]],[[0],[1]])
