"""Hand calculations, independent enumeration and input boundaries for 014f.

Normal imports intentionally bind preloaded actual-MDX modules during draft checks.
"""
import itertools
import math
import unittest
import metrics
import judgments


class RetrievalMetrics(unittest.TestCase):
    def test_hand_precision_recall_ap(self):
        a = metrics.demo()['query_a']
        self.assertEqual((a['precision'], a['recall'], a['rr']), (.5, .5, 1))
        self.assertAlmostEqual(a['ap'], 5/6)
        self.assertEqual(a['judged_fraction'], .5)

    def test_aggregation_weights(self):
        a = metrics.demo()['aggregate']
        self.assertAlmostEqual(a['map'], 31/60)
        self.assertAlmostEqual(a['macro_recall'], .35)
        self.assertAlmostEqual(a['micro_recall'], 2/7)
        self.assertEqual(a['mrr'], 1)

    def test_gain_is_declared(self):
        a = metrics.demo()
        self.assertAlmostEqual(a['reversed_exponential']['ndcg'], (1+7/math.log2(3))/(7+1/math.log2(3)))
        self.assertAlmostEqual(a['reversed_linear']['ndcg'], (1+3/math.log2(3))/(3+1/math.log2(3)))
        self.assertNotEqual(a['reversed_linear']['ndcg'], a['reversed_exponential']['ndcg'])

    def test_permutations_against_independent_ap_and_ideal(self):
        labels = {'a': 3, 'b': 1, 'c': 0, 'd': 2}
        for run in itertools.permutations(labels):
            positive_ranks = [run.index(d)+1 for d, g in labels.items() if g]
            expected = sum(sum(j <= i for j in positive_ranks)/i for i in positive_ranks)/3
            actual = metrics.evaluate(run, labels, 4)
            self.assertAlmostEqual(actual['ap'], expected)
            all_gains = [sum((2**labels[d]-1)/math.log2(i+2) for i, d in enumerate(p))
                         for p in itertools.permutations(labels)]
            self.assertAlmostEqual(actual['idcg'], max(all_gains))
            self.assertLessEqual(actual['ndcg'], 1)

    def test_unretrieved_positive_stays_in_denominator(self):
        a = metrics.evaluate(['a'], {'a': 1, 'b': 1}, 3)
        self.assertEqual((a['precision'], a['recall'], a['ap']), (1/3, .5, .5))

    def test_no_relevant_and_empty_runs(self):
        a = metrics.evaluate([], {'a': 1}, 2)
        self.assertEqual((a['precision'], a['recall'], a['ap'], a['rr'], a['ndcg']), (0, 0, 0, 0, 0))
        self.assertIsNone(a['judged_fraction'])
        a = metrics.evaluate(['x'], {'x': 0}, 2)
        for key in ('recall', 'ap', 'ndcg'): self.assertIsNone(a[key])
        self.assertEqual(a['rr'], 0)

    def test_missing_runs_and_declared_queries(self):
        a = metrics.aggregate({'A': ['a']}, {'A': {'a': 1}, 'B': {'b': 1}, 'C': {'c': 0}}, 1)
        self.assertEqual((a['queries'], a['queries_with_relevant'], a['map'], a['mrr']), (3, 2, .5, 1/3))
        self.assertIsNone(metrics.aggregate({}, {}, 1)['map'])
        with self.assertRaises(ValueError): metrics.aggregate({'A': []}, {}, 1)

    def test_unknown_documents_and_strict_policy(self):
        self.assertEqual(metrics.evaluate(['u'], {'a': 1}, 1)['unjudged'], ['u'])
        with self.assertRaises(ValueError): metrics.evaluate(['u'], {'a': 1}, 1, unjudged='error')

    def test_ties_and_nonfinite_scores(self):
        self.assertEqual(metrics.ranked({'b': 1, 'a': 1}), ['a', 'b'])
        for score in [math.nan, math.inf, -math.inf]:
            with self.assertRaises(ValueError): metrics.ranked({'a': score})

    def test_invalid_inputs(self):
        for k in [0, -1, True, 1.5]:
            with self.assertRaises(ValueError): metrics.evaluate([], {}, k)
        for grade in [-1, 31, True, 1.5]:
            with self.assertRaises(ValueError): metrics.evaluate(['a'], {'a': grade}, 1)
        with self.assertRaises(ValueError): metrics.evaluate(['a', 'a'], {'a': 1}, 2)
        with self.assertRaises(ValueError): metrics.evaluate([''], {}, 1)
        with self.assertRaises(ValueError): metrics.evaluate([], {}, 1, gain='other')
        with self.assertRaises(ValueError): metrics.evaluate([], {}, 1, unjudged='other')


class RelevanceJudgments(unittest.TestCase):
    def test_pool_union_and_monotonicity(self):
        runs = {'a': ['x', 'y', 'z'], 'b': ['y', 'x', 'q']}
        self.assertEqual(judgments.pool(runs, 1), ['x', 'y'])
        for k in [1, 2, 3]:
            self.assertLessEqual(set(judgments.pool(runs, k)), set(judgments.pool(runs, k+1)))

    def test_only_acquired_documents_reach_assessor(self):
        visited = []
        def assessor(d): visited.append(d); return 1
        docs = judgments.pool({'A': ['x', 'y'], 'B': ['x', 'z']}, 1)
        self.assertEqual(judgments.assess(docs, assessor), {'x': 1})
        self.assertEqual(visited, ['x'])

    def test_missing_is_not_negative(self):
        a = judgments.precision_view(['u', 'n'], {'n': 0}, 2)
        self.assertEqual((a['precision'], a['judged_fraction'], a['unjudged']), (0, .5, ['u']))

    def test_condensed_ranking_changes_positions(self):
        a = judgments.demo()
        self.assertEqual(a['newcomer_zero']['precision'], 0)
        self.assertEqual(a['newcomer_condensed']['precision'], 1)
        self.assertEqual(a['newcomer_condensed']['selected'], ['a', 'c'])
        self.assertEqual(a['newcomer_oracle']['precision'], .5)
        self.assertEqual(a['newcomer_expanded']['precision'], .5)

    def test_agreement_intersection_and_binary_threshold(self):
        a = judgments.agreement({'a': 2, 'b': 1, 'x': 0}, {'a': 1, 'b': 0, 'y': 2})
        self.assertEqual(a, dict(compared=2, exact=0, binary=.5, disagreements=['a', 'b']))
        self.assertIsNone(judgments.agreement({'a': 0}, {'b': 0})['exact'])

    def test_adjudication_keeps_reasons_and_inputs(self):
        left, right = {'a': 2}, {'a': 0}
        final, audit = judgments.adjudicate(left, right, {'a': (1, 'Partial evidence only.')})
        self.assertEqual((left, right, final), ({'a': 2}, {'a': 0}, {'a': 1}))
        self.assertEqual(audit[0]['reason'], 'Partial evidence only.')

    def test_incomplete_or_unjustified_adjudication_rejected(self):
        for resolutions in [{}, {'a': (1, '')}, {'a': (3, 'reason')}, {'a': (1, 'ok'), 'b': (0, 'extra')}]:
            with self.assertRaises(ValueError): judgments.adjudicate({'a': 2}, {'a': 0}, resolutions)
        with self.assertRaises(ValueError): judgments.adjudicate({'a': 2}, {}, {})

    def test_empty_and_short_lists(self):
        self.assertEqual(judgments.pool({}, 1), [])
        self.assertIsNone(judgments.precision_view([], {}, 2)['judged_fraction'])
        self.assertEqual(judgments.precision_view(['a'], {'a': 1}, 2)['precision'], .5)

    def test_invalid_labels_rankings_and_policy(self):
        for grade in [-1, 3, True, 1.5]:
            with self.assertRaises(ValueError): judgments.agreement({'a': grade}, {})
        for run in [['a', 'a'], ['']]:
            with self.assertRaises(ValueError): judgments.pool({'A': run}, 1)
        for k in [0, True, 1.5]:
            with self.assertRaises(ValueError): judgments.pool({}, k)
            with self.assertRaises(ValueError): judgments.precision_view([], {}, k)
        with self.assertRaises(ValueError): judgments.precision_view([], {}, 1, 'guess')


if __name__ == '__main__':
    unittest.main()
