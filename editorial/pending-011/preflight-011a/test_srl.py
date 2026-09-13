import itertools,math,unittest
import numpy as np
import srl as m


def enumerate_subsets(spans,scores,core):
    valid=[]
    for flags in itertools.product([False,True],repeat=len(spans)):
        indices=[i for i,flag in enumerate(flags) if flag];tokens=[];roles=[];ok=True
        for i in indices:
            start,end,role=spans[i]
            if set(range(start,end))&set(tokens) or (role in core and role in roles):ok=False;break
            tokens.extend(range(start,end));roles.append(role)
        if ok:valid.append((indices,float(sum(scores[i] for i in indices))))
    return valid


class SrlChecks(unittest.TestCase):
    def test_hand_partition_best_and_marginals(self):
        r=m.infer(2,None,[(0,1,'ARG0'),(1,2,'ARG0'),(1,2,'ARG1')],np.log([2,3,5]))
        self.assertAlmostEqual(math.exp(r['log_partition']),21);self.assertEqual(r['selected'],[0,2])
        self.assertAlmostEqual(math.exp(r['best_score']),10);np.testing.assert_allclose(r['marginals'],[12/21,3/21,15/21])
    def test_relaxing_core_uniqueness_adds_mass(self):
        r=m.infer(2,None,[(0,1,'ARG0'),(1,2,'ARG0'),(1,2,'ARG1')],np.log([2,3,5]),core=())
        self.assertAlmostEqual(math.exp(r['log_partition']),27)
    def test_independent_subset_oracle(self):
        rng=np.random.default_rng(33);spans=[(0,1,'ARG0'),(1,2,'ARG0'),(0,2,'ARG1'),(2,3,'ARG1'),(1,3,'M'),(0,3,'M')]
        for _ in range(8):
            scores=rng.normal(size=6);rows=enumerate_subsets(spans,scores,('ARG0','ARG1'));z=sum(math.exp(s) for _,s in rows)
            r=m.infer(3,None,spans,scores,core=('ARG0','ARG1'))
            self.assertAlmostEqual(r['log_partition'],math.log(z));self.assertAlmostEqual(r['best_score'],max(s for _,s in rows))
            for i in range(6):self.assertAlmostEqual(r['marginals'][i],sum(math.exp(s) for ids,s in rows if i in ids)/z)
    def test_score_derivatives_are_marginals(self):
        spans=[(0,1,'ARG0'),(1,2,'ARG0'),(1,2,'ARG1')];scores=np.array([.2,-.1,.4]);r=m.infer(2,None,spans,scores)
        for i in range(3):
            a=scores.copy();b=scores.copy();a[i]+=1e-6;b[i]-=1e-6
            numeric=(m.infer(2,None,spans,a)['log_partition']-m.infer(2,None,spans,b)['log_partition'])/2e-6
            self.assertAlmostEqual(numeric,r['marginals'][i],places=8)
    def test_linear_loss_full_gradient(self):
        e=m.demo()['example'];x=np.array(e['features']);w=np.array([.2,-.3,.1]);args=(7,1,e['spans'],x)
        loss,gradient,_=m.loss_gradient(*args,w,e['gold'])
        for i in range(len(w)):
            a=w.copy();b=w.copy();a[i]+=1e-6;b[i]-=1e-6
            numeric=(m.loss_gradient(*args,a,e['gold'])[0]-m.loss_gradient(*args,b,e['gold'])[0])/2e-6
            self.assertAlmostEqual(numeric,gradient[i],places=7)
    def test_global_argmax_avoids_greedy_conflicts(self):
        r=m.demo();self.assertEqual(r['initial']['selected'],[0,2,3,6]);self.assertAlmostEqual(r['initial']['best_score'],11.5)
        self.assertEqual(r['final']['selected'],r['example']['gold']);self.assertTrue(all(a>=b-1e-12 for a,b in zip(r['loss_trace'],r['loss_trace'][1:])))
    def test_adjunct_role_can_repeat(self):
        r=m.infer(2,None,[(0,1,'M'),(1,2,'M')],[1,1]);self.assertEqual(r['selected'],[0,1])
    def test_empty_sentence_and_empty_candidates(self):
        for n in (0,3):
            r=m.infer(n,None,[],[]);self.assertEqual(r['selected'],[]);self.assertEqual(r['log_partition'],0)
    def test_negative_scores_keep_empty_map(self):
        r=m.infer(2,None,[(0,1,'A'),(1,2,'B')],[-2,-3]);self.assertEqual(r['selected'],[]);self.assertGreater(r['log_partition'],0)
    def test_log_domain_does_not_overflow_at_large_scores(self):
        r=m.infer(2,None,[(0,1,'A'),(1,2,'B')],[1000,1000]);self.assertAlmostEqual(r['log_partition'],2000);np.testing.assert_allclose(r['marginals'],[1,1])
    def test_invalid_spans_and_predicate_rejected(self):
        for n,p,spans in [(3,1,[(0,2,'A')]),(2,None,[(1,1,'A')]),(2,None,[(0,3,'A')]),(2,3,[(0,1,'A')]),(2,None,[(0,1,'')])]:
            with self.assertRaises(ValueError):m.infer(n,p,spans,[0])
    def test_duplicate_candidates_roles_and_bad_scores_rejected(self):
        with self.assertRaises(ValueError):m.infer(1,None,[(0,1,'A')]*2,[0,0])
        with self.assertRaises(ValueError):m.infer(1,None,[(0,1,'A')],[0],core=('A','A'))
        for score in [math.nan,math.inf,1e200]:
            with self.assertRaises(ValueError):m.infer(1,None,[(0,1,'A')],[score])
    def test_invalid_gold_rejected(self):
        spans=[(0,1,'ARG0'),(1,2,'ARG0'),(0,2,'ARG1')]
        for gold in [[0,0],[0,1],[0,2],[3]]:
            with self.assertRaises(ValueError):m.loss_gradient(2,None,spans,np.ones((3,1)),[1],gold)
    def test_tie_is_deterministic_and_input_is_unchanged(self):
        spans=[(0,1,'A'),(1,2,'B')];scores=np.zeros(2);a=m.infer(2,None,spans,scores);b=m.infer(2,None,spans,scores)
        self.assertEqual(a,b);np.testing.assert_array_equal(scores,[0,0]);self.assertEqual(spans,[(0,1,'A'),(1,2,'B')])

if __name__=='__main__':unittest.main()
