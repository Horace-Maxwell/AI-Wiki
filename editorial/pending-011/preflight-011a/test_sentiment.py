import unittest
import sentiment as m


class SentimentChecks(unittest.TestCase):
    def test_zero_net_can_be_conflict_instead_of_neutral(self):
        r=m.analyze('food good but food bad')['aspects']['food'];self.assertEqual(r['net'],0);self.assertEqual(r['label'],'conflict')
        self.assertEqual(m.analyze('food arrived')['aspects']['food']['label'],'neutral')
    def test_positive_and_negative_aspects_remain_distinct(self):
        r=m.demo()['mixed_aspects']['aspects'];self.assertEqual(r['food']['label'],'positive');self.assertEqual(r['service']['label'],'negative')
    def test_negation_changes_local_polarity(self):
        self.assertEqual(m.analyze('food not bad')['aspects']['food']['label'],'positive')
        self.assertEqual(m.analyze('food not good')['aspects']['food']['label'],'negative')
    def test_double_negation_parity_and_window_boundary(self):
        self.assertEqual(m.analyze('food not never good')['aspects']['food']['label'],'positive')
        self.assertEqual(m.analyze('food not a b c good')['aspects']['food']['label'],'positive')
    def test_contrast_stops_negation_scope(self):
        r=m.analyze('food not good but service good')['aspects'];self.assertEqual(r['food']['label'],'negative');self.assertEqual(r['service']['label'],'positive')
    def test_intensifier_and_negation_are_explicit(self):
        e=m.demo()['intensifier']['evidence'][0];self.assertEqual(e['base'],2);self.assertEqual(e['modifier'],1.5);self.assertEqual(e['value'],-3)
    def test_known_composition_and_sarcasm_failures_are_retained(self):
        r=m.demo()['cases'];self.assertEqual(r[4]['gold_intent'],'positive');self.assertEqual(r[4]['prediction'],'negative')
        self.assertEqual(r[5]['gold_intent'],'negative');self.assertEqual(r[5]['prediction'],'positive')
    def test_equal_accuracy_can_hide_different_errors(self):
        r=m.demo();self.assertAlmostEqual(r['with_negation']['accuracy'],4/6);self.assertEqual(r['with_negation']['accuracy'],r['without_negation']['accuracy'])
        self.assertNotEqual([c['prediction'] for c in r['cases']],[c['without_negation'] for c in r['cases']])
        self.assertEqual(r['with_negation']['macro_f1'],.75)
    def test_closest_term_and_preceding_tie_rule(self):
        r=m.analyze('food is good and service is bad');self.assertEqual([e['aspect'] for e in r['evidence']],['food','service'])
    def test_unassigned_opinions_and_implicit_aspects_not_invented(self):
        r=m.analyze('delicious but expensive');self.assertEqual(r['aspects'],{})
        r=m.analyze('great');self.assertEqual(r['unassigned_opinions'],1);self.assertIsNone(r['evidence'][0]['aspect'])
    def test_every_evidence_span_matches_original_text(self):
        text='  FOOD: Very GOOD!';r=m.analyze(text)
        for t in r['tokens']:self.assertEqual(text[slice(*t['span'])].casefold(),t['word'])
        for e in r['evidence']:self.assertEqual(text[slice(*e['span'])].casefold(),e['word'])
    def test_unicode_and_numbers_are_retained_as_tokens(self):
        r=m.analyze('屏幕 2 good');self.assertEqual([t['word'] for t in r['tokens']],['屏','幕','2','good'])
    def test_invalid_contracts_and_empty_text(self):
        for n in [-1,6,True]:
            with self.assertRaises(ValueError):m.analyze('food good',negation_window=n)
        with self.assertRaises(ValueError):m.analyze('food good',aspects=['food','food'])
        self.assertEqual(m.analyze('')['aspects'],{});self.assertEqual(m.metrics([],[])['macro_f1'],0)

if __name__=='__main__':unittest.main()
