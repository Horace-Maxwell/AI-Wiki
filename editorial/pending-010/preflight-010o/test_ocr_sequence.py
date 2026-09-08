import itertools
from collections import defaultdict
from functools import lru_cache
import unittest
import numpy as np
import ocr_sequence as m


def numeric(value,objective,step=1e-6):
    gradient=np.zeros_like(value)
    for index in np.ndindex(value.shape):
        old=value[index];value[index]=old+step;high=objective()
        value[index]=old-step;low=objective();value[index]=old
        gradient[index]=(high-low)/(2*step)
    return gradient


def enumerate_labels(probabilities,blank=0):
    totals=defaultdict(float)
    for path in itertools.product(range(probabilities.shape[1]),repeat=len(probabilities)):
        # Independent collapse: keep a nonblank only at a change in the ORIGINAL path.
        label=tuple(c for t,c in enumerate(path) if c!=blank and (t==0 or c!=path[t-1]))
        totals[label]+=float(np.prod([probabilities[t,c] for t,c in enumerate(path)]))
    return totals


class OCRChecks(unittest.TestCase):
    def test_collapse_order_repeats_and_blanks(self):
        self.assertEqual(m.collapse([1,1,0,1]),(1,1))
        self.assertEqual(m.collapse([0,1,1,0,2,2,0]),(1,2))
        self.assertEqual(m.collapse([1,1,1]),(1,))
        self.assertEqual(m.collapse([0,0]),())
        self.assertEqual(m.collapse([]),())
        self.assertEqual(m.collapse([0,0,2,0],blank=2),(0,0))

    def test_ctc_matches_exhaustive_all_labels(self):
        for time in [1,2,3,4]:
            probabilities=np.random.default_rng(time).dirichlet(np.ones(3),size=time)
            all_labels=enumerate_labels(probabilities)
            self.assertAlmostEqual(sum(all_labels.values()),1)
            for target,total in all_labels.items():
                loss,gradient,info=m.ctc(np.log(probabilities),target)
                self.assertAlmostEqual(np.exp(-loss),total,places=12)
                np.testing.assert_allclose(info['posterior'].sum(axis=1),1,atol=1e-12)
                np.testing.assert_allclose(gradient.sum(axis=1),0,atol=1e-12)

    def test_posterior_matches_enumerated_path_occupancy(self):
        p=np.array([[.3,.5,.2],[.4,.2,.4],[.2,.6,.2]])
        occupancy=np.zeros_like(p);total=0.
        for path in itertools.product(range(3),repeat=3):
            label=tuple(c for t,c in enumerate(path) if c!=0 and (t==0 or c!=path[t-1]))
            if label!=(1,):continue
            weight=float(np.prod([p[t,c] for t,c in enumerate(path)]));total+=weight
            for t,c in enumerate(path):occupancy[t,c]+=weight
        loss,gradient,info=m.ctc(np.log(p),[1])
        np.testing.assert_allclose(info['posterior'],occupancy/total,atol=1e-12)
        np.testing.assert_allclose(gradient,p-occupancy/total,atol=1e-12)

    def test_ctc_every_logit_gradient_for_repeated_and_distinct_labels(self):
        z=np.random.default_rng(4).normal(size=(4,3))
        for target in [[],[1],[1,1],[1,2]]:
            analytic=m.ctc(z,target)[1]
            np.testing.assert_allclose(analytic,numeric(z,lambda:m.ctc(z,target)[0]),atol=2e-8,rtol=2e-6)

    def test_repeat_minimum_frames_and_infeasible_gradient(self):
        loss,grad,info=m.ctc(np.zeros((2,3)),[1,1])
        self.assertEqual(loss,np.inf);self.assertIsNone(grad)
        self.assertFalse(info['feasible']);self.assertEqual(info['minimumFrames'],3)
        loss,grad,info=m.ctc(np.zeros((3,3)),[1,1])
        self.assertAlmostEqual(np.exp(-loss),1/27)  # only A,blank,A
        np.testing.assert_allclose(info['posterior'],[[0,1,0],[1,0,0],[0,1,0]])

    def test_empty_input_and_target_contracts(self):
        loss,gradient,info=m.ctc(np.empty((0,3)),[])
        self.assertEqual(loss,0);self.assertEqual(gradient.shape,(0,3));self.assertTrue(info['feasible'])
        self.assertEqual(m.ctc(np.empty((0,3)),[1])[0],np.inf)
        p=np.array([[.6,.2,.2],[.3,.5,.2]])
        loss,gradient,info=m.ctc(np.log(p),[])
        self.assertAlmostEqual(np.exp(-loss),.18)
        np.testing.assert_allclose(gradient,p-[[1,0,0],[1,0,0]])
        self.assertEqual(m.greedy_decode(np.empty((0,3))),())
        self.assertEqual(m.prefix_beam(np.empty((0,3))),[((),0.)])

    def test_nonzero_blank_index(self):
        p=np.array([[.3,.2,.5],[.5,.2,.3]])
        for label,probability in enumerate_labels(p,blank=2).items():
            self.assertAlmostEqual(np.exp(-m.ctc(np.log(p),label,blank=2)[0]),probability)
        self.assertEqual(m.greedy_decode(np.log(p),blank=2),(0,))

    def test_log_space_extreme_scores_and_shift_invariance(self):
        z=np.array([[0.,-1000.,-1000.]]*8)
        loss,gradient,info=m.ctc(z,[1])
        self.assertTrue(np.isfinite(loss));self.assertTrue(np.isfinite(gradient).all())
        self.assertGreater(loss,990)
        np.testing.assert_allclose(m.ctc(z+100000,[1])[1],gradient,atol=1e-10)
        self.assertAlmostEqual(m.ctc(z+100000,[1])[0],loss)

    def test_beam_matches_exact_distribution_without_pruning(self):
        p=np.random.default_rng(7).dirichlet(np.ones(3),size=4)
        actual={label:np.exp(score) for label,score in m.prefix_beam(np.log(p),128)}
        expected=enumerate_labels(p)
        for label,value in expected.items():self.assertAlmostEqual(actual[label],value,places=12)
        self.assertAlmostEqual(sum(actual.values()),1)
        self.assertEqual(max(expected,key=expected.get),m.prefix_beam(np.log(p),128)[0][0])

    def test_greedy_path_is_not_best_label(self):
        z=np.log([[.4,.35,.25],[.4,.35,.25]])
        self.assertEqual(m.greedy_decode(z),())
        label,score=m.prefix_beam(z,32)[0]
        self.assertEqual(label,(1,));self.assertAlmostEqual(np.exp(score),.4025)
        self.assertAlmostEqual(np.exp(-m.ctc(z,[])[0]),.16)
        self.assertEqual(m.prefix_beam(z,1)[0][0],())  # real pruning counterexample

    def test_beam_mass_with_repeated_labels(self):
        p=np.array([[.1,.8,.1],[.8,.1,.1],[.1,.8,.1]])
        label,score=m.prefix_beam(np.log(p),64)[0]
        self.assertEqual(label,(1,1));self.assertAlmostEqual(np.exp(score),.512)

    def test_edit_counts_known_values_and_tie_policy(self):
        self.assertEqual(m.edit_counts('book','bok'),{'substitutions':0,'deletions':1,'insertions':0,'distance':1,'referenceLength':4})
        self.assertEqual(m.edit_counts('a','abc')['insertions'],2)
        self.assertEqual(m.edit_counts('ab','ba')['substitutions'],2)
        self.assertEqual(m.edit_counts('','x')['insertions'],1)
        self.assertEqual(m.edit_counts('x','')['deletions'],1)

    def test_edit_distance_exhaustive_against_recursive_reference(self):
        @lru_cache(None)
        def distance(a,b):
            if not a:return len(b)
            if not b:return len(a)
            return min(distance(a[1:],b[1:])+(a[0]!=b[0]),1+distance(a[1:],b),1+distance(a,b[1:]))
        words=[''.join(p) for n in range(4) for p in itertools.product('ab',repeat=n)]
        for a in words:
            for b in words:
                result=m.edit_counts(a,b)
                self.assertEqual(result['distance'],distance(a,b))
                self.assertEqual(result['distance'],sum(result[k] for k in ['substitutions','deletions','insertions']))

    def test_cer_micro_aggregation_can_exceed_one(self):
        r=m.error_rate(['book','A'],['bok','ABC'])
        self.assertEqual(r['distance'],3);self.assertEqual(r['referenceLength'],5);self.assertEqual(r['rate'],.6)
        self.assertEqual(m.error_rate(['A'],['ABC'])['rate'],2)
        self.assertNotEqual(r['rate'],(1/4+2)/2)
        empty=m.error_rate([''],['x'])
        self.assertIsNone(empty['rate']);self.assertEqual(empty['distance'],1)
        self.assertIsNone(m.error_rate([],[])['exactMatch'])

    def test_unicode_normalization_and_word_policy_explicit(self):
        self.assertGreater(m.error_rate(['é'],['e\u0301'])['rate'],0)
        self.assertEqual(m.error_rate(['é'],['e\u0301'],normalization='NFC')['rate'],0)
        self.assertEqual(m.error_rate(['a b'],['a c'],unit='word')['rate'],.5)
        self.assertEqual(m.error_rate(['甲乙'],['甲丙'],unit='character')['rate'],.5)
        self.assertEqual(m.error_rate(['甲乙'],['甲丙'],unit='word')['rate'],1)

    def test_differentiable_binary_values_and_gradients(self):
        p=np.array([[.4,.5,.6]]);t=np.full_like(p,.5)
        out,dp,dt=m.differentiable_binary(p,t)
        np.testing.assert_allclose(out,[[1/(1+np.exp(5)),.5,1/(1+np.exp(-5))]])
        self.assertEqual(dp[0,1],12.5);np.testing.assert_allclose(dp,-dt)
        np.testing.assert_allclose(dp,numeric(p,lambda:m.differentiable_binary(p,t)[0].sum()),atol=1e-8)
        np.testing.assert_allclose(dt,numeric(t,lambda:m.differentiable_binary(p,t)[0].sum()),atol=1e-8)
        self.assertTrue(np.isfinite(m.differentiable_binary([[0,1]],[[1,0]],k=1000)[0]).all())

    def test_recurrent_directions_use_different_context(self):
        p=[np.full((2,2),.2),np.eye(2)*.3,np.zeros(2)]
        a=np.zeros((4,2));b=a.copy();b[-1]=1
        np.testing.assert_array_equal(m.rnn(a,p)[:3],m.rnn(b,p)[:3])
        self.assertGreater(np.linalg.norm(m.rnn(a[::-1],p)[::-1][0]-m.rnn(b[::-1],p)[::-1][0]),0)

    def test_all93_parameters_and20_inputs_through_ctc(self):
        p=m.parameters();image=np.random.default_rng(8).uniform(0,1,(4,5,1))
        logits,cache=m.forward(image,p);loss,gradient,_=m.ctc(logits,[1,2])
        derivatives,dx=m.backward(p,cache,gradient)
        objective=lambda:m.ctc(m.forward(image,p)[0],[1,2])[0]
        self.assertEqual(sum(v.size for v in p),93)
        for value,derivative in zip(p,derivatives):
            np.testing.assert_allclose(derivative,numeric(value,objective),atol=3e-8,rtol=1e-4)
        np.testing.assert_allclose(dx,numeric(image,objective),atol=3e-8,rtol=1e-4)

    def test_width_preserving_glyphs_and_true_demo_output(self):
        self.assertEqual(m.glyph_line('AA').shape,(7,11,1))
        self.assertEqual(m.glyph_line('ABA').shape,(7,17,1))
        r=m.demo();self.assertEqual(r['parameters'],93);self.assertEqual(r['frames'],11)
        self.assertLess(r['lossAfterOneStep'],r['lossBefore'])
        self.assertEqual(r['networkGreedyAfter'],[1,1,1,1])  # explicitly still wrong after one step
        self.assertEqual(r['target'],[1,1]);self.assertEqual(r['bestPrefixCounterexample'],[1])
        self.assertGreater(r['inputGradientNorm'],0)

    def test_invalid_inputs_rejected(self):
        calls=[lambda:m.ctc(np.zeros((2,3)),[0]),lambda:m.ctc(np.zeros((2,3)),[3]),
               lambda:m.ctc(np.zeros((2,3)),[1.5]),lambda:m.ctc(np.zeros((2,3)),[1],blank=3),
               lambda:m.ctc(np.full((2,3),np.nan),[1]),lambda:m.prefix_beam(np.zeros((2,3)),0),
               lambda:m.collapse([1,-1]),lambda:m.error_rate(['a'],[]),
               lambda:m.error_rate(['a'],['a'],normalization='NFKC'),
               lambda:m.error_rate(['a'],['a'],unit='grapheme'),
               lambda:m.differentiable_binary([[2]],[[.5]]),lambda:m.differentiable_binary([[.5]],[[.5]],0),
               lambda:m.glyph_line('C'),lambda:m.forward(np.zeros((4,5,3)),m.parameters())]
        for call in calls:
            with self.subTest(call=call),self.assertRaises(ValueError):call()


if __name__=='__main__':unittest.main()
