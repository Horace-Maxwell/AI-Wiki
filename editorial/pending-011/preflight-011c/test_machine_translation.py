import itertools
import unittest
import numpy as np
import machine_translation as m


class TranslationTests(unittest.TestCase):
    def setUp(self):self.t=np.array([[.5,.5],[.8,.2],[.1,.9]])

    def test_hand_repeated_word_responsibilities(self):
        q,ll=m.posterior([1,1],[0,1],self.t)
        np.testing.assert_allclose(q,[[5/21,8/21,8/21],[5/9,2/9,2/9]])
        self.assertAlmostEqual(np.exp(ll),.7*.3)

    def test_marginal_and_posterior_against_all_alignments(self):
        for source in ([],[1],[1,1],[1,2]):
            for target in ([],[0],[0,1],[1,0,1]):
                q,ll=m.posterior(source,target,self.t)
                p,exact=m.enumerate_alignments(source,target,self.t)
                self.assertAlmostEqual(np.exp(ll),p)
                np.testing.assert_allclose(q,exact,atol=1e-15)

    def test_normalized_for_each_given_length(self):
        for length in range(5):
            mass=sum(np.exp(m.posterior([1,2],list(y),self.t)[1])
                     for y in itertools.product(range(2),repeat=length))
            self.assertAlmostEqual(mass,1)

    def test_expected_counts_sum_to_observed_tokens(self):
        counts,_=m.expectation([([1,1],[0,1])],self.t)
        np.testing.assert_allclose(counts,[[5/21,5/9],[16/21,4/9],[0,0]])
        self.assertAlmostEqual(counts.sum(),2)

    def test_em_hand_update_unused_row_preserved(self):
        t,trace=m.fit([([1,1],[0,1])],self.t,1)
        np.testing.assert_allclose(t[0],[3/10,7/10])
        np.testing.assert_allclose(t[1],[12/19,7/19])
        np.testing.assert_array_equal(t[2],self.t[2]);self.assertGreaterEqual(trace[1],trace[0])

    def test_target_and_source_order_invariance(self):
        a=m.posterior([1,2],[0,1,1],self.t)
        b=m.posterior([2,1],[1,0,1],self.t)
        self.assertAlmostEqual(a[1],b[1])

    def test_empty_source_and_target(self):
        q,ll=m.posterior([],[0,1],self.t)
        np.testing.assert_array_equal(q,[[1],[1]]);self.assertAlmostEqual(np.exp(ll),.25)
        q,ll=m.posterior([1],[],self.t)
        self.assertEqual(q.shape,(0,2));self.assertEqual(ll,0)
        t,trace=m.fit([([],[])],self.t,2)
        np.testing.assert_array_equal(t,self.t);np.testing.assert_array_equal(trace,[0,0,0])

    def test_nonidentifiability_is_not_unique_parameter_estimation(self):
        a=np.array([[.4,.6],[.6,.4]])
        b=np.array([[.2,.8],[.8,.2]])
        self.assertFalse(np.array_equal(a,b))
        self.assertAlmostEqual(m.posterior([1],[0,1],a)[1],m.posterior([1],[0,1],b)[1])

    def test_training_is_deterministic_and_monotone(self):
        a=m.demo();b=m.demo();self.assertEqual(a,b)
        self.assertTrue(np.all(np.diff(a['log_likelihood'])>=-1e-12))
        self.assertGreater(a['lexical_table'][1][0],.99)
        self.assertGreater(a['lexical_table'][2][1],.99)

    def test_zero_observed_probability_is_reported(self):
        with self.assertRaises(ValueError):m.posterior([1],[1],np.array([[1.,0.],[1.,0.]]))
        q,_=m.posterior([1],[0],np.array([[0.,1.],[1.,0.]]))
        np.testing.assert_array_equal(q,[[0,1]])

    def test_invalid_input_and_enumeration_cap(self):
        for source,target in (([0],[0]),([True],[0]),([1],[.5]),([3],[0]),([1]*33,[0])):
            with self.assertRaises(ValueError):m.posterior(source,target,self.t)
        for t in ([[.1,.2]],[[np.nan,1]],[[1,-.1]],[]):
            with self.assertRaises(ValueError):m.table(t)
        with self.assertRaises(ValueError):m.enumerate_alignments([1,2],[0]*12,self.t)
        with self.assertRaises(ValueError):m.fit([],self.t)
        with self.assertRaises(ValueError):m.fit([([1],[0])],self.t,True)


if __name__=='__main__':unittest.main()
