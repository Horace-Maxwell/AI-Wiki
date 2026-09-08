import copy
from fractions import Fraction as F
import math
import unittest
import smoothing as m


class SmoothingChecks(unittest.TestCase):
    def setUp(self):
        self.train=[['harbor','quay'] for _ in range(8)]+[['old','route'],['new','route'],['coastal','route'],['old','bridge']]
        self.model=m.fit(self.train)

    def test_hand_counts_and_boundary_types(self):
        self.assertEqual(self.model['events'],36);self.assertEqual(self.model['sentences'],12)
        self.assertEqual(self.model['bigram_types'],12);self.assertEqual(len(self.model['vocabulary']),9)
        self.assertEqual(self.model['unigram'][m.EOS],12);self.assertNotIn(m.BOS,self.model['vocabulary'])
        self.assertEqual(self.model['predecessor_types']['quay'],1);self.assertEqual(self.model['predecessor_types']['route'],3)
        self.assertEqual(self.model['counts']['old'],{'route':1,'bridge':1})

    def test_all_probability_methods_have_exact_rational_mass_one(self):
        for method in m.METHODS:
            if method=='stupid-backoff':continue
            for history in [m.BOS,*self.model['counts']]:
                p=m.probabilities(self.model,history,method)
                self.assertTrue(all(isinstance(v,F) for v in p.values()),(method,history))
                self.assertEqual(sum(p.values()),F(1));self.assertTrue(all(0<=v<=1 for v in p.values()))

    def test_mle_and_add_half_conditionals_have_known_fractions(self):
        p=m.probabilities(self.model,'old','mle');self.assertEqual(p['route'],F(1,2));self.assertEqual(p['quay'],0)
        p=m.probabilities(self.model,'old','add-k');self.assertEqual(p['route'],F(3,13));self.assertEqual(p['quay'],F(1,13))

    def test_linear_interpolation_matches_separate_count_tables(self):
        p=m.probabilities(self.model,'old','interpolation',weight=.25)
        self.assertEqual(p['quay'],F(1,6));self.assertEqual(p['route'],F(3,16))
        self.assertEqual(m.probabilities(self.model,'old','interpolation',weight=1),m.probabilities(self.model,'old','mle'))

    def test_witten_bell_uses_distinct_followers_not_token_total(self):
        p=m.probabilities(self.model,'old','witten-bell')
        self.assertEqual(p['route'],F(7,24));self.assertEqual(p['quay'],F(1,9))
        p=m.probabilities(self.model,'harbor','witten-bell')
        self.assertEqual(p['route'],F(1,108))  # T=1, N=8, lower route=3/36.

    def test_absolute_discount_and_continuation_have_different_lower_bases(self):
        a=m.probabilities(self.model,'old','absolute');k=m.probabilities(self.model,'old','kneser-ney')
        self.assertEqual(a['quay'],F(1,9));self.assertEqual(k['quay'],F(1,24))
        self.assertEqual(a['route'],F(7,24));self.assertEqual(k['route'],F(3,8))

    def test_unseen_history_uses_the_explicit_lower_distribution(self):
        for method in ['interpolation','witten-bell','absolute','kneser-ney']:
            p=m.probabilities(self.model,'neverobserved',method)
            self.assertEqual(sum(p.values()),1)
            self.assertEqual(p['quay'],F(1,12) if method=='kneser-ney' else F(2,9))
        with self.assertRaises(ValueError):m.probabilities(self.model,'neverobserved','mle')

    def test_kn_preserves_observed_target_marginals_for_constant_discount(self):
        for discount in [0,.25,.5,1]:
            marginal={w:F(0) for w in self.model['vocabulary']}
            for history,row in self.model['counts'].items():
                p=m.probabilities(self.model,history,'kneser-ney',discount=discount)
                for word in marginal:marginal[word]+=F(sum(row.values()),36)*p[word]
            for word in marginal:self.assertEqual(marginal[word],F(self.model['unigram'].get(word,0),36))

    def test_discount_zero_returns_mle_at_observed_histories(self):
        for history in self.model['counts']:
            for method in ['absolute','kneser-ney']:
                self.assertEqual(m.probabilities(self.model,history,method,discount=0),m.probabilities(self.model,history,'mle'))

    def test_stupid_backoff_has_excess_mass_and_is_not_accepted_for_perplexity(self):
        p=m.probabilities(self.model,'old','stupid-backoff')
        self.assertEqual(sum(p.values()),F(61,45))
        self.assertEqual(sum(m.probabilities(self.model,'neverobserved','stupid-backoff').values()),F(2,5))
        self.assertFalse(m.inspect(self.model,'old','stupid-backoff')['is_probability_model'])
        with self.assertRaises(ValueError):m.evaluate(self.model,[['old','route']],'stupid-backoff')

    def test_known_mle_sentence_includes_eos_and_matches_hand_perplexity(self):
        s=m.evaluate(self.model,[['harbor','quay']],'mle')
        self.assertEqual(s['events'],3);self.assertAlmostEqual(s['mean_nll_nats'],-math.log(2/3)/3)
        self.assertAlmostEqual(s['perplexity'],(1.5)**(1/3))

    def test_missing_bigram_can_be_positive_while_a_never_trained_unk_is_zero(self):
        self.assertEqual(m.evaluate(self.model,[['new','quay']],'mle')['status'],'zero_probability')
        for method in ['add-k','interpolation','witten-bell','absolute','kneser-ney']:
            self.assertEqual(m.evaluate(self.model,[['new','quay']],method)['status'],'finite_log_probability')
        for method in ['mle','interpolation','witten-bell','absolute','kneser-ney']:
            self.assertEqual(m.evaluate(self.model,[['novel','route']],method)['status'],'zero_probability')
        self.assertEqual(m.evaluate(self.model,[['novel','route']],'add-k')['status'],'finite_log_probability')

    def test_training_rare_mapping_supplies_actual_unk_counts(self):
        model=m.fit(self.train,min_count=2)
        self.assertEqual(model['unigram'][m.UNK],3);self.assertEqual(len(model['vocabulary']),6)
        self.assertEqual(m.evaluate(model,[['novel','route']],'kneser-ney')['status'],'finite_log_probability')

    def test_log_scoring_stays_finite_when_display_probability_underflows(self):
        d=m.inspect(self.model,None,'add-k',alpha=5e-324)
        self.assertIn(m.UNK,d['numeric_underflow_targets'])
        self.assertEqual(m.evaluate(self.model,[['novel']],'add-k',alpha=5e-324)['status'],'finite_log_probability')

    def test_evaluation_aggregates_events_not_mean_sentence_perplexities(self):
        a=[['harbor'],['old','route']];scores=[m.evaluate(self.model,[s],'absolute') for s in a]
        combined=m.evaluate(self.model,a,'absolute')
        expected=sum(x['mean_nll_nats']*x['events'] for x in scores)/sum(x['events'] for x in scores)
        self.assertAlmostEqual(combined['mean_nll_nats'],expected);self.assertEqual(combined['events'],5)

    def test_development_grid_selection_is_finite_and_does_not_refit_counts(self):
        before=copy.deepcopy(self.model);dev=[['new','quay'],['old','route']]
        chosen=m.tune_interpolation(self.model,dev);self.assertEqual(self.model,before)
        finite=[x for x in chosen['trials'] if x['evaluation']['status']=='finite_log_probability']
        best=min(finite,key=lambda x:x['evaluation']['mean_nll_nats'])
        self.assertEqual(chosen['weight'],best['weight']);self.assertNotEqual(chosen['weight'],1.)
        with self.assertRaises(ValueError):m.tune_interpolation(self.model,dev,grid=[1.])

    def test_global_good_turing_diagnostic_keeps_missing_buckets_visible(self):
        d=m.good_turing_diagnostic(self.model);self.assertAlmostEqual(d['unseen_mass_estimate'],7/36)
        buckets={r['count']:r for r in d['count_of_counts']}
        self.assertEqual({r:v['types'] for r,v in buckets.items()},{1:7,2:1,3:1,8:3})
        self.assertAlmostEqual(buckets[1]['raw_adjusted_count'],2/7)
        self.assertEqual(buckets[2]['raw_adjusted_count'],3.)
        self.assertIsNone(buckets[3]['raw_adjusted_count']);self.assertEqual(buckets[8]['status'],'next_bucket_missing')

    def test_empty_sentence_and_fixed_vocabulary_boundary(self):
        model=m.fit([[]]);self.assertEqual(model['events'],1)
        for method in ['mle','absolute','kneser-ney','witten-bell']:
            self.assertEqual(m.evaluate(model,[[]],method)['perplexity'],1.)
        before=copy.deepcopy(self.model);m.evaluate(self.model,[['BrandNew']],'add-k');self.assertEqual(self.model,before)

    def test_parameter_spelling_and_probability_mass_remain_exact(self):
        self.assertEqual(m.number(.1),F(1,10))
        for alpha in [5e-324,1e308]:self.assertEqual(sum(m.probabilities(self.model,'old','add-k',alpha=alpha).values()),1)

    def test_invalid_data_configuration_and_histories(self):
        for rows in [[],[None],'a b',[[m.BOS]],[[m.EOS]],[[m.UNK]],[['']],[['\ud800']]]:
            with self.assertRaises(ValueError):m.fit(rows)
        for opts in [{'alpha':0},{'alpha':True},{'weight':-1},{'weight':2},{'discount':-1},{'discount':2},{'backoff':math.nan}]:
            with self.assertRaises(ValueError):m.probabilities(self.model,'old',**opts)
        for h in [m.EOS,'',3,'\ud800']:
            with self.assertRaises(ValueError):m.probabilities(self.model,h)
        with self.assertRaises(ValueError):m.probabilities(self.model,'old','other')
        with self.assertRaises(ValueError):m.fit(self.train,min_count=True)


if __name__=='__main__':unittest.main()
