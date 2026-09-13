import itertools
import math
import unittest
import numpy as np
import exposure_bias as m


class ExposureBiasTests(unittest.TestCase):
    def test_markov_path_enumeration(self):
        epsilon,recovery,initial=.2,.3,.4
        p=np.array([[1-epsilon,epsilon],[recovery,1-recovery]])
        trace=m.deviation(epsilon,recovery,6,initial)
        for n in range(7):
            exact=0.
            for path in itertools.product((0,1),repeat=n+1):
                mass=[1-initial,initial][path[0]]
                for a,b in zip(path,path[1:]):mass*=p[a,b]
                exact+=mass*path[-1]
            self.assertAlmostEqual(trace[n],exact)

    def test_absorbing_error_closed_form(self):
        t=np.arange(21)
        np.testing.assert_allclose(m.deviation(.1,0),1-.9**t,atol=1e-15)

    def test_recovery_closed_form_and_limit(self):
        t=np.arange(21); fixed=.1/(.1+.4)
        np.testing.assert_allclose(m.deviation(.1,.4),fixed*(1-.5**t),atol=1e-15)
        self.assertAlmostEqual(m.deviation(.1,.4,100)[-1],.2)

    def test_boundaries_include_periodic_case(self):
        np.testing.assert_array_equal(m.deviation(1,1,6),[0,1,0,1,0,1,0])
        np.testing.assert_array_equal(m.deviation(0,0,5,.4),np.full(6,.4))
        np.testing.assert_array_equal(m.deviation(0,1,2,1),[1,0,0])
        self.assertEqual(m.deviation(.2,.3,0,.7).tolist(),[.7])

    def test_recovery_can_reduce_current_deviation(self):
        values=m.deviation(.1,.4,20,initial=.8)
        self.assertTrue(np.all(np.diff(values)<0))

    def test_scheduled_joint_by_independent_coin_enumeration(self):
        for r in (0,.25,.5,.75,1):
            joint=np.zeros((2,2))
            for original,replace,draw in itertools.product((0,1),repeat=3):
                mass=.5*([1-r,r][replace])*.5
                prefix=draw if replace else original
                joint[prefix,original]+=mass
            np.testing.assert_allclose(m.scheduled_joint(r),joint)

    def test_conditional_fit_and_gold_objective(self):
        for r in (0,.25,.5,1):
            a=m.scheduled_joint(r); q=m.conditional_fit(a)
            np.testing.assert_allclose(q,[[1-r/2,r/2],[r/2,1-r/2]])
            self.assertAlmostEqual(m.cross_entropy(m.scheduled_joint(0),q),-math.log(1-r/2))

    def test_fit_minimizes_perturbed_objective(self):
        a=m.scheduled_joint(.4); best=m.cross_entropy(a,m.conditional_fit(a))
        for first in np.linspace(.05,.95,10):
            for second in np.linspace(.05,.95,10):
                q=np.array([[first,1-first],[second,1-second]])
                self.assertGreaterEqual(m.cross_entropy(a,q)+1e-14,best)

    def test_fully_synthetic_loses_dependence(self):
        a=m.scheduled_joint(1); q=m.conditional_fit(a)
        np.testing.assert_array_equal(a,np.full((2,2),.25))
        np.testing.assert_array_equal(q,np.full((2,2),.5))
        self.assertAlmostEqual(m.cross_entropy(m.scheduled_joint(0),q),math.log(2))

    def test_unobserved_zero_vs_impossible_observed(self):
        self.assertEqual(m.cross_entropy(m.scheduled_joint(0),np.eye(2)),0)
        self.assertTrue(math.isinf(m.cross_entropy(m.scheduled_joint(1),np.eye(2))))

    def test_prefix_diagnostic_and_undefined_ratio(self):
        a=m.prefix_comparison([1,0],[.8,.2],[.1,.9])
        self.assertAlmostEqual(a['model_error'],.26); self.assertAlmostEqual(a['ratio'],2.6)
        b=m.prefix_comparison([1,0],[.8,.2],[0,.9])
        self.assertIsNone(b['ratio']); self.assertEqual(b['ratio_status'],'undefined_zero_denominator')
        self.assertIsNone(m.prefix_comparison([1,0],[1,0],[0,0])['ratio'])
        self.assertAlmostEqual(m.prefix_comparison([.5,.5],[.9,.1],[.1,.9])['gap'],-.32)

    def test_invalid_probability_shapes_and_unidentified_prefix(self):
        for value in (-1,2,True,'0.5',float('nan'),float('inf'),[.5]):
            with self.assertRaises(ValueError):m.deviation(value,.1)
        for steps in (-1,True,1.5,10001):
            with self.assertRaises(ValueError):m.deviation(.1,.1,steps)
        for a in ([[1,0],[0,0]],[[.5,.5]],[[.5,-.1],[.1,.5]]):
            with self.assertRaises(ValueError):m.conditional_fit(a)
        with self.assertRaises(ValueError):m.prefix_comparison([1,0],[1,1],[0,1])
        with self.assertRaises(ValueError):m.prefix_comparison([1,0],[1,0],[0,2])


if __name__=='__main__':unittest.main()
