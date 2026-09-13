import unittest
import numpy as np
import summarization as m


class SummaryTests(unittest.TestCase):
    def test_jaccard_graph_hand_case(self):
        np.testing.assert_allclose(m.similarity(['red red blue','red green','']),[[0,1/3,0],[1/3,0,0],[0,0,0]])

    def test_star_stationary_distribution_by_hand(self):
        r=m.rank([[0,1,1],[1,0,0],[1,0,0]])
        np.testing.assert_allclose(r['scores'],[18/37,19/74,19/74],atol=1e-10)
        self.assertTrue(r['converged'])

    def test_stationary_linear_solve_and_residual_bound(self):
        r=m.rank([[0,1,3],[2,0,1],[0,0,0]],tolerance=1e-11)
        a=r['transition'].T-np.eye(3);a[-1]=1;b=np.array([0.,0.,1.]);exact=np.linalg.solve(a,b)
        self.assertLessEqual(np.abs(exact-r['scores']).sum(),r['l1_error_bound']+1e-14)
        np.testing.assert_allclose(r['transition'].sum(1),1)

    def test_dangling_graph_zero_damping_and_one_vertex(self):
        np.testing.assert_allclose(m.rank(np.zeros((4,4)))['scores'],np.full(4,.25))
        np.testing.assert_array_equal(m.rank([[1]])['scores'],[1])
        np.testing.assert_allclose(m.rank([[0,9],[1,0]],damping=0)['scores'],[.5,.5])

    def test_nonconvergence_is_not_hidden(self):
        r=m.rank([[0,1,1],[1,0,0],[1,0,0]],max_steps=1)
        self.assertFalse(r['converged']);self.assertEqual(r['iterations'],1)

    def test_row_scaling_avoids_overflow_and_preserves_transition(self):
        a=m.rank([[1,1],[1,0]]);b=m.rank([[1e308,1e308],[1e308,0]])
        np.testing.assert_array_equal(a['transition'],b['transition'])

    def test_redundancy_changes_selection(self):
        docs=['red','red','blue'];w=m.similarity(docs)
        a=m.select(docs,[.4,.35,.25],w,budget=2,relevance_weight=.5)
        b=m.select(docs,[.4,.35,.25],w,budget=2,relevance_weight=1)
        self.assertEqual(a['source_order'],[0,2]);self.assertEqual(b['source_order'],[0,1])

    def test_budget_empty_and_source_order(self):
        a=m.select(['red','blue'],[.1,.9],np.zeros((2,2)),budget=2)
        self.assertEqual(a['selection_order'],[1,0]);self.assertEqual(a['source_order'],[0,1]);self.assertEqual(a['text'],'red blue')
        self.assertEqual(m.select([],[],np.zeros((0,0)),budget=0)['text'],'')
        self.assertEqual(m.select(['too many words'],[1],[[0]],budget=2)['used_tokens'],0)

    def test_rouge_counts_duplicates_and_empty_prediction(self):
        r=m.rouge1('a a a b','a a c');self.assertEqual(r['overlap'],2);self.assertEqual(r['precision'],.5);self.assertAlmostEqual(r['recall'],2/3)
        self.assertEqual(m.rouge1('','a')['f1'],0)
        with self.assertRaises(ValueError):m.rouge1('a','')

    def test_high_overlap_can_remove_negation(self):
        r=m.demo();self.assertEqual(r['summary']['source_order'],[0,2]);self.assertEqual(r['summary']['used_tokens'],12)
        self.assertAlmostEqual(r['negation_example']['rouge1']['f1'],12/13)

    def test_invalid_graph_and_control_inputs(self):
        for w in ([[0,-1],[1,0]],[[np.nan]],[],[[1,2]]):
            with self.assertRaises(ValueError):m.rank(w)
        for damping in (1,True,-.1,np.nan):
            with self.assertRaises(ValueError):m.rank([[0]],damping=damping)
        with self.assertRaises(ValueError):m.select(['x'],[1],[[0]],budget=True)


if __name__=='__main__':unittest.main()
