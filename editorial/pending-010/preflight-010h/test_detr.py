"""Exact enumeration and independent optimality certificates for the assignment component."""
import unittest
from itertools import permutations
import numpy as np
from numpy.testing import assert_allclose
from detr import minimum_assignment


def brute_cost(c):
    rows,columns=c.shape
    return min(sum(c[i,j] for i,j in enumerate(p)) for p in permutations(range(columns),rows))


class AssignmentChecks(unittest.TestCase):
    def certificate(self,c):
        assigned,u,v=minimum_assignment(c)
        self.assertEqual(len(assigned),len(c))
        self.assertEqual(len(set(assigned)),len(c))
        self.assertTrue(((assigned >= 0) & (assigned < c.shape[1])).all())
        reduced=c-u[:,None]-v[None,:]
        self.assertTrue((reduced >= -1e-10).all())
        self.assertTrue((v <= 1e-10).all())
        assert_allclose(reduced[np.arange(len(c)),assigned],0,atol=1e-10,rtol=0)
        unused=sorted(set(range(c.shape[1]))-set(assigned))
        assert_allclose(v[unused],0,atol=1e-10,rtol=0)
        primal=c[np.arange(len(c)),assigned].sum()
        assert_allclose(primal,u.sum()+v.sum(),atol=1e-10,rtol=0)
        return float(primal)

    def test_documented_three_by_three_example(self):
        c=np.array([[4,1,3],[2,0,5],[3,2,2]],float)
        self.assertEqual(minimum_assignment(c)[0].tolist(),[1,0,2])
        self.assertEqual(self.certificate(c),5)

    def test_global_assignment_improves_greedy_choice(self):
        c=np.array([[1,2],[2,100]],float)
        self.assertEqual(minimum_assignment(c)[0].tolist(),[1,0])
        self.assertEqual(self.certificate(c),4)

    def test_probability_and_log_probability_choose_different_pairs(self):
        p=np.array([[.6,.35,.05],[.25,.05,.7]])
        assert_allclose(p.sum(axis=1),1)
        raw,log=-p[:,:2].T,-np.log(p[:,:2]).T
        self.assertEqual(minimum_assignment(raw)[0].tolist(),[0,1])
        self.assertEqual(minimum_assignment(log)[0].tolist(),[1,0])
        self.assertAlmostEqual(self.certificate(raw),-.65)
        self.assertAlmostEqual(self.certificate(log),-np.log(.25*.35))

    def test_small_rectangles_against_all_assignments(self):
        rng=np.random.default_rng(49)
        for rows in range(5):
            for columns in range(max(rows,1),7):
                for _ in range(3):
                    c=rng.integers(-9,10,size=(rows,columns)).astype(float)
                    self.assertEqual(self.certificate(c),brute_cost(c))

    def test_row_shifts_and_query_permutations_preserve_optimal_value(self):
        c=np.array([[3.,-1,6,8],[-4,2,1,5],[2,7,-3,0]])
        value=self.certificate(c)
        shifts=np.array([5,-8,2.])
        self.assertEqual(self.certificate(c+shifts[:,None]),value+shifts.sum())
        self.assertEqual(self.certificate(c[:,[2,0,3,1]]),value)

    def test_ties_empty_targets_and_rejected_inputs(self):
        self.assertEqual(minimum_assignment(np.zeros((3,5)))[0].tolist(),[0,1,2])
        self.assertEqual(self.certificate(np.zeros((3,5))),0)
        self.assertEqual(self.certificate(np.zeros((0,0))),0)
        self.assertEqual(self.certificate(np.zeros((0,4))),0)
        for c in [np.zeros((3,2)),[1,2],[[np.nan]],[[np.inf]]]:
            with self.assertRaises(ValueError):minimum_assignment(c)

    def test_larger_float_rectangle_has_matching_dual_certificate(self):
        c=np.random.default_rng(4).normal(size=(31,44))
        self.certificate(c)


if __name__ == '__main__':
    unittest.main()
