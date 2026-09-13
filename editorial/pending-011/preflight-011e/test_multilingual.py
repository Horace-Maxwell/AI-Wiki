import unittest
import numpy as np
import multilingual as m


class MultilingualTests(unittest.TestCase):
    def test_known_row_rotation_and_heldout_labels(self):
        r=m.demo();np.testing.assert_allclose(r['mapping'],[[0,-1],[1,0]],atol=1e-14)
        self.assertLess(r['seed_squared_error'],1e-28);self.assertEqual(r['aligned']['accuracy'],1);self.assertEqual(r['raw_heldout_accuracy'],0)

    def test_orthogonal_map_preserves_all_dot_products(self):
        r=m.demo();x=np.array(r['source']);w=np.array(r['mapping'])
        np.testing.assert_allclose((x@w)@(x@w).T,x@x.T,atol=1e-14)

    def test_objective_matches_trace_bound_and_angle_search(self):
        x=m.vectors([[1,2],[2,-1],[-1,3]]);y=m.vectors([[2,1],[-1,-2],[3,0]])
        fitted=m.fit(x,y,[(0,0),(1,1),(2,2)]);minimum=6-2*np.linalg.svd(x.T@y,compute_uv=False).sum()
        self.assertAlmostEqual(fitted['seed_squared_error'],minimum)
        for angle in np.linspace(0,2*np.pi,501):
            q=np.array([[np.cos(angle),-np.sin(angle)],[np.sin(angle),np.cos(angle)]])
            for w in [q,q@np.diag([1,-1])]:self.assertLessEqual(minimum,np.sum((x@w-y)**2)+1e-12)

    def test_rank_deficiency_exposes_two_equal_seed_fits(self):
        r=m.demo()['nonidentifiable'];self.assertFalse(r['unique']);self.assertEqual(r['rank'],1)
        for key in ['first_mapping','alternative_mapping']:np.testing.assert_allclose(np.array([[1.,0.]])@r[key],[[1,0]])
        self.assertNotEqual(r['first_predictions'][1],r['alternative_predictions'][1])

    def test_nonisometry_leaves_positive_residual(self):
        self.assertGreater(m.demo()['distorted_seed_squared_error'],.01)

    def test_seed_order_does_not_change_optimum(self):
        x=[[1,0],[0,1]];y=[[0,1],[-1,0]]
        np.testing.assert_allclose(m.fit(x,y,[(0,0),(1,1)])['mapping'],m.fit(x,y,[(1,1),(0,0)])['mapping'],atol=1e-14)

    def test_test_dictionary_rejects_label_leakage(self):
        f=m.fit([[1,0],[0,1]],[[1,0],[0,1]],[(0,0)])
        for test in [[(0,0)],[(1,0)],[(0,1)]]:
            with self.assertRaises(ValueError):m.evaluate(f,test)

    def test_sampling_ratios_and_zero_count_policy(self):
        p=m.language_sampling([10000,100],.3);self.assertAlmostEqual(p[0]/p[1],100**.3)
        np.testing.assert_allclose(m.language_sampling([100,0,1],0),[.5,0,.5]);np.testing.assert_allclose(m.language_sampling([3,1],1),[.75,.25])
        self.assertAlmostEqual((p[1]/100)/(p[0]/10000),100**.7)

    def test_sampling_scale_invariance(self):
        np.testing.assert_allclose(m.language_sampling([3,1,8],.3),m.language_sampling([300,100,800],.3),atol=1e-15)

    def test_macro_does_not_hide_small_language(self):
        r=m.aggregate([90,1],[100,10]);self.assertAlmostEqual(r['micro'],91/110);self.assertEqual(r['macro'],.5)

    def test_cosine_zero_and_duplicate_tie_contract(self):
        self.assertEqual(m.nearest([[1,0]],[[1,0],[1,0]],np.eye(2))['indices'],[0])
        with self.assertRaises(ValueError):m.vectors([[0,0]])
        with self.assertRaises(ValueError):m.nearest([[1,0]],[[1,0]],np.diag([2.,1.]))

    def test_invalid_shapes_dictionary_and_counts(self):
        with self.assertRaises(ValueError):m.fit([[1,0]],[[1,0,0]],[(0,0)])
        with self.assertRaises(ValueError):m.pairs([(0,0),(0,1)],2,2)
        with self.assertRaises(ValueError):m.pairs([(True,0)],2,2)
        for n,a in [([0,0],.3),([-1,2],.3),([1,2],True),([1,2],1.1)]:
            with self.assertRaises(ValueError):m.language_sampling(n,a)
        with self.assertRaises(ValueError):m.aggregate([1],[0])


if __name__=='__main__':unittest.main()
