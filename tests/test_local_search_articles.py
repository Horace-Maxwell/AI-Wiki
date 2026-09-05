"""Independent MAX-CUT enumeration and neighborhood/accounting checks."""
from itertools import combinations, product
from pathlib import Path
import re
import unittest
from test_sample_articles import example


def objective(n, edges, bits):
    # A dense matrix and bit arithmetic provide a separate full scorer.
    matrix = [[0] * n for _ in range(n)]
    for u, v, w in edges:
        matrix[min(u, v)][max(u, v)] = w
    mask = sum(bit << u for u, bit in enumerate(bits))
    return sum(matrix[u][v] * (((mask >> u) ^ (mask >> v)) & 1)
               for u in range(n) for v in range(u + 1, n))


def changed(bits, move):
    return tuple(1 - bit if u in move else bit
                 for u, bit in enumerate(bits))


class LocalSearchChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns = example('local-search')

    def test_all_small_weighted_graphs_and_moves_match_full_differences(self):
        n = 4
        pairs = list(combinations(range(n), 2))
        for weights in product((0, 1, 3), repeat=len(pairs)):
            edges = [(u, v, w) for (u, v), w in zip(pairs, weights)]
            graph = self.ns['make_graph'](n, edges)
            states = list(product((0, 1), repeat=n))
            scores = {s: objective(n, edges, s) for s in states}
            for state in states:
                self.assertEqual(self.ns['cut_value'](graph, state), scores[state])
                gains = []
                for move in [*( (u,) for u in range(n)), *pairs]:
                    delta, visits = self.ns['gain'](graph, state, move)
                    self.assertEqual(delta, scores[changed(state, move)] - scores[state])
                    self.assertEqual(visits, 3 * len(move))
                    if len(move) == 1:
                        gains.append(delta)
                self.assertEqual(sum(gains), 2 * (sum(weights) - 2 * scores[state]))
                if max(gains) <= 0:
                    self.assertGreaterEqual(2 * scores[state], sum(weights))
                    self.assertGreaterEqual(2 * scores[state], max(scores.values()))

    def test_exhaustive_unweighted_solver_certificates_and_budget_bounds(self):
        n = 4
        pairs = list(combinations(range(n), 2))
        for present in product((False, True), repeat=len(pairs)):
            edges = [(*pair, 1) for pair, keep in zip(pairs, present) if keep]
            graph = self.ns['make_graph'](n, edges)
            states = list(product((0, 1), repeat=n))
            exact = max(objective(n, edges, s) for s in states)
            for state in states:
                for k in (1, 2):
                    result = self.ns['search'](graph, state, k, 200)
                    self.assertEqual(result['status'], 'local-optimum')
                    value = objective(n, edges, result['state'])
                    self.assertEqual(result['value'], value)
                    self.assertGreaterEqual(value, objective(n, edges, state))
                    self.assertLessEqual(result['accepted'], len(edges))
                    self.assertGreaterEqual(2 * value, exact)
                    for neighbor in states:
                        distance = sum(a != b for a, b in zip(neighbor, result['state']))
                        if 1 <= distance <= k:
                            self.assertLessEqual(objective(n, edges, neighbor), value)
                    # Four vertices and complement symmetry only: at most two
                    # flips reach a representative of every unlabeled cut.
                    if k == 2:
                        self.assertEqual(value, exact)
                    for budget in (0, 1, 3, 4, 9, 10):
                        limited = self.ns['search'](graph, state, k, budget)
                        self.assertLessEqual(limited['evaluations'], budget)
                        self.assertEqual(limited['value'], objective(n, edges, limited['state']))
                        self.assertGreaterEqual(limited['value'], objective(n, edges, state))
                        if limited['status'] == 'local-optimum':
                            for neighbor in states:
                                distance = sum(a != b for a, b in zip(neighbor, limited['state']))
                                if 1 <= distance <= k:
                                    self.assertLessEqual(objective(n, edges, neighbor), limited['value'])

    def test_original_example_shared_edge_and_fixed_budget_table(self):
        graph, start = self.ns['graph'], self.ns['start']
        self.assertEqual(self.ns['gain'](graph, start, (1, 2)), (4, 4))
        first = self.ns['search'](graph, start, 1, 10)
        second = self.ns['search'](graph, start, 2, 10)
        self.assertEqual((first['value'], first['status'], first['evaluations'], first['edge_visits']),
                         (6, 'local-optimum', 4, 8))
        self.assertEqual((second['value'], second['status'], second['evaluations'], second['edge_visits']),
                         (10, 'budget', 10, 32))
        for k, wins, total, visits in ((1, 14, 152, 240), (2, 16, 160, 512)):
            runs = [self.ns['search'](graph, s, k, 10) for s in product((0, 1), repeat=4)]
            self.assertEqual(sum(r['value'] == 10 for r in runs), wins)
            self.assertEqual(sum(r['value'] for r in runs), total)
            self.assertEqual(sum(r['edge_visits'] for r in runs), visits)

    def test_partial_sweep_applies_best_examined_but_never_certifies(self):
        graph = self.ns['make_graph'](3, [(0, 1, 1), (1, 2, 7)])
        result = self.ns['search'](graph, (0, 0, 0), 1, 1)
        self.assertEqual((result['state'], result['value'], result['status']),
                         ((1, 0, 0), 1, 'budget'))
        self.assertEqual(self.ns['gain'](graph, result['state'], (2,))[0], 7)
        # Budget exactly ends after a full improving sweep: another sweep
        # is still required to certify the new state's local optimality.
        pair = self.ns['make_graph'](2, [(0, 1, 1)])
        self.assertEqual(self.ns['search'](pair, (0, 0), 1, 2)['status'], 'budget')
        self.assertEqual(self.ns['search'](pair, (0, 0), 1, 4)['status'], 'local-optimum')

    def test_empty_edges_symmetry_and_no_input_mutation(self):
        graph = self.ns['make_graph'](5, [])
        initial = [0, 1, 0, 1, 0]
        saved = initial[:]
        result = self.ns['search'](graph, initial, 2, 15)
        self.assertEqual(result['status'], 'local-optimum')
        self.assertEqual((result['evaluations'], result['edge_visits']), (15, 0))
        self.assertEqual(initial, saved)
        single = self.ns['make_graph'](1, [])
        self.assertEqual(self.ns['search'](single, (1,), 2, 1)['status'], 'local-optimum')
        self.assertEqual(self.ns['search'](single, (1,), 2, 0)['state'], (1,))
        for state in product((0, 1), repeat=4):
            self.assertEqual(self.ns['cut_value'](self.ns['graph'], state),
                             self.ns['cut_value'](self.ns['graph'], tuple(1-b for b in state)))

    def test_rejects_invalid_graphs_and_search_inputs(self):
        make, search = self.ns['make_graph'], self.ns['search']
        for n in (0, -1, True, 1.5):
            with self.assertRaises(ValueError):
                make(n, [])
        for edges in ([(0, 0, 1)], [(0, 2, 1)], [(True, 1, 1)],
                      [(0, 1, -1)], [(0, 1, True)], [(0, 1, 1.5)],
                      [(0, 1, 1), (1, 0, 2)]):
            with self.assertRaises(ValueError):
                make(2, edges)
        graph = make(2, [(1, 0, 0)])
        for state in ((0,), (0, 2), (True, 0), (0., 1)):
            with self.assertRaises(ValueError):
                search(graph, state)
        for k in (0, 3, True, 1.0):
            with self.assertRaises(ValueError):
                search(graph, (0, 1), k=k)
        for budget in (-1, True, 1.5):
            with self.assertRaises(ValueError):
                search(graph, (0, 1), budget=budget)

    def test_bilingual_equations_code_and_section_order(self):
        root = Path(__file__).resolve().parents[1]
        en, zh = [(root / f'src/content/articles/{language}/local-search.mdx').read_text()
                  for language in ('en', 'zh')]
        expected = ['intuition', 'theory', 'implementation', 'limitations', 'exercises', 'research']
        for text in (en, zh):
            self.assertEqual(re.findall(r'<h2 id="([^"]+)">', text), expected)
        self.assertEqual(re.findall(r'\$\$([\s\S]*?)\$\$', en), re.findall(r'\$\$([\s\S]*?)\$\$', zh))
        self.assertEqual(re.findall(r'```python\n([\s\S]*?)```', en), re.findall(r'```python\n([\s\S]*?)```', zh))


if __name__ == '__main__':
    unittest.main()
