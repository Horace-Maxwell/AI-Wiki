import unittest
import numpy as np
import language_evaluation as m


class EvaluationTests(unittest.TestCase):
    def test_repetition_uses_clipped_counts(self):
        c=m.config(order=1,beta=2);r=m.corpus(['aaa'],['ab'],c);self.assertEqual(r['counts'],[[[1,3,2]]]);self.assertAlmostEqual(r['score'],5/11)
    def test_averages_orders_before_f_score(self):
        c=m.config(order=2,beta=2,whitespace=True,lowercase=True);r=m.corpus(['A B'],['ab'],c)
        self.assertAlmostEqual(r['precision'],1/3);self.assertAlmostEqual(r['recall'],.5);self.assertAlmostEqual(r['score'],5/11)
    def test_identity_and_empty_contract(self):
        for text in ['a','中文','abcdef']:self.assertEqual(m.corpus([text],[text])['score'],1)
        for a,b in [('', ''),('','a'),('a','')]:self.assertEqual(m.corpus([a],[b])['score'],0)
    def test_short_sentences_use_available_orders(self):
        r=m.corpus(['a'],['a'],m.config(order=6));self.assertEqual(r['effective_order'],1)
    def test_configuration_and_signature(self):
        d=m.demo()['settings'];self.assertEqual(d[0]['score'],0);self.assertEqual(d[1]['score'],1);self.assertAlmostEqual(d[2]['score'],5/11);self.assertEqual(len({r['signature'] for r in d}),3)
    def test_aggregation_can_reverse_ranking(self):
        d=m.demo()['aggregation'];self.assertAlmostEqual(d['A']['score'],10/12);self.assertAlmostEqual(d['B']['score'],6/12);self.assertEqual(d['A']['macro'],.5);self.assertAlmostEqual(d['B']['macro'],.7)
    def test_no_ngrams_cross_sentence_boundaries(self):
        r=m.corpus(['a','b'],['ab','']);self.assertEqual(r['effective_order'],1);self.assertEqual(np.array(r['counts'])[:,1,1].sum(),0)
    def test_negation_error_can_keep_high_overlap(self):
        r=m.demo()['negation'];self.assertNotEqual(r['reference'],r['candidate']);self.assertGreater(r['score']['score'],.7)
    def test_paired_enumeration_matches_four_hand_cases(self):
        r=m.demo()['paired'];self.assertEqual(r['resamples'],4);self.assertAlmostEqual(r['observed'],1/3);self.assertAlmostEqual(r['mean'],(.6+1/3+1/3-1)/4);self.assertAlmostEqual(r['positive_fraction'],3/4);np.testing.assert_allclose(r['interval95'],[-1,.6])
    def test_identical_systems_have_zero_difference(self):
        r=m.demo()['identical'];self.assertEqual(r['interval95'],[0,0]);self.assertEqual(r['positive_fraction'],0);self.assertEqual(r['mean'],0)
    def test_paired_permutation_and_system_swap(self):
        d=m.demo()['aggregation'];a,b,refs=[d[k] for k in ['a','b','references']];c=m.config(order=1,beta=1);r=m.paired_bootstrap(a,b,refs,c);reversed_order=m.paired_bootstrap(a[::-1],b[::-1],refs[::-1],c);self.assertEqual(r,reversed_order)
        swapped=m.paired_bootstrap(b,a,refs,c);self.assertAlmostEqual(r['observed'],-swapped['observed']);np.testing.assert_allclose(r['interval95'],[-swapped['interval95'][1],-swapped['interval95'][0]])
    def test_invalid_configuration_and_alignment(self):
        for args in [dict(order=True),dict(order=0),dict(beta=0),dict(beta=float('nan')),dict(whitespace=1)]:
            with self.assertRaises(ValueError):m.config(**args)
        for h,r in [([],[]),(['a'],[]),(['x'*201],['a'])]:
            with self.assertRaises(ValueError):m.corpus(h,r)
        with self.assertRaises(ValueError):m.paired_bootstrap(['a']*6,['a']*6,['a']*6)


if __name__=='__main__':unittest.main()
