import itertools,math,unittest
import numpy as np
import coref as m


class CoreferenceChecks(unittest.TestCase):
    def test_dummy_and_exact_hand_distribution(self):
        p=np.zeros((3,3));p[1,0]=math.log(11/9);p[2,:2]=math.log(3/4);r=m.distribution(np.zeros(3),p)
        np.testing.assert_allclose(r[1]['probabilities'],[.45,.55]);np.testing.assert_allclose(r[2]['probabilities'],[.4,.3,.3])
    def test_independent_forest_enumeration_is_normalized(self):
        r=m.distribution(np.array([.2,-.3,.5]),np.zeros((3,3)));total=0.
        for indices in itertools.product(*(range(len(row['antecedents'])) for row in r)):
            total+=math.prod(row['probabilities'][j] for row,j in zip(r,indices))
        self.assertAlmostEqual(total,1)
    def test_map_forest_is_not_necessarily_map_partition(self):
        r=m.demo()['map_forest_counterexample'];mass={}
        for indices in itertools.product(*(range(len(row['antecedents'])) for row in r['rows'])):
            links=[row['antecedents'][j] for row,j in zip(r['rows'],indices)];key=tuple(map(tuple,m.clusters(links)))
            mass[key]=mass.get(key,0)+math.prod(row['probabilities'][j] for row,j in zip(r['rows'],indices))
        self.assertEqual(r['clusters'],[[0,1],[2]]);self.assertAlmostEqual(math.exp(r['log_probability']),.22)
        self.assertAlmostEqual(mass[((0,1,2),)],.33);self.assertEqual(max(mass,key=mass.get),((0,1,2),))
    def test_multiple_gold_antecedents_are_marginalized(self):
        loss,gm,gp=m.loss_gradient(np.zeros(3),np.zeros((3,3)),[0,0,0])
        self.assertAlmostEqual(loss,math.log(3));np.testing.assert_allclose(gp[2,:2],[-1/6,-1/6])
    def test_all_active_score_gradients(self):
        mm=np.array([.2,-.1,.3]);p=np.array([[0,0,0],[.4,0,0],[-.2,.1,0.]])
        loss,gm,gp=m.loss_gradient(mm,p,[0,0,0])
        for i in range(3):
            a=mm.copy();b=mm.copy();a[i]+=1e-6;b[i]-=1e-6
            self.assertAlmostEqual((m.loss_gradient(a,p,[0,0,0])[0]-m.loss_gradient(b,p,[0,0,0])[0])/2e-6,gm[i],places=8)
            for j in range(i):
                a=p.copy();b=p.copy();a[i,j]+=1e-6;b[i,j]-=1e-6
                self.assertAlmostEqual((m.loss_gradient(mm,a,[0,0,0])[0]-m.loss_gradient(mm,b,[0,0,0])[0])/2e-6,gp[i,j],places=8)
    def test_pruned_gold_uses_dummy(self):
        mask=np.zeros((3,3),dtype=bool);mask[2,1]=True
        loss,gm,gp=m.loss_gradient(np.zeros(3),np.zeros((3,3)),[0,1,0],mask)
        self.assertAlmostEqual(loss,math.log(2));self.assertEqual(gp[2,1],.5);self.assertEqual(gp[2,0],0)
    def test_nongold_mentions_do_not_form_a_none_cluster(self):
        loss,gm,gp=m.loss_gradient(np.zeros(2),np.zeros((2,2)),[None,None]);self.assertAlmostEqual(loss,math.log(2));self.assertEqual(gp[1,0],.5)
    def test_loss_stays_finite_when_gold_probability_underflows(self):
        p=np.zeros((2,2));p[1,0]=1000;loss,gm,gp=m.loss_gradient(np.zeros(2),p,[0,1])
        self.assertAlmostEqual(loss,1000);self.assertTrue(np.isfinite(gm).all());self.assertEqual(gp[1,0],1)
    def test_training_fits_fixed_toy_without_mutating_input(self):
        r=m.demo();self.assertEqual(r['trained']['clusters'],[[0,2],[1,3]])
        self.assertTrue(all(a>=b-1e-12 for a,b in zip(r['loss_trace'],r['loss_trace'][1:])))
        mm=np.zeros(2);p=np.zeros((2,2));m.fit(mm,p,[0,0],steps=1);np.testing.assert_array_equal(mm,0);np.testing.assert_array_equal(p,0)
    def test_split_metrics_are_distinct(self):
        r=m.measures([['a','b','c']],[['a','b'],['c']])
        self.assertAlmostEqual(r['muc']['precision'],1);self.assertAlmostEqual(r['muc']['recall'],.5)
        self.assertAlmostEqual(r['b3']['recall'],5/9);self.assertAlmostEqual(r['b3']['precision'],1)
        self.assertAlmostEqual(r['ceaf_e']['recall'],.8);self.assertAlmostEqual(r['ceaf_e']['precision'],.4)
    def test_missing_spurious_mentions_match_paper_example(self):
        r=m.demo()['missing_spurious_example'];self.assertAlmostEqual(r['muc']['f1'],.4)
        self.assertAlmostEqual(r['b3']['recall'],35/84);self.assertAlmostEqual(r['b3']['precision'],.5)
        self.assertAlmostEqual(r['ceaf_e']['recall'],.65);self.assertAlmostEqual(r['ceaf_e']['precision'],1.3/3)
    def test_ceaf_matching_matches_permutation_oracle(self):
        key=[['a','b'],['c','d'],['e']];resp=[['a','c'],['b','d','e']]
        scores=[sum(2*len(set(resp[i])&set(key[j]))/(len(resp[i])+len(key[j])) for i,j in enumerate(choice)) for choice in itertools.permutations(range(3),2)]
        r=m.measures(key,resp);self.assertAlmostEqual(r['ceaf_e']['precision']*2,max(scores))
    def test_metrics_are_permutation_invariant(self):
        k=[['a','b'],['c']];r=[['b','c'],['a']]
        self.assertEqual(m.measures(k,r),m.measures([['c'],['b','a']],[['a'],['c','b']]))
    def test_empty_and_singleton_policy_is_explicit(self):
        self.assertEqual(m.decode([],np.zeros((0,0)))['clusters'],[])
        self.assertEqual(m.measures([],[])['mean_f1'],0)
        r=m.measures([['a']],[['a']]);self.assertEqual(r['muc']['f1'],0);self.assertEqual(r['b3']['f1'],1)
    def test_future_links_bad_masks_and_duplicate_partition_rejected(self):
        with self.assertRaises(ValueError):m.clusters([-1,1])
        with self.assertRaises(ValueError):m.distribution([0],[[0]],np.ones((1,1),dtype=bool))
        with self.assertRaises(ValueError):m.distribution([0],[[math.nan]])
        with self.assertRaises(ValueError):m.measures([['a'],['a']],[['a']])
        with self.assertRaises(ValueError):m.measures([[]],[])

if __name__=='__main__':unittest.main()
