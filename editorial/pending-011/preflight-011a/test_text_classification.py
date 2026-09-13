import copy,math,unittest
import numpy as np
import text_classification as m


class TextClassificationChecks(unittest.TestCase):
    def test_hand_training_counts_and_posterior(self):
        rows=[m.row('a','x x y','a'),m.row('b','y','b')];model=m.fit(rows,alpha=1)
        np.testing.assert_allclose(np.exp(model['log_terms']),[[3/5,2/5],[1/3,2/3]])
        result=m.predict(model,[m.row('q','x','a')])[0];np.testing.assert_allclose(result['probabilities'],[9/14,5/14])
    def test_repetition_changes_multinomial_evidence(self):
        model=m.fit([m.row('a','x x y','a'),m.row('b','y','b')]);one,two=m.predict(model,[m.row('q1','x','a'),m.row('q2','x x','a')])
        self.assertGreater(two['probabilities'][0],one['probabilities'][0]);self.assertEqual(two['known_tokens'],2)
    def test_vocabulary_document_frequency_is_train_only(self):
        rows=[m.row('a','x x only','a'),m.row('b','x other','b')];model=m.fit(rows,min_df=2);self.assertEqual(model['vocabulary'],['x'])
        result=m.predict(model,[m.row('q','testonly x','a')])[0];self.assertEqual(result['ignored_tokens'],['testonly']);self.assertEqual(model['vocabulary'],['x'])
    def test_empty_and_all_oov_use_prior_and_can_abstain(self):
        model=m.fit([m.row('a','x','a'),m.row('b','y','b')]);results=m.predict(model,[m.row('q1','','a'),m.row('q2','z','a')],threshold=.7)
        for r in results:np.testing.assert_allclose(r['probabilities'],[.5,.5]);self.assertIsNone(r['label']);self.assertEqual(r['known_tokens'],0)
    def test_empty_training_vocabulary_is_a_prior_classifier(self):
        model=m.fit([m.row('a','','a'),m.row('b','','b')]);self.assertEqual(model['vocabulary'],[]);np.testing.assert_allclose(m.predict(model,[m.row('q','x','a')])[0]['probabilities'],[.5,.5])
    def test_tiny_smoothing_keeps_log_probabilities_finite(self):
        model=m.fit([m.row('a','x x','a'),m.row('b','y y','b')],alpha=float.fromhex('0x0.0000000000001p-1022'))
        self.assertTrue(np.isfinite(model['log_terms']).all());r=m.predict(model,[m.row('q','x y','a')])[0];self.assertTrue(np.isfinite(r['log_probabilities']).all())
    def test_smoothing_selection_uses_declared_validation_and_tie_order(self):
        r=m.demo();self.assertEqual([x['macro_f1'] for x in r['validation_trials']],[1,1,1]);self.assertEqual(r['alpha'],.25)
    def test_group_leakage_is_rejected(self):
        with self.assertRaises(ValueError):m.check_splits([m.row('same','x','a')],[m.row('same','y','b')])
        with self.assertRaises(ValueError):m.select_alpha([m.row('same','x','a')],[m.row('same','y','a')])
    def test_abstention_denominators_are_explicit(self):
        r=m.metrics(['a','b','b'],['a',None,'a'],['a','b']);self.assertEqual(r['coverage'],2/3);self.assertEqual(r['accuracy_all'],1/3);self.assertEqual(r['accuracy_accepted'],.5)
        self.assertEqual(r['classes']['b']['fn'],2)
    def test_intended_ambiguous_error_and_low_information_abstention_remain(self):
        r=m.demo();self.assertEqual(r['automatic'][3]['label'],'billing');self.assertEqual(r['test'][3]['label'],'technical')
        self.assertIsNone(r['selective'][4]['label']);self.assertIsNone(r['selective'][5]['label'])
    def test_majority_baseline_does_not_use_test_labels(self):
        r=m.demo();self.assertEqual(r['majority_metrics']['accuracy_all'],2/6)
    def test_invalid_records_hyperparameters_and_labels_rejected(self):
        for alpha in [0,-1,math.nan,True]:
            with self.assertRaises(ValueError):m.fit([m.row('a','x','a')],alpha)
        with self.assertRaises(ValueError):m.fit([])
        with self.assertRaises(ValueError):m.fit([{'group':'a','tokens':'x','label':'a'}])
        with self.assertRaises(ValueError):m.metrics(['a'],['unknown'],['a'])
    def test_training_and_prediction_do_not_mutate_inputs(self):
        rows=[m.row('a','x','a'),m.row('b','y','b')];before=copy.deepcopy(rows);a=m.fit(rows);b=m.fit(rows)
        m.predict(a,[m.row('q','z','a')]);self.assertEqual(rows,before);np.testing.assert_array_equal(a['log_terms'],b['log_terms'])

if __name__=='__main__':unittest.main()
