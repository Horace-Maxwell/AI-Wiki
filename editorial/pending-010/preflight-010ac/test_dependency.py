import itertools,math,unittest
import numpy as np
import dependency as m


def oracle_trees(scores,single=True):
    n=len(scores)-1;result=[]
    for heads in itertools.product(range(n+1),repeat=n):
        if any(h==d for d,h in enumerate(heads,1)) or single and heads.count(0)!=1:continue
        paths={};valid=True
        for d in range(1,n+1):
            path=[];node=d
            while node and node not in path:path.append(node);node=heads[node-1]
            if node:valid=False;break
            paths[d]=set(path)
        if not valid:continue
        # Projectivity by descendants of each head, independent of crossing pairs.
        if any(h and any(h not in paths[k] for k in range(min(h,d)+1,max(h,d))) for d,h in enumerate(heads,1)):continue
        score=sum(float(scores[h,d]) for d,h in enumerate(heads,1))
        if math.isfinite(score):result.append((list(heads),score))
    return result


class DependencyChecks(unittest.TestCase):
    def test_three_tokens_have_seven_projective_single_root_trees(self):
        self.assertEqual(len(oracle_trees(np.zeros((4,4)))),7)
        self.assertEqual(m.decode(np.zeros((4,4)))['heads'],[0,1,2])
    def test_chart_agrees_with_exhaustive_labeled_parent_assignments(self):
        rng=np.random.default_rng(43)
        for n in range(1,5):
            for _ in range(4):
                a=rng.normal(size=(n+1,n+1))
                for single in [True,False]:
                    oracle=oracle_trees(a,single);best=max(oracle,key=lambda x:x[1]);r=m.decode(a,single)
                    self.assertAlmostEqual(r['score'],best[1]);self.assertEqual(r['heads'],best[0])
    def test_one_root_child_constraint_changes_the_feasible_set(self):
        a=np.zeros((4,4));a[0,1:]=9
        self.assertEqual(m.decode(a)['score'],9);self.assertEqual(m.decode(a,False)['score'],27)
        self.assertEqual(m.decode(a)['heads'].count(0),1);self.assertEqual(m.decode(a,False)['heads'],[0,0,0])
    def test_preferred_nonprojective_tree_cannot_be_returned(self):
        r=m.demo();self.assertTrue(r['preferred_nonprojective']['valid']);self.assertFalse(r['preferred_nonprojective']['projective'])
        self.assertEqual(r['preferred_nonprojective']['score'],21);self.assertEqual(r['best_projective']['score'],13)
    def test_only_nonprojective_edges_can_make_projective_decoding_impossible(self):
        a=np.full((5,5),-np.inf)
        for d,h in enumerate([2,0,1,2],1):a[h,d]=1
        self.assertEqual(oracle_trees(a),[]);r=m.decode(a);self.assertEqual(r['status'],'impossible');self.assertIsNone(r['heads'])
    def test_diagonal_and_incoming_root_scores_are_ignored_without_mutation(self):
        a=np.zeros((4,4));original=a.copy();expected=m.decode(a)['heads'];a[:,0]=1000;np.fill_diagonal(a,2000);copy=a.copy()
        self.assertEqual(m.decode(a)['heads'],expected);np.testing.assert_array_equal(a,copy);self.assertEqual(m.decode(original)['score'],0)
    def test_cycles_self_parents_multiple_roots_and_out_of_range_heads(self):
        for heads in [[1],[2,1],[0,0],[3,0],[-1],[True]]:self.assertFalse(m.valid_tree(heads))
        self.assertTrue(m.valid_tree([0,0],False));self.assertFalse(m.projective([2,1]));self.assertTrue(m.projective([0,1,2]))
    def test_root_arc_crossings_are_part_of_projectivity(self):
        self.assertTrue(m.valid_tree([2,0,1]));self.assertFalse(m.projective([2,0,1]))
    def test_column_shifts_preserve_heads_and_shift_every_tree_score_equally(self):
        rng=np.random.default_rng(5);a=rng.normal(size=(5,5));offset=np.array([0,.3,-.1,.8,2.]);r=m.decode(a);s=m.decode(a+offset[None,:])
        self.assertEqual(r['heads'],s['heads']);self.assertAlmostEqual(s['score']-r['score'],sum(offset))
    def test_recovered_score_is_sum_of_selected_arcs(self):
        a=np.arange(25,dtype=float).reshape(5,5);r=m.decode(a)
        self.assertEqual(r['score'],sum(a[h,d] for d,h in enumerate(r['heads'],1)));self.assertTrue(m.valid_tree(r['heads']));self.assertTrue(m.projective(r['heads']))
    def test_candidate_count_matches_cubic_closed_form(self):
        for n in range(1,9):
            a=np.zeros((n+1,n+1));total=2*n*(n+1)*(n+2)//3
            self.assertEqual(m.decode(a,False)['candidates'],total);self.assertEqual(m.decode(a)['candidates'],total-n*(n-1)//2)
    def test_empty_single_word_and_forbidden_root(self):
        self.assertEqual(m.decode([[0]])['heads'],[]);self.assertEqual(m.decode([[0,2],[9,0]])['heads'],[0])
        self.assertEqual(m.decode([[0,-np.inf],[0,0]])['status'],'impossible')
    def test_uas_las_and_punctuation_policy_keep_denominators_explicit(self):
        r=m.demo();self.assertEqual(r['attachment_all']['uas'],.75);self.assertEqual(r['attachment_all']['las'],.5)
        self.assertEqual(r['attachment_without_last']['uas'],2/3);self.assertEqual(r['attachment_without_last']['las'],2/3)
        self.assertIsNone(m.attachment([],[])['uas']);self.assertIsNone(m.attachment([0],[0],include=[False])['uas'])
    def test_invalid_scores_budgets_policies_and_alignment(self):
        for scores in [[],[1,2],[[0,1,2],[1,0,3]],[[0,np.nan],[0,0]],[[0,np.inf],[0,0]]]:
            with self.assertRaises(ValueError):m.decode(scores)
        with self.assertRaises(ValueError):m.decode(np.zeros((3,3)),max_tokens=1)
        with self.assertRaises(ValueError):m.decode(np.zeros((3,3)),single_root=1)
        with self.assertRaises(ValueError):m.attachment([0],[0],include=[1])
        with self.assertRaises(ValueError):m.attachment([0],[0],gold_labels=['root'])
if __name__=='__main__':unittest.main()
