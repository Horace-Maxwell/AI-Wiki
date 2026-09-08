import copy,itertools,math,unittest
import numpy as np
import contextual as m


class ContextualChecks(unittest.TestCase):
    def test_all_bptt_parameters_match_finite_differences_with_repeated_inputs(self):
        p=m.initialize([['a','b','a']],dim=2);words=['a','b','a'];_,gradient,_=m.loss_gradient(p,words);epsilon=1e-6
        for key in m.PARAMETERS:
            expected=np.zeros_like(p[key])
            for index in np.ndindex(p[key].shape):
                plus=copy.deepcopy(p);minus=copy.deepcopy(p);plus[key][index]+=epsilon;minus[key][index]-=epsilon
                expected[index]=(m.loss_gradient(plus,words)[0]-m.loss_gradient(minus,words)[0])/(2*epsilon)
            np.testing.assert_allclose(gradient[key],expected,rtol=3e-5,atol=2e-8)
    def test_forward_predictions_do_not_see_the_current_target_or_future(self):
        p=m.initialize([['a','b','c']]);left=m.token_probabilities(p,['a','b','a']);right=m.token_probabilities(p,['a','b','c'])
        np.testing.assert_array_equal(left,right)
        np.testing.assert_array_equal(m.token_probabilities(p,['b'])[0],left[0])
    def test_backward_predictions_do_not_see_current_target_or_past(self):
        p=m.initialize([['a','b','c']]);left=m.token_probabilities(p,['a','b','c'],'backward');right=m.token_probabilities(p,['c','b','c'],'backward')
        np.testing.assert_array_equal(left,right);np.testing.assert_array_equal(left[-1],m.token_probabilities(p,['a'],'backward')[0])
    def test_static_row_is_shared_but_contextual_layers_change(self):
        p=m.initialize([['river','bank','floods'],['central','bank','lends']]);a=m.represent(p,['river','bank','floods']);b=m.represent(p,['central','bank','lends'])
        np.testing.assert_array_equal(a['layers'][0,1],b['layers'][0,1]);self.assertFalse(np.allclose(a['layers'][1:,1],b['layers'][1:,1]))
    def test_reversal_and_direction_swap_preserve_aligned_representations(self):
        p=m.initialize([['a','b','c']],dim=2);q=copy.deepcopy(p)
        for layer in (0,1):
            for part in ('x','h','b'):
                q[f'forward_{part}{layer}']=p[f'backward_{part}{layer}'].copy();q[f'backward_{part}{layer}']=p[f'forward_{part}{layer}'].copy()
        a=m.represent(p,['a','b','c'])['layers'];b=m.represent(q,['c','b','a'])['layers'][:,::-1]
        np.testing.assert_allclose(a,np.concatenate([b[:,:,2:],b[:,:,:2]],axis=2),atol=1e-15)
        self.assertAlmostEqual(m.loss_gradient(p,['a','b','c'])[0],m.loss_gradient(q,['c','b','a'])[0])
    def test_each_direction_normalizes_but_the_product_needs_its_own_partition(self):
        p=m.initialize([['a','b']],dim=2);canonical=['unseen','a','b'];totals=[0.,0.,0.]
        for ids in itertools.product(range(3),repeat=2):
            words=[canonical[i] for i in ids];_,_,info=m.loss_gradient(p,words);values=[]
            for direction in m.DIRECTIONS:
                probabilities=m.token_probabilities(p,words,direction);joint=math.prod(probabilities[i,index] for i,index in enumerate(ids))
                self.assertAlmostEqual(math.log(joint),info[direction+'_log_probability']);values.append(joint)
            totals[0]+=values[0];totals[1]+=values[1];totals[2]+=values[0]*values[1]
        self.assertAlmostEqual(totals[0],1.);self.assertAlmostEqual(totals[1],1.);self.assertLess(totals[2],.2)
    def test_two_directions_share_parameters_not_an_input_output_weight_tie(self):
        p=m.initialize([['a','b']]);_,g,_=m.loss_gradient(p,['a','b'])
        self.assertEqual(p['embedding'].shape,p['output'].shape);self.assertFalse(np.array_equal(p['embedding'],p['output']))
        self.assertGreater(np.linalg.norm(g['embedding']),0.);self.assertGreater(np.linalg.norm(g['output']),0.)
    def test_mixture_hand_values_and_gradient(self):
        layers=np.array([[[1.,0.]],[[0.,2.]],[[2.,1.]]]);upstream=np.array([[1.,-1.]])
        output,w,_=m.mix(layers,gamma=2.);g=m.mix_gradient(layers,upstream,gamma=2.)
        np.testing.assert_allclose(output,[[2,2]]);np.testing.assert_allclose(w,[1/3]*3)
        np.testing.assert_allclose(g['logits'],[2/3,-4/3,2/3]);self.assertAlmostEqual(g['gamma'],0.)
        np.testing.assert_allclose(g['layers'],np.tile([[[2/3,-2/3]]],(3,1,1)))
    def test_mixture_gradients_match_finite_differences(self):
        rng=np.random.default_rng(3);layers=rng.normal(size=(3,2,4));upstream=rng.normal(size=(2,4));logits=np.array([.1,-.4,.2]);gamma=1.7;eps=1e-6;actual=m.mix_gradient(layers,upstream,logits,gamma)
        def objective(x,s,c):return float(np.sum(m.mix(x,s,c)[0]*upstream))
        for i in range(3):
            a=logits.copy();b=logits.copy();a[i]+=eps;b[i]-=eps
            self.assertAlmostEqual(actual['logits'][i],(objective(layers,a,gamma)-objective(layers,b,gamma))/(2*eps),places=7)
        self.assertAlmostEqual(actual['gamma'],(objective(layers,logits,gamma+eps)-objective(layers,logits,gamma-eps))/(2*eps),places=7)
        for index in np.ndindex(layers.shape):
            a=layers.copy();b=layers.copy();a[index]+=eps;b[index]-=eps
            self.assertAlmostEqual(actual['layers'][index],(objective(a,logits,gamma)-objective(b,logits,gamma))/(2*eps),places=7)
    def test_mix_offset_invariance_and_zero_scale(self):
        x=np.arange(12,dtype=float).reshape(3,2,2);a=m.mix(x,[1,2,3])[0];b=m.mix(x,[101,102,103])[0]
        np.testing.assert_allclose(a,b);g=m.mix_gradient(x,np.ones((2,2)),gamma=0.)
        np.testing.assert_array_equal(m.mix(x,gamma=0.)[0],0.);np.testing.assert_array_equal(g['logits'],0.);np.testing.assert_array_equal(g['layers'],0.);self.assertGreater(g['gamma'],0.)
    def test_oov_spellings_are_the_same_class_without_a_character_encoder(self):
        p=m.initialize([['a','b']]);a=m.represent(p,['new-one','a']);b=m.represent(p,['new-two','a']);np.testing.assert_array_equal(a['vectors'],b['vectors']);self.assertEqual(p['vocabulary'],['<UNK>','a','b'])
    def test_empty_sequence_has_no_targets_and_keeps_tensor_shapes(self):
        p=m.initialize([['a']]);value,g,info=m.loss_gradient(p,[]);r=m.represent(p,[])
        self.assertEqual(value,0.);self.assertEqual(info['targets'],0);self.assertEqual(r['layers'].shape,(3,0,6));self.assertEqual(m.token_probabilities(p,[]).shape,(0,2))
        for v in g.values():np.testing.assert_array_equal(v,0.)
    def test_batch_loss_is_weighted_by_targets_not_sentence_count(self):
        corpus=[['a'],['a','b','a'],[]];p=m.initialize(corpus);_,trace=m.train(p,corpus,steps=0)
        expected=sum(len(row)*m.loss_gradient(p,row)[0] for row in corpus)/4
        self.assertAlmostEqual(trace[0],expected)
    def test_training_decreases_loss_without_mutating_initial_parameters(self):
        corpus=[['a','b'],['b','a','b']];p=m.initialize(corpus,dim=2);original=copy.deepcopy(p);_,trace=m.train(p,corpus,steps=15)
        self.assertLess(trace[-1],trace[0]);self.assertTrue(all(b<=a for a,b in zip(trace,trace[1:])))
        for k in m.PARAMETERS:np.testing.assert_array_equal(p[k],original[k])
    def test_representation_and_mixing_do_not_mutate_encoder(self):
        p=m.initialize([['a','b']]);old=copy.deepcopy(p);r=m.represent(p,['a','b']);m.mix_gradient(r['layers'],np.ones((2,6)))
        for k in m.PARAMETERS:np.testing.assert_array_equal(p[k],old[k])
    def test_shapes_nonfinite_values_and_explicit_input_domain(self):
        p=m.initialize([['a']]);q=copy.deepcopy(p);q['output']=np.zeros((5,3))
        with self.assertRaises(ValueError):m.loss_gradient(q,['a'])
        with self.assertRaises(ValueError):m.represent(p,['<UNK>'])
        with self.assertRaises(ValueError):m.mix(np.zeros((3,1,2)),float('nan'))
        with self.assertRaises(ValueError):m.mix(np.zeros((3,1,2)),gamma=float('inf'))
        with self.assertRaises(ValueError):m.train(p,[[]])
        q=copy.deepcopy(p);q['embedding'][:]=1e308;q['forward_x0'][:]=1e308
        with self.assertRaises(ValueError):m.represent(q,['a'])
    def test_large_shared_logit_offset_does_not_cancel_cross_entropy(self):
        p=m.initialize([['a','b']],dim=2)
        for key in m.PARAMETERS:p[key][:]=0
        p['output_bias'][:]=1e20
        loss,_,_=m.loss_gradient(p,['a','b']);self.assertAlmostEqual(loss,math.log(3))
    def test_large_common_output_components_preserve_small_class_contrasts(self):
        p=m.initialize([['a','b']],dim=2);p['output'][:,0]=0.;q=copy.deepcopy(p)
        q['output'][:,0]=1e20;q['output_bias'][:]=1e20
        left,lg,_=m.loss_gradient(p,['a','b','a']);right,rg,_=m.loss_gradient(q,['a','b','a'])
        self.assertAlmostEqual(left,right,places=12)
        np.testing.assert_allclose(m.token_probabilities(p,['a','b']),m.token_probabilities(q,['a','b']),atol=1e-14)
        for k in m.PARAMETERS:np.testing.assert_allclose(lg[k],rg[k],atol=1e-13)
    def test_large_softmax_logits_are_stable(self):
        probability,z=m.softmax([2000,0,-2000]);np.testing.assert_array_equal(probability,[1,0,0]);self.assertEqual(z,2000)
if __name__=='__main__':unittest.main()
