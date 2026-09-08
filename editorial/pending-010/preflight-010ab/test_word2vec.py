import copy,itertools,math,unittest
import numpy as np
import word2vec as m


def numeric_gradient(model,objective,epsilon=1e-6):
    result={k:np.zeros_like(v) for k,v in model.items()}
    for key,array in model.items():
        for index in np.ndindex(array.shape):
            plus={k:v.copy() for k,v in model.items()};minus={k:v.copy() for k,v in model.items()}
            plus[key][index]+=epsilon;minus[key][index]-=epsilon
            result[key][index]=(objective(plus)-objective(minus))/(2*epsilon)
    return result


class Word2vecChecks(unittest.TestCase):
    def test_fixed_window_events_preserve_boundaries_and_roles(self):
        v=m.vocabulary([['a','b','c'],['d','e'],[],['z']]);rows=m.examples(v)
        decoded=[(v['words'][r['input'][0]],v['words'][r['target']]) for r in rows]
        self.assertEqual(decoded,[('a','b'),('b','a'),('b','c'),('c','b'),('d','e'),('e','d')])
        self.assertNotIn(('c','d'),decoded)
    def test_cbow_contexts_include_both_sides_without_self_position(self):
        v=m.vocabulary([['a','b','a']]);rows=m.examples(v,kind='cbow')
        self.assertEqual(rows,[{'input':[1],'target':0},{'input':[0,0],'target':1},{'input':[1],'target':0}])
    def test_wide_window_covers_all_other_positions_once(self):
        v=m.vocabulary([['a','b','c']]);self.assertEqual(len(m.examples(v,window=9)),6)
    def test_counts_vocab_case_and_unicode_are_explicit(self):
        v=m.vocabulary([['A','a','é','e\u0301','a']]);self.assertEqual(v['words'],('A','a','e\u0301','é'))
        np.testing.assert_array_equal(v['counts'],[1,2,1,1])
    def test_uniform_softmax_hand_loss_and_gradient(self):
        model={'input':np.array([[1.,0.],[0.,1.],[1.,1.]]),'output':np.zeros((3,2))}
        loss,g,d=m.loss_gradient(model,[0,1],2)
        self.assertAlmostEqual(loss,math.log(3));np.testing.assert_allclose(d['probabilities'],[1/3]*3)
        np.testing.assert_allclose(g['output'],[[1/6,1/6],[1/6,1/6],[-1/3,-1/3]])
        np.testing.assert_array_equal(g['input'],0)
    def test_softmax_gradient_finite_difference_with_repeated_context(self):
        model=m.initialize(3,2)
        loss,g,_=m.loss_gradient(model,[0,0,1],2);n=numeric_gradient(model,lambda p:m.loss_gradient(p,[0,0,1],2)[0])
        for k in g:np.testing.assert_allclose(g[k],n[k],atol=2e-9,rtol=2e-6)
    def test_sgns_gradient_with_duplicate_and_positive_noise_draws(self):
        model=m.initialize(3,2)
        _,g,_=m.loss_gradient(model,[0],1,[2,2,1]);n=numeric_gradient(model,lambda p:m.loss_gradient(p,[0],1,[2,2,1])[0])
        for k in g:np.testing.assert_allclose(g[k],n[k],atol=2e-9,rtol=2e-6)
    def test_repeated_negative_accumulates_two_gradient_contributions(self):
        model={'input':np.eye(3),'output':np.zeros((3,3))}
        loss,g,d=m.loss_gradient(model,[0],1,[2,2])
        self.assertAlmostEqual(loss,3*math.log(2));np.testing.assert_array_equal(g['output'][2],[1,0,0])
        np.testing.assert_array_equal(g['output'][1],[-.5,0,0]);self.assertEqual(sum(d['binary_scores']),1.5)
    def test_positive_only_sgns_is_supported(self):
        model=m.initialize(1,2);loss,g,_=m.loss_gradient(model,[0],0,[])
        self.assertGreater(loss,0);self.assertTrue(np.isfinite(g['input']).all())
        self.assertEqual(m.fixed_negatives([{'input':[0],'target':0}],[1],k=0,exclude_positive=True)[0]['negative'],[])
    def test_stable_extreme_logits_avoid_false_overflow(self):
        model={'input':np.array([[1000.],[-1000.]]),'output':np.array([[1.],[-1.]])}
        loss,_,d=m.loss_gradient(model,[0],1);self.assertAlmostEqual(loss,2000);self.assertEqual(sum(d['probabilities']),1)
        loss,_,_=m.loss_gradient(model,[0],1,[0]);self.assertAlmostEqual(loss,2000)
    def test_softmax_invariant_to_shared_output_shift(self):
        model=m.initialize(3,2);other=copy.deepcopy(model);other['output']+=np.array([4.,-3.])
        a=m.loss_gradient(model,[0,1],2);b=m.loss_gradient(other,[0,1],2)
        self.assertAlmostEqual(a[0],b[0]);np.testing.assert_allclose(a[2]['probabilities'],b[2]['probabilities'])
    def test_cbow_order_is_lost_but_multiplicity_changes_context(self):
        model=m.initialize(3,2);a=m.loss_gradient(model,[0,1],2);b=m.loss_gradient(model,[1,0],2)
        self.assertEqual(a[0],b[0]);np.testing.assert_array_equal(a[1]['input'],b[1]['input'])
        self.assertNotAlmostEqual(a[0],m.loss_gradient(model,[0,0,1],2)[0],places=10)
    def test_noise_power075_is_distinct_from_sqrt_and_uniform(self):
        np.testing.assert_allclose(m.noise_distribution([1,16]),[1/9,8/9])
        np.testing.assert_allclose(m.noise_distribution([1,16],power=.5),[1/5,4/5])
        np.testing.assert_allclose(m.noise_distribution([1,16],power=0),[.5,.5])
    def test_excluding_target_renormalizes_noise(self):
        np.testing.assert_array_equal(m.noise_distribution([1,16],exclude=1),[1,0])
        with self.assertRaises(ValueError):m.noise_distribution([1],exclude=0)
    def test_fixed_draws_reproduce_and_never_change_input_events(self):
        rows=[{'input':[0],'target':1}]*10;before=copy.deepcopy(rows)
        a=m.fixed_negatives(rows,[1,16],exclude_positive=True);self.assertEqual(a,m.fixed_negatives(rows,[1,16],exclude_positive=True))
        self.assertTrue(all(r['negative']==[0,0] for r in a));self.assertEqual(rows,before)
    def test_batch_gradient_matches_mean_of_events_and_finite_difference(self):
        model=m.initialize(3,2);rows=[{'input':[0,1],'target':2},{'input':[1],'target':0}]
        loss,g=m.batch(model,rows);self.assertAlmostEqual(loss,sum(m.loss_gradient(model,r['input'],r['target'])[0] for r in rows)/2)
        numeric=numeric_gradient(model,lambda p:m.batch(p,rows)[0])
        for k in g:np.testing.assert_allclose(g[k],numeric[k],atol=2e-9,rtol=2e-6)
    def test_batch_training_reduces_fixed_objective_without_mutating_initial(self):
        vocab=m.vocabulary([['a','b','c'],['a','b']]);model=m.initialize(3,2);before=copy.deepcopy(model)
        for rows in [m.examples(vocab),m.examples(vocab,kind='cbow'),m.fixed_negatives(m.examples(vocab),vocab['counts'])]:
            fitted,trace=m.train(model,rows,steps=20)
            self.assertLess(trace[-1],trace[0]);self.assertTrue(all(b<a for a,b in zip(trace,trace[1:])))
        for k in before:np.testing.assert_array_equal(model[k],before[k])
    def test_initialization_is_seeded_with_separate_parameter_tables(self):
        a=m.initialize(3,2);b=m.initialize(3,2);c=m.initialize(3,2,seed=8)
        np.testing.assert_array_equal(a['input'],b['input']);self.assertFalse(np.array_equal(a['input'],a['output']));self.assertFalse(np.array_equal(a['input'],c['input']))
    def test_invalid_shapes_indices_counts_and_policies(self):
        model=m.initialize(3,2)
        for inputs,target,negative in [([],1,None),([True],1,None),([3],1,None),([0],-1,None),([0],1,[3])]:
            with self.assertRaises(ValueError):m.loss_gradient(model,inputs,target,negative)
        for counts in [[],[0,1],[-1,1],[math.nan,1]]:
            with self.assertRaises(ValueError):m.noise_distribution(counts)
        for sentences in [[],[[]],'a b',[['']],[['\ud800']]]:
            with self.assertRaises(ValueError):m.vocabulary(sentences)
        with self.assertRaises(ValueError):m.examples(m.vocabulary([['a']]),window=0)
        with self.assertRaises(ValueError):m.batch(model,[])
    def test_nonfinite_parameters_and_objective_overflow_are_rejected(self):
        for value in [math.nan,math.inf,1e308]:
            model={'input':np.full((2,2),value),'output':np.full((2,2),value)}
            with self.assertRaises(ValueError):m.loss_gradient(model,[0],1)


if __name__=='__main__':unittest.main()
