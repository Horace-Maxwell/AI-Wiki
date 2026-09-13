import math
import unittest
import numpy as np
import low_resource as m


class LowResourceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.result=m.demo()

    def test_beta_posterior_update_by_hand(self):
        updates=self.result['rare_bright_posteriors'];np.testing.assert_allclose([r['mean'] for r in updates],[.9,.6,.45])
        self.assertAlmostEqual(updates[2]['alpha'],1.8);self.assertAlmostEqual(updates[2]['beta'],2.2)
        self.assertAlmostEqual(updates[2]['variance'],1.8*2.2/(16*5))
        np.testing.assert_allclose([r['variance'] for r in updates],[.03,.06,.0495])

    def test_scratch_and_transfer_zero_label_metrics(self):
        self.assertEqual(self.result['scratch'][0]['mean']['micro'],.5)
        r=self.result['zero_label_transfer'];self.assertEqual(r['micro'],.8);self.assertEqual(r['macro'],.5);self.assertEqual(r['worst_group'],0)

    def test_budget_one_exact_expectation_and_negative_transfer(self):
        scratch=self.result['scratch'][1]['mean'];transfer=self.result['transfer'][1]['mean']
        self.assertAlmostEqual(scratch['micro'],.65);self.assertAlmostEqual(scratch['macro'],.625)
        self.assertAlmostEqual(transfer['micro'],.8);self.assertAlmostEqual(transfer['macro'],.5)
        self.assertGreater(transfer['micro'],scratch['micro']);self.assertLess(transfer['macro'],scratch['macro'])

    def test_budget_two_rare_pair_probability(self):
        transfer=self.result['transfer'][2]['mean'];self.assertAlmostEqual(transfer['micro'],.8+.2/66)
        self.assertAlmostEqual(transfer['macro'],.5+.5/66)

    def test_enumeration_counts_and_full_budget(self):
        for method in ['scratch','transfer']:
            for row in self.result[method]:self.assertEqual(row['subsets'],math.comb(12,row['budget']))
            self.assertEqual(self.result[method][-1]['mean']['macro'],1);self.assertEqual(self.result[method][-1]['subset_std']['macro'],0)
            self.assertEqual(sum(x['subsets'] for x in self.result[method]),1070)

    def test_subset_variation_is_kept_visible(self):
        r=self.result['scratch'][1];self.assertGreater(r['subset_std']['macro'],0)
        self.assertEqual(r['minimum_macro'],.5);self.assertEqual(r['maximum_macro'],.75)

    def test_stronger_wrong_prior_can_survive_all_available_labels(self):
        pool,test=m.invented_data();r=m.evaluate(m.fit(pool,{'bright':.9,'dim':.1},strength=4),test)
        self.assertEqual(r['per_group']['common']['accuracy'],1);self.assertEqual(r['per_group']['rare']['accuracy'],0)

    def test_annotation_order_does_not_change_posterior(self):
        pool,_=m.invented_data();a=m.fit(pool);b=m.fit(pool[::-1])
        for group in ['common','rare']:
            for cue in m.CUES:self.assertEqual(m.posterior(a,group,cue),m.posterior(b,group,cue))

    def test_unseen_group_uses_declared_prior(self):
        r=m.posterior(m.fit([]),'unseen','bright');self.assertEqual(r['target_labels'],0);self.assertEqual(r['mean'],.5)

    def test_leakage_and_duplicate_ids_rejected(self):
        pool,test=m.invented_data()
        with self.assertRaises(ValueError):m.evaluate(m.fit(pool[:1]),pool[:1])
        with self.assertRaises(ValueError):m.learning_curve(pool,pool,[0])
        with self.assertRaises(ValueError):m.fit([pool[0],pool[0]])

    def test_zero_label_curve_and_stable_inputs(self):
        pool,test=m.invented_data();model=m.fit(pool[:1]);pool[0]['label']=0
        self.assertEqual(m.posterior(model,'common','bright')['mean'],2/3)
        self.assertEqual(m.learning_curve([],test,[0])[0]['subsets'],1)

    def test_invalid_priors_budgets_and_labels(self):
        for prior in [{'bright':0,'dim':.5},{'bright':1,'dim':.5},{'bright':np.nan,'dim':.5},{}]:
            with self.assertRaises(ValueError):m.fit([],prior)
        for strength in [0,-1,np.nan,True]:
            with self.assertRaises(ValueError):m.fit([],strength=strength)
        pool,test=m.invented_data()
        for budgets in [[True],[13],[0,0]]:
            with self.assertRaises(ValueError):m.learning_curve(pool,test,budgets)
        pool[0]['label']=True
        with self.assertRaises(ValueError):m.fit(pool)


if __name__=='__main__':unittest.main()
