import copy
import json
import math
import unittest
import ngram_models as m


class NgramChecks(unittest.TestCase):
    def setUp(self):
        self.train=[['red','birds','sing'],['blue','birds','fly'],['red','birds','fly'],['blue','fish','swim']]

    def test_training_counts_include_one_eos_and_exclude_bos_from_targets(self):
        model=m.fit(self.train)
        self.assertEqual(model['training_prediction_events'],16);self.assertEqual(model['training_sentences'],4)
        self.assertEqual(len(model['vocabulary']),9);self.assertNotIn(m.BOS,model['vocabulary'])
        self.assertEqual(sum(c[m.EOS] for c in model['counts'].values()),4)
        self.assertEqual(sum(c[m.BOS] for c in model['counts'].values()),0)

    def test_order_minus_one_start_padding_and_empty_sentences(self):
        model=m.fit([[],['a']],order=3)
        self.assertEqual(dict(model['counts'][(m.BOS,m.BOS)]),{m.EOS:1,'a':1})
        self.assertEqual(dict(model['counts'][(m.BOS,'a')]),{m.EOS:1})
        self.assertTrue(all(m.EOS not in h for h in model['counts']))
        self.assertEqual(model['training_prediction_events'],3)
        self.assertEqual(m.sequence_score(model,[])['probability'],.5)

    def test_bigram_conditionals_match_hand_counts(self):
        model=m.fit(self.train);p=m.distribution(model,['birds'])
        self.assertAlmostEqual(p['fly'],2/3);self.assertAlmostEqual(p['sing'],1/3)
        self.assertEqual(p[m.UNK],0.);self.assertAlmostEqual(math.fsum(p.values()),1.)
        self.assertAlmostEqual(m.distribution(model,[])['red'],.5)

    def test_sequence_probability_and_perplexity_match_hand_products(self):
        model=m.fit(self.train);r=m.sequence_score(model,['red','birds','fly'])
        self.assertAlmostEqual(r['probability'],1/3);self.assertEqual(r['prediction_events'],4)
        self.assertAlmostEqual(r['mean_nll_nats'],math.log(3)/4);self.assertAlmostEqual(r['perplexity'],3**.25)
        self.assertAlmostEqual(r['perplexity'],2**(-math.log2(1/3)/4))
        p=m.sequence_score(model,['blue','birds','sing'])
        self.assertAlmostEqual(p['probability'],1/12)

    def test_eos_probability_is_not_dropped_when_it_is_less_than_one(self):
        model=m.fit([['a'],['a','a']]);r=m.sequence_score(model,['a'])
        self.assertAlmostEqual(r['probability'],2/3);self.assertEqual(len(r['log_terms']),2)
        self.assertAlmostEqual(r['perplexity'],math.sqrt(1.5))

    def test_corpus_score_weights_events_not_sentence_perplexities(self):
        rows=[['a'],['a','a']];r=m.evaluate(m.fit(rows),rows)
        self.assertEqual(r['prediction_events'],5)
        self.assertAlmostEqual(r['mean_nll_nats'],-(math.log(2/3)+math.log(2/9))/5)
        self.assertAlmostEqual(r['perplexity'],(27/4)**.2)

    def test_more_context_can_create_a_zero_on_recombined_text(self):
        bigram=m.fit(self.train,2);trigram=m.fit(self.train,3);sentence=['blue','birds','sing']
        self.assertEqual(m.sequence_score(bigram,sentence)['status'],'finite_log_probability')
        r=m.sequence_score(trigram,sentence)
        self.assertEqual(r['status'],'zero_probability');self.assertEqual(r['first_zero_event'],2)
        self.assertIsNone(r['perplexity']);self.assertEqual(r['probability'],0.)
        self.assertLessEqual(m.evaluate(trigram,self.train)['mean_nll_nats'],m.evaluate(bigram,self.train)['mean_nll_nats'])

    def test_positive_additive_smoothing_normalizes_unseen_histories(self):
        model=m.fit(self.train,3,.5);p=m.distribution(model,['unknown','history'])
        self.assertTrue(all(math.isclose(v,1/9,rel_tol=1e-12,abs_tol=1e-12) for v in p.values()))
        self.assertAlmostEqual(sum(p.values()),1.)
        self.assertIsNotNone(m.sequence_score(model,['green','birds','fly'])['perplexity'])
        with self.assertRaises(ValueError):m.distribution(m.fit(self.train,3),['unknown','history'])

    def test_training_only_vocabulary_and_coarsening_are_explicit(self):
        model=m.fit(self.train,2,.5,min_count=2)
        self.assertEqual(set(model['vocabulary']),{'red','blue','birds','fly',m.EOS,m.UNK})
        self.assertEqual(model['observed_unk_targets'],3)
        self.assertEqual(m.mapped_tokens(model,['blue','fish','swim']),['blue',m.UNK,m.UNK])
        self.assertEqual(m.mapped_tokens(model,['green']),[m.UNK]);self.assertNotIn('green',model['frequency'])
        self.assertFalse(m.demo()['vocabulary_change']['comparable_to_full_vocabulary'])

    def test_unknown_test_word_is_a_true_mle_zero_not_a_new_vocabulary_entry(self):
        model=m.fit(self.train);before=copy.deepcopy(model)
        r=m.sequence_score(model,['green','birds','fly'])
        self.assertEqual(r['first_zero_event'],0);self.assertEqual(r['mapped_tokens'][0],m.UNK)
        self.assertEqual(model,before);self.assertNotIn('green',model['vocabulary'])

    def test_log_space_survives_sequence_probability_underflow(self):
        model=m.fit([['a']],2,.5);r=m.sequence_score(model,['a']*1000)
        self.assertEqual(r['status'],'finite_log_probability');self.assertTrue(math.isfinite(r['log_probability']))
        self.assertEqual(r['probability'],0.);self.assertTrue(r['probability_underflow']);self.assertTrue(math.isfinite(r['perplexity']))

    def test_tiny_positive_alpha_is_not_misreported_as_mathematical_zero(self):
        model=m.fit([['a']],1,5e-324);r=m.sequence_score(model,['b']*1000)
        self.assertEqual(r['status'],'finite_log_probability');self.assertTrue(r['probability_underflow'])
        self.assertTrue(math.isfinite(r['mean_nll_nats']));self.assertIsNone(r['perplexity']);self.assertTrue(r['perplexity_overflow'])
        json.dumps(r,allow_nan=False)

    def test_sampling_is_repeatable_and_cap_is_not_eos(self):
        model=m.fit(self.train,3,.5);before=copy.deepcopy(model)
        self.assertEqual(m.generate(model,seed=19),m.generate(model,seed=19));self.assertEqual(model,before)
        capped=m.generate(model,max_new_tokens=0)
        self.assertEqual(capped['generated'],[]);self.assertFalse(capped['ended_with_eos']);self.assertEqual(capped['stop_reason'],'length_cap')
        empty=m.generate(m.fit([[]]),max_new_tokens=1)
        self.assertEqual(empty['generated'],[]);self.assertTrue(empty['ended_with_eos']);self.assertEqual(empty['prediction_draws'],1)

    def test_finite_sentence_mass_matches_an_independent_geometric_sum(self):
        model=m.fit([['a'],['a','a']])
        mass=math.fsum(m.sequence_score(model,['a']*n)['probability'] for n in range(1,11))
        self.assertAlmostEqual(mass,1-3**-10)

    def test_history_uses_only_the_declared_context_after_validating_markers(self):
        model=m.fit(self.train,3,.5)
        self.assertEqual(m.distribution(model,['red','blue','birds']),m.distribution(model,['blue','birds']))
        self.assertEqual(m.context_key(model,['red']),(m.BOS,'red'))
        self.assertEqual(m.context_key(m.fit(self.train,1),['red','birds']),())
        for history in [[m.EOS],['red',m.BOS],['\ud800'],'red']:
            with self.assertRaises(ValueError):m.distribution(model,history)

    def test_invalid_configuration_and_reserved_input_markers(self):
        for rows in [[],['not pretokenized'],[[m.BOS]],[[m.EOS]],[[m.UNK]],[['']],[[None]]]:
            with self.assertRaises(ValueError):m.fit(rows)
        for order in [0,5,True,1.5]:
            with self.assertRaises(ValueError):m.fit(self.train,order=order)
        for alpha in [-1,True,float('nan'),float('inf'),1e308]:
            with self.assertRaises(ValueError):m.fit(self.train,alpha=alpha)
        for minimum in [0,True,1.5]:
            with self.assertRaises(ValueError):m.fit(self.train,min_count=minimum)
        model=m.fit(self.train)
        with self.assertRaises(ValueError):m.evaluate(model,[])
        with self.assertRaises(ValueError):m.generate(model,max_new_tokens=-1)
        with self.assertRaises(ValueError):m.generate(model,seed=True)

    def test_all_demo_results_are_strict_json_with_explicit_zero_status(self):
        result=m.demo();encoded=json.dumps(result,allow_nan=False)
        self.assertNotIn('Infinity',encoded);self.assertEqual(result['training_prediction_events'],16)
        for value in result['results'].values():
            self.assertEqual(value['training']['prediction_events'],16)
            self.assertEqual(value['test_scores']['seen']['prediction_events'],4)


if __name__=='__main__':unittest.main()
