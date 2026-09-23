"""Independent numerical and semantic checks for six original 014e programs."""
import importlib.util
import itertools
import json
import math
from pathlib import Path
import unittest
import numpy as np

P = Path(__file__).resolve().parent


def load(name):
    spec = importlib.util.spec_from_file_location(name, P/(name+'.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


graph, rdf, linking, completion, transe, embeddings = map(load, ['graph', 'rdf', 'linking', 'completion', 'transe', 'embeddings'])


def finite_difference(test, objective, E, R, expected, atol=2e-7):
    for values, analytical in zip([E, R], expected):
        for index in np.ndindex(values.shape):
            before = values[index]
            values[index] = before+1e-6
            plus = objective()
            values[index] = before-1e-6
            minus = objective()
            values[index] = before
            test.assertAlmostEqual((plus-minus)/2e-6, analytical[index], delta=atol)


class KnowledgeGraph(unittest.TestCase):
    def test_duplicate_claims_and_sources(self):
        result = graph.demo()
        self.assertEqual((result['input_rows'], result['distinct_facts'], result['distinct_assertions']), (6, 4, 5))

    def test_same_name_is_not_identity(self):
        self.assertEqual(graph.demo()['same_label_ids'], ['person:1', 'person:2'])

    def test_missing_is_unknown(self):
        self.assertEqual(graph.answer({}, ('a', 'p', 'b')), 'unknown')
        self.assertEqual(graph.demo()['explicit_negative'], 'refuted')

    def test_conflict_is_not_silently_resolved(self):
        t = ('a', 'p', 'b')
        with self.assertRaises(ValueError): graph.answer({t: {'s'}}, t, {t})

    def test_path_provenance_product(self):
        rows = [('a', 'p', 'b', x) for x in ['s1', 's2']] + [('b', 'q', 'c', x) for x in ['s3', 's4']]
        result = graph.path_answers(graph.ingest(rows), 'a', 'p', 'q')
        self.assertEqual({tuple(r['sources']) for r in result}, set(itertools.product(['s1', 's2'], ['s3', 's4'])))
        self.assertEqual({r['end'] for r in result}, {'c'})

    def test_no_path_and_invalid_assertion(self):
        self.assertEqual(graph.path_answers({}, 'a', 'p', 'q'), [])
        with self.assertRaises(ValueError): graph.ingest([('a', 'p', 'b', '')])


class RdfQuery(unittest.TestCase):
    def setUp(self):
        self.a, self.b, self.c, self.p = map(rdf.iri, ['urn:a', 'urn:b', 'urn:c', 'urn:p'])

    def test_join_against_cartesian_reference(self):
        triples = [(self.a, self.p, self.b), (self.b, self.p, self.c), (self.c, self.p, self.a), (self.a, self.p, self.c)]
        expected = {(x[0], x[2], y[2]) for x in triples for y in triples if x[2] == y[0]}
        actual = rdf.match(triples, [('?x', self.p, '?y'), ('?y', self.p, '?z')])
        self.assertEqual({(r['?x'], r['?y'], r['?z']) for r in actual}, expected)

    def test_repeated_variable_requires_same_term(self):
        triples = [(self.a, self.p, self.b), (self.b, self.p, self.b)]
        self.assertEqual(rdf.match(triples, [('?x', self.p, '?x')]), [{'?x': self.b}])

    def test_projection_bag_and_distinct(self):
        result = rdf.demo()
        self.assertEqual((result['graph_size'], result['joined_rows'], result['projected_rows'], result['distinct_rows']), (5, 2, 2, 1))

    def test_empty_pattern_identity(self):
        self.assertEqual(rdf.match([], []), [{}])
        self.assertEqual(rdf.project([{}], ['?x']), [(None,)])
        self.assertEqual(rdf.match([], [('?x', self.p, '?y')]), [])

    def test_graph_dedup_and_variable_predicate(self):
        t = (self.a, self.p, self.b)
        self.assertEqual(rdf.match([t, t], [(self.a, '?p', self.b)]), [{'?p': self.p}])

    def test_term_equality_is_not_numeric_equality(self):
        integer = 'http://www.w3.org/2001/XMLSchema#integer'
        self.assertNotEqual(rdf.literal('1', integer), rdf.literal('01', integer))
        self.assertEqual(int('1'), int('01'))
        self.assertNotEqual(rdf.literal('Lin', lang='en'), rdf.literal('Lin', lang='zh'))
        self.assertEqual(rdf.literal('Lin', lang='EN'), rdf.literal('Lin', lang='en'))

    def test_blank_scope(self):
        self.assertNotEqual(rdf.blank('doc1', 'b'), rdf.blank('doc2', 'b'))

    def test_invalid_positions_and_projection(self):
        for t in [(rdf.literal('x'), self.p, self.a), (self.a, rdf.blank('doc', 'b'), self.b)]:
            with self.assertRaises(ValueError): rdf.graph([t])
        with self.assertRaises(ValueError): rdf.project([], ['?x', '?x'])


class EntityLinking(unittest.TestCase):
    def test_hand_computed_tfidf_cosine(self):
        model = linking.fit({'one': 'red red blue', 'two': 'green'})
        rank = linking.rank('x', 'red', {'x': {'one': 1, 'two': 1}}, model, prior_weight=0)
        self.assertAlmostEqual(dict(rank)['one'], 2/math.sqrt(5))
        self.assertEqual(dict(rank)['two'], 0)

    def test_context_reverses_prior(self):
        rows = linking.demo()['results']
        self.assertEqual([r['entity'] for r in rows], ['planet', 'metal', 'messenger', None])

    def test_missing_candidate_cannot_be_reranked(self):
        result = linking.demo()
        self.assertEqual(result['missing_alias'], (None, 'no-candidate'))
        self.assertEqual(result['removed_gold'], (None, 'abstain'))

    def test_zero_context_does_not_divide_by_zero(self):
        model = linking.fit({'one': 'red', 'two': ''})
        scores = linking.rank('x', '???', {'x': {'one': 3, 'two': 1}}, model)
        self.assertEqual(scores, [('one', .11249999999999999), ('two', .0375)])

    def test_tie_abstention_and_threshold(self):
        self.assertEqual(linking.decide([('a', .8), ('b', .8)]), (None, 'abstain'))
        self.assertEqual(linking.decide([('a', .35)]), ('a', 'linked'))
        self.assertEqual(linking.decide([('a', .349)]), (None, 'abstain'))

    def test_casefold_alias(self):
        model = linking.fit({'one': 'red'})
        self.assertEqual(linking.rank('X', 'red', {'x': {'one': 1}}, model), [('one', 1)])

    def test_bad_counts_and_nonfinite(self):
        model = linking.fit({'one': 'red'})
        for c in [0, -1, math.inf]:
            with self.assertRaises(ValueError): linking.rank('x', 'red', {'x': {'one': c}}, model)
        with self.assertRaises(ValueError): linking.decide([('x', math.nan)])


class CompletionProtocol(unittest.TestCase):
    def test_hand_filtered_ranks(self):
        x = completion.demo()
        self.assertEqual(x['raw_ranks'], [2, 1]); self.assertEqual(x['filtered_ranks'], [1, 1])
        self.assertEqual(x['raw_mrr'], .75); self.assertEqual(x['filtered_mrr'], 1)

    def test_tie_conventions_and_target_retention(self):
        values = dict.fromkeys('abcd', 2)
        for mode, expected in [('optimistic', 1), ('pessimistic', 4), ('realistic', 2.5)]:
            self.assertEqual(completion.rank(values, 'a', tie=mode), expected)
        self.assertEqual(completion.rank(values, 'a', set(values)), 1)

    def test_two_hop_score_by_hand(self):
        edges = [('a', 'r', 'b'), ('b', 'r', 'c'), ('a', 's', 'c')]
        self.assertEqual(completion.scores(edges, 'a', 'r', 'abc'), {'a': 0, 'b': .1, 'c': 1.1})

    def test_corruptions_change_one_endpoint_and_exclude_train(self):
        positive = ('a', 'r', 'b'); train = {positive, ('c', 'r', 'b')}
        negatives = completion.corruptions(positive, 'abc', train)
        self.assertFalse(set(negatives) & train)
        self.assertTrue(all((h != 'a')+(t != 'b') == 1 and r == 'r' for h, r, t in negatives))
        self.assertTrue(completion.demo()['withheld_positive_can_be_negative'])

    def test_known_filter_does_not_change_raw_predictions(self):
        train = [('a', 'r', 'b'), ('b', 'r', 'c')]; test = [('a', 'r', 'c')]
        before = completion.evaluate(train, test, list('abc'), known=[])
        after = completion.evaluate(train, test, list('abc'), known=[('a', 'r', 'b')])
        self.assertEqual(before['raw_ranks'], after['raw_ranks'])

    def test_invalid_protocols(self):
        with self.assertRaises(ValueError): completion.rank({'a': math.nan}, 'a')
        with self.assertRaises(ValueError): completion.rank({'a': 0}, 'b')
        with self.assertRaises(ValueError): completion.evaluate([('a', 'r', 'b')], [('a', 'r', 'b')], list('ab'))
        with self.assertRaises(ValueError): completion.evaluate([], [('a', 'r', 'c')], list('ab'))


class TransE(unittest.TestCase):
    def test_all_parameter_gradients(self):
        rng = np.random.default_rng(99)
        E, R = rng.normal(size=(3, 2)), rng.normal(size=(1, 2))
        pairs = transe.pairs_for([(0, 0, 1), (1, 0, 2)], 3)
        loss, dE, dR = transe.loss_grad(E, R, pairs)
        finite_difference(self, lambda: transe.loss_grad(E, R, pairs)[0], E, R, [dE, dR])

    def test_norm_distance_not_squared_distance(self):
        E = np.array([[0., 0.], [3., 4.]])
        self.assertEqual(transe.energy(E, np.zeros((1, 2)), [(0, 0, 1)])[0], 5)

    def test_training_and_constraint(self):
        x = transe.demo()
        self.assertGreater(x['initial_loss'], .5)
        self.assertEqual(x['final_loss'], 0)
        self.assertEqual(x['training_tail_ranks'], [1, 1, 1])
        np.testing.assert_allclose(x['entity_norms'], 1, atol=1e-12)
        self.assertNotAlmostEqual(x['relation_norm'], 1)

    def test_triangle_limit(self):
        rng = np.random.default_rng(24)
        for _ in range(30):
            midpoint, a, b = rng.normal(size=(3, 4))
            self.assertLessEqual(np.linalg.norm(a-b), np.linalg.norm(a-midpoint)+np.linalg.norm(b-midpoint)+1e-12)

    def test_zero_distance_subgradient(self):
        E, R = np.zeros((2, 2)), np.zeros((1, 2))
        loss, dE, dR = transe.loss_grad(E, R, transe.pairs_for([(0, 0, 1)], 2))
        self.assertEqual(loss, .5); self.assertTrue(np.isfinite(dE).all()); self.assertTrue(np.isfinite(dR).all())

    def test_corruptions_no_positive_and_one_endpoint(self):
        pairs = transe.pairs_for([(0, 0, 1), (2, 0, 1)], 3)
        self.assertFalse(any(tuple(q) in {(0, 0, 1), (2, 0, 1)} for q in pairs[:, 1]))
        self.assertTrue(all(np.sum(a != b) == 1 for a, b in pairs))

    def test_invalid(self):
        with self.assertRaises(ValueError): transe.normalize(np.zeros((1, 2)))
        with self.assertRaises(ValueError): transe.energy(np.zeros((1, 2)), np.zeros((1, 2)), [(0, 0, 1)])
        with self.assertRaises(ValueError): transe.pairs_for([(0, 0, 0)], 1)


class RelationalEmbeddings(unittest.TestCase):
    def fixture(self, complex_model):
        rng = np.random.default_rng(77); suffix = (2, 2) if complex_model else (2,)
        return rng.normal(size=(3, *suffix)), rng.normal(size=(1, *suffix))

    def test_distmult_gradient(self):
        E, R = self.fixture(False); q = [(0, 0, 1), (2, 0, 2)]; y = [1, -1]
        _, a, b = embeddings.loss_grad(E, R, q, y, False)
        finite_difference(self, lambda: embeddings.loss_grad(E, R, q, y, False)[0], E, R, [a, b])

    def test_complex_gradient_including_self_loop(self):
        E, R = self.fixture(True); q = [(0, 0, 1), (2, 0, 2)]; y = [1, -1]
        _, a, b = embeddings.loss_grad(E, R, q, y, True)
        finite_difference(self, lambda: embeddings.loss_grad(E, R, q, y, True)[0], E, R, [a, b])

    def test_complex_against_native_complex_arithmetic(self):
        E, R = self.fixture(True); q = [(0, 0, 1), (1, 0, 2)]
        native_E, native_R = E[:, 0]+1j*E[:, 1], R[:, 0]+1j*R[:, 1]
        expected = [np.real(np.sum(native_E[h]*native_R[r]*np.conj(native_E[t]))) for h, r, t in q]
        np.testing.assert_allclose(embeddings.scores(E, R, q, True), expected, atol=1e-12)

    def test_symmetry_and_imaginary_antisymmetry(self):
        E, R = self.fixture(False)
        np.testing.assert_allclose(embeddings.scores(E, R, [(0, 0, 1)], False), embeddings.scores(E, R, [(1, 0, 0)], False), atol=1e-12)
        E, R = self.fixture(True); R[:, 0] = 0
        np.testing.assert_allclose(embeddings.scores(E, R, [(0, 0, 1)], True), -embeddings.scores(E, R, [(1, 0, 0)], True), atol=1e-12)

    def test_symmetry_logistic_lower_bound(self):
        for score in [-1000, -2, 0, 3, 1000]:
            loss = (np.logaddexp(0, score)+np.logaddexp(0, -score))/2
            self.assertGreaterEqual(loss, math.log(2)-1e-15)

    def test_fit_is_training_not_generalization(self):
        x = embeddings.demo()
        self.assertAlmostEqual(x['distmult']['data_loss'], math.log(2), places=12)
        self.assertLess(x['complex']['data_loss'], .01)
        self.assertEqual(x['complex']['signed_accuracy'], 1)
        self.assertEqual([x[m]['parameters'] for m in ['distmult', 'complex']], [8, 16])

    def test_invalid_label_and_extreme_loss(self):
        E, R = self.fixture(False)
        with self.assertRaises(ValueError): embeddings.loss_grad(E, R, [(0, 0, 1)], [0], False)
        loss, a, b = embeddings.loss_grad(E*10, R*10, [(0, 0, 1)], [-1], False)
        self.assertTrue(math.isfinite(loss)); self.assertTrue(np.isfinite(a).all()); self.assertTrue(np.isfinite(b).all())


if __name__ == '__main__':
    unittest.main()
