import copy,math,unittest
import numpy as np
import glove as m


def numeric_gradient(model,x,epsilon=1e-6):
    out={k:np.zeros_like(v) for k,v in model.items()}
    for key,array in model.items():
        for i in np.ndindex(array.shape):
            plus={k:v.copy() for k,v in model.items()};minus={k:v.copy() for k,v in model.items()}
            plus[key][i]+=epsilon;minus[key][i]-=epsilon
            out[key][i]=(m.loss_gradient(plus,x)[0]-m.loss_gradient(minus,x)[0])/(2*epsilon)
    return out


class GloveChecks(unittest.TestCase):
    def test_symmetric_inverse_distance_counts_by_hand(self):
        result=m.cooccurrences([['a','b','a']]);self.assertEqual(result['vocabulary'],('a','b'))
        np.testing.assert_array_equal(result['matrix'],[[1,2],[2,0]])
    def test_unweighted_and_left_only_policies_change_counts(self):
        np.testing.assert_array_equal(m.cooccurrences([['a','b','a']],weighted=False)['matrix'],[[2,2],[2,0]])
        np.testing.assert_array_equal(m.cooccurrences([['a','b','a']],symmetric=False)['matrix'],[[.5,1],[1,0]])
    def test_distinct_positions_with_same_word_create_diagonal_counts(self):
        np.testing.assert_array_equal(m.cooccurrences([['a','a']])['matrix'],[[2]])
    def test_sentence_boundaries_are_not_cooccurrences(self):
        np.testing.assert_array_equal(m.cooccurrences([['a'],[],['b']])['matrix'],np.zeros((2,2)))
    def test_window_distance_and_vocabulary_order(self):
        result=m.cooccurrences([['c','a','b']],window=1)
        self.assertEqual(result['vocabulary'],('a','b','c'))
        np.testing.assert_array_equal(result['matrix'],[[0,1,1],[1,0,0],[1,0,0]])
    def test_weight_function_zero_power_region_and_cap(self):
        np.testing.assert_allclose(m.weighting([0,.25,1,4],xmax=1,alpha=.5),[0,.5,1,1])
        self.assertEqual(m.weighting([3],xmax=3)[0],1.)
    def test_zero_count_is_not_a_log_one_regression_target(self):
        p=m.initialize(2,2);p['word_bias'][:]=7
        loss,g,d=m.loss_gradient(p,np.zeros((2,2)))
        self.assertEqual(loss,0);self.assertFalse(d['observed'].any())
        for value in g.values():np.testing.assert_array_equal(value,0)
    def test_half_scaled_loss_and_bias_derivative_by_hand(self):
        p=m.initialize(2,2)
        for k in p:p[k][:]=0
        x=np.array([[0,2.],[1.,0]]);f=(2/3)**.75
        loss,g,d=m.loss_gradient(p,x)
        self.assertAlmostEqual(loss,.5*f*math.log(2)**2)
        np.testing.assert_allclose(g['word_bias'],[-f*math.log(2),0]);np.testing.assert_allclose(g['context_bias'],[0,-f*math.log(2)])
        np.testing.assert_array_equal(g['word'],0)
    def test_all_parameter_gradients_match_central_differences(self):
        p=m.initialize(3,2);x=np.array([[0,2,1],[2,0,.5],[1,.5,0]])
        _,gradient,_=m.loss_gradient(p,x);numeric=numeric_gradient(p,x)
        for key in p:np.testing.assert_allclose(gradient[key],numeric[key],atol=2e-9,rtol=2e-6)
    def test_isolated_word_has_no_direct_gradient(self):
        p=m.initialize(3,2);x=np.array([[0,2,0],[1,0,0],[0,0,0]])
        _,g,_=m.loss_gradient(p,x)
        for key in ['word','context']:np.testing.assert_array_equal(g[key][2],0)
        for key in ['word_bias','context_bias']:self.assertEqual(g[key][2],0)
    def test_transposing_counts_and_swapping_tables_preserves_objective(self):
        p=m.initialize(3,2);x=np.array([[0,2,0],[1,0,.5],[0,3,0]])
        swapped={'word':p['context'],'context':p['word'],'word_bias':p['context_bias'],'context_bias':p['word_bias']}
        self.assertAlmostEqual(m.loss_gradient(p,x)[0],m.loss_gradient(swapped,x.T)[0])
    def test_opposite_bias_shift_preserves_all_pair_predictions(self):
        p=m.initialize(3,2);other=copy.deepcopy(p);other['word_bias']+=3;other['context_bias']-=3
        x=m.cooccurrences([['a','b','c']])['matrix']
        self.assertAlmostEqual(m.loss_gradient(p,x)[0],m.loss_gradient(other,x)[0])
    def test_invertible_coordinate_change_preserves_cross_scores_not_cosines(self):
        a=np.array([[1.,0.],[1.,1.]]);b=np.array([[.2,.5],[-.4,.3]]);t=np.diag([2.,.5])
        aa=a@t;bb=b@np.linalg.inv(t).T
        np.testing.assert_allclose(a@b.T,aa@bb.T)
        self.assertAlmostEqual(m.cosine(a[0],a[1]),1/math.sqrt(2));self.assertAlmostEqual(m.cosine(aa[0],aa[1]),2/math.sqrt(4.25))
        self.assertNotAlmostEqual(m.cosine(a[0],a[1]),m.cosine(aa[0],aa[1]))
    def test_uniform_count_scale_can_be_absorbed_in_bias_when_weights_saturated(self):
        p=m.initialize(2,2);x=np.array([[0,2],[1,0]])
        shifted=copy.deepcopy(p);shifted['word_bias']+=math.log(2)
        self.assertAlmostEqual(m.loss_gradient(p,x,xmax=1)[0],m.loss_gradient(shifted,2*x,xmax=1)[0])
    def test_training_decreases_exact_declared_objective(self):
        x=m.cooccurrences([['a','b','a'],['b','c']])['matrix'];p=m.initialize(3,2)
        fitted,trace=m.train(p,x,steps=40)
        self.assertEqual(len(trace),41);self.assertLess(trace[-1],trace[0]);self.assertTrue(all(b<a for a,b in zip(trace,trace[1:])))
        self.assertAlmostEqual(trace[-1],m.loss_gradient(fitted,x)[0])
    def test_training_and_counting_do_not_mutate_inputs(self):
        rows=[['a','b','a']];saved=copy.deepcopy(rows);x=m.cooccurrences(rows)['matrix'];p=m.initialize(2,2);old=copy.deepcopy(p);before=x.copy()
        m.train(p,x,steps=3);self.assertEqual(rows,saved);np.testing.assert_array_equal(x,before)
        for key in p:np.testing.assert_array_equal(p[key],old[key])
    def test_zero_steps_and_no_observations_preserve_parameters(self):
        p=m.initialize(2,2)
        for steps in [0,4]:
            fitted,trace=m.train(p,np.zeros((2,2)),steps=steps);self.assertEqual(trace,[0.])
            for key in p:np.testing.assert_array_equal(fitted[key],p[key])
    def test_seeded_initialization_and_unicode_counts(self):
        a=m.initialize(2,2);b=m.initialize(2,2);np.testing.assert_array_equal(a['word'],b['word'])
        self.assertFalse(np.array_equal(a['word'],a['context']))
        r=m.cooccurrences([['é','e\u0301']]);self.assertEqual(len(r['vocabulary']),2)
    def test_invalid_counts_parameters_and_hyperparameters(self):
        p=m.initialize(2,2)
        for x in [np.zeros((3,3)),[[-1,0],[0,1]],[[math.nan,0],[0,1]]]:
            with self.assertRaises(ValueError):m.loss_gradient(p,x)
        for options in [{'xmax':0},{'alpha':0},{'alpha':2},{'xmax':True}]:
            with self.assertRaises(ValueError):m.weighting([1],**options)
        for rows in [[],[[]],'a b',[['\ud800']],[['']]]:
            with self.assertRaises(ValueError):m.cooccurrences(rows)
        with self.assertRaises(ValueError):m.cooccurrences([['a']],window=True)
    def test_nonfinite_and_overflow_are_errors_zero_cosine_undefined(self):
        p=m.initialize(2,2);p['word'][:]=1e308;p['context'][:]=1e308
        with self.assertRaises(ValueError):m.loss_gradient(p,np.ones((2,2)))
        self.assertIsNone(m.cosine([0,0],[1,0]))
        self.assertAlmostEqual(m.cosine([1e300,0],[1e300,0]),1)


if __name__=='__main__':unittest.main()
