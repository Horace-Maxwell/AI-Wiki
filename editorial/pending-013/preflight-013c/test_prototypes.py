import itertools,math,unittest
from collections import defaultdict
import numpy as np
import speculative as sp
import temperature as tm
import truncation as tr
import constrained as cd

class Speculative(unittest.TestCase):
    def test_hand_correction(self):
        a,r=sp.correction([.5,.3,.2],[.2,.5,.3]);np.testing.assert_allclose(a,[.2,.3,.2]);np.testing.assert_allclose(r,[1,0,0]);np.testing.assert_allclose(a+.3*r,[.5,.3,.2])
    def test_all_small_distributions(self):
        rows=[np.array(x)/4 for x in itertools.product(range(5),repeat=3) if sum(x)==4]
        for p in rows:
            for q in rows:
                a,r=sp.correction(p,q);beta=sum(a)
                np.testing.assert_allclose(a if r is None else a+(1-beta)*r,p,atol=1e-15)
                self.assertAlmostEqual(beta,1-sum(abs(p-q))/2)
    def test_exact_actual_multistep_branches(self):
        target,draft=sp.models()
        class Choices:
            def __init__(self,choices,uniforms):self.choices=iter(choices);self.uniforms=iter(uniforms)
            def choice(self,n,p):
                x=next(self.choices);assert p[x]>0;return x
            def random(self):return next(self.uniforms)
        def expand(prefix,mass,result):
            if len(prefix)>=3:result[tuple(prefix[:3])]+=mass;return
            for guess in itertools.product(range(3),repeat=2):
                qs=[sp.probabilities(draft,prefix+list(guess[:i])) for i in range(2)]
                ps=[sp.probabilities(target,prefix+list(guess[:i])) for i in range(3)]
                proposal=math.prod(qs[i][guess[i]] for i in range(2));accept=[min(1,ps[i][guess[i]]/qs[i][guess[i]]) for i in range(2)]
                for stop in range(3):
                    branch=proposal*math.prod(accept[:stop])*(1-accept[stop] if stop<2 else 1)
                    if branch==0:continue
                    residual=np.maximum(ps[stop]-qs[stop],0) if stop<2 else ps[2].copy();residual/=sum(residual)
                    for extra in range(3):
                        if residual[extra]==0:continue
                        uniforms=[0.]*stop+([(1+accept[stop])/2] if stop<2 else [])
                        emitted,n=sp.step(prefix,target,draft,2,Choices(list(guess)+[extra],uniforms))
                        self.assertEqual(n,stop);self.assertEqual(emitted,list(guess[:stop])+[extra])
                        expand(prefix+emitted,mass*branch*residual[extra],result)
        result=defaultdict(float);expand([],1.,result);self.assertAlmostEqual(sum(result.values()),1)
        for path in itertools.product(range(3),repeat=3):
            p=target[0][path[0]]*target[1][path[0],path[1]]*target[1][path[1],path[2]]
            self.assertAlmostEqual(result[path],p,places=13)
    def test_equal_and_disjoint_support(self):
        a,r=sp.correction([.5,.5],[.5,.5]);self.assertIsNone(r)
        a,r=sp.correction([1,0],[0,1]);self.assertEqual(sum(a),0);np.testing.assert_array_equal(r,[1,0])
    def test_empirical_and_prefix_length(self):
        r=sp.demo();self.assertLess(max(abs(np.array(r['last_target'])-r['last_empirical'])),.035)
        p,q=sp.models();x,stats=sp.generate(p,q,1,8,np.random.default_rng(3));self.assertEqual(len(x),1)
    def test_cost_conditions(self):
        self.assertAlmostEqual(sp.ideal_gain(.7,2,.1),(1+.7+.49)/1.2)
        self.assertAlmostEqual(sp.ideal_gain(1,2,.1),3/1.2)
        self.assertLess(sp.ideal_gain(.1,2,.5),1)
    def test_invalid(self):
        for p in [[.2,.2],[-.1,1.1],[np.nan],[[]]]:
            with self.assertRaises(ValueError):sp.distribution(p)
        with self.assertRaises(ValueError):sp.ideal_gain(.7,2,float('nan'))
        with self.assertRaises(ValueError):sp.step([], *sp.models(),0,np.random.default_rng(0))

class Temperature(unittest.TestCase):
    def test_power_law(self):
        np.testing.assert_allclose(tm.probabilities(np.log([6,3,1]),.5),[36/46,9/46,1/46])
        np.testing.assert_allclose(tm.probabilities(np.log([6,3,1]),1),[.6,.3,.1])
    def test_shift_and_ranking(self):
        z=np.array([2.,-1.,.5]);a=tm.probabilities(z,.7);np.testing.assert_allclose(a,tm.probabilities(z+1000,.7),atol=1e-13)
        self.assertEqual(np.argsort(a).tolist(),np.argsort(z).tolist())
    def test_entropy_derivative(self):
        z=np.array([2.,-.3,1.])
        for t in [.3,1,3]:
            h=1e-5;d=tm.derivatives(z,t)
            np.testing.assert_allclose(d['dp'],(tm.probabilities(z,t+h)-tm.probabilities(z,t-h))/(2*h),atol=1e-8)
            self.assertAlmostEqual(d['dH'],(tm.entropy(tm.probabilities(z,t+h))-tm.entropy(tm.probabilities(z,t-h)))/(2*h),places=7)
    def test_limits_and_ties(self):
        np.testing.assert_array_equal(tm.zero_limit([2,2,0]),[.5,.5,0]);np.testing.assert_allclose(tm.probabilities([2,2,0],1e-8),[.5,.5,0])
        np.testing.assert_allclose(tm.probabilities([2,2,0],1e8),np.ones(3)/3,atol=1e-8)
    def test_extreme_scaling(self):
        expected=np.array([math.exp(-2),1]);expected/=sum(expected)
        np.testing.assert_allclose(tm.probabilities([-1e308,1e308],1e308),expected,atol=1e-14)
        np.testing.assert_array_equal(tm.probabilities([0,1],1e-308),[0,1])
    def test_confidence_is_not_correctness(self):
        rows=tm.demo()['results'];self.assertLess(rows[1]['correct_token_probability'],rows[2]['correct_token_probability'])
        self.assertTrue(all(b['entropy']>=a['entropy'] for a,b in zip(rows,rows[1:])))
    def test_invalid(self):
        for t in [0,-1,np.inf,np.nan]:
            with self.assertRaises(ValueError):tm.probabilities([1,2],t)
        with self.assertRaises(ValueError):tm.probabilities([],1)

class Truncation(unittest.TestCase):
    def test_crossing_token(self):
        p,ids=tr.top_p([.6,.25,.15],.7);self.assertEqual(ids,[0,1]);np.testing.assert_allclose(p,[12/17,5/17,0])
    def test_exact_threshold_and_full_support(self):
        self.assertEqual(tr.top_p([.5,.25,.25],.5)[1],[0])
        np.testing.assert_array_equal(tr.top_p([.5,.5,0],1)[0],[.5,.5,0]);self.assertEqual(tr.top_p([.5,.5,0],1)[1],[0,1])
    def test_tie_policy(self):
        self.assertEqual(tr.top_k([.4,.3,.3],2)[1],[0,1]);self.assertEqual(tr.top_p([.25]*4,.5)[1],[0,1])
    def test_mass_changes(self):
        self.assertEqual(tr.top_p([.25]*4,.8)[1],[0,1,2,3]);self.assertEqual(tr.top_p([.85,.05,.05,.05],.8)[1],[0])
    def test_temperature_order_counterexample(self):
        r=tr.demo();self.assertFalse(np.allclose(r['temperature_then_nucleus']['probabilities'],r['nucleus_then_temperature']['probabilities']))
    def test_minimal_prefix_grid(self):
        p=np.array([.41,.29,.19,.11])
        for threshold in [.01,.3,.5,.7,.9,1]:
            q,ids=tr.top_p(p,threshold);self.assertGreaterEqual(p[ids].sum()+1e-15,threshold)
            if len(ids)>1:self.assertLess(p[ids[:-1]].sum(),threshold)
            self.assertAlmostEqual(q.sum(),1)
    def test_invalid(self):
        for k in [0,4,1.5,True]:
            with self.assertRaises(ValueError):tr.top_k([.5,.3,.2],k)
        for p in [0,-.1,1.1,np.nan]:
            with self.assertRaises(ValueError):tr.top_p([.5,.3,.2],p)

class Constrained(unittest.TestCase):
    def test_automaton_matches_substring(self):
        for n in range(6):
            for seq in itertools.product(range(3),repeat=n):self.assertEqual(cd.state_of(seq)==2,'AB' in ''.join(cd.TOKENS[t] for t in seq))
    def test_partition_function_matches_enumeration(self):
        for n in range(6):self.assertAlmostEqual(cd.future_mass(0,-1,n),sum(p for s,p in cd.enumerate_valid(n)),places=13)
    def test_hand_optimum(self):
        rows=cd.enumerate_valid(3);self.assertEqual(rows[0][0],(0,1,2));self.assertAlmostEqual(rows[0][1],.224);self.assertAlmostEqual(sum(p for s,p in rows),.37)
    def test_narrow_beam_is_not_optimal(self):
        a,_=cd.beam(3,1);b,_=cd.beam(3,1,True)
        self.assertEqual(a[0],(2,0,1));self.assertAlmostEqual(a[1],.072);self.assertEqual(b[0],(0,1,2))
    def test_global_conditioning_distribution(self):
        conditional=cd.next_distribution([],3,True);np.testing.assert_allclose(conditional,np.array([.294,.004,.072])/.37)
        for seq,p in cd.enumerate_valid(3):
            value=1.
            for i,t in enumerate(seq):value*=cd.next_distribution(seq[:i],3,True)[t]
            self.assertAlmostEqual(value,p/.37,places=13)
    def test_local_mask_is_different(self):
        local=cd.next_distribution([],3,False);np.testing.assert_allclose(local,[.35,.05,.6]);self.assertGreater(local[2],cd.next_distribution([],3,True)[2])
    def test_infeasible_and_boundary(self):
        self.assertEqual(cd.enumerate_valid(1),[]);self.assertIsNone(cd.beam(1)[0])
        with self.assertRaises(ValueError):cd.next_distribution([],1,True)
        with self.assertRaises(ValueError):cd.beam(3,0)
        with self.assertRaises(ValueError):cd.enumerate_valid(9)

if __name__=='__main__':unittest.main()
