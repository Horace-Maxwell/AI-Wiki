"""Independent distance oracles and counterexamples for bidirectional BFS and IDA*."""
from collections import deque
from itertools import product
from pathlib import Path
import json
import random
import unittest
from test_sample_articles import example


def distances(graph, n):
    result = [[0 if i == j else float('inf') for j in range(n)] for i in range(n)]
    for u, edges in graph.items():
        for v, cost in edges:
            result[u][v] = min(result[u][v], cost)
    for k, i, j in product(range(n), repeat=3):
        result[i][j] = min(result[i][j], result[i][k]+result[k][j])
    return result


class BidirectionalIDAChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bi = example('bidirectional-search')
        cls.ida = example('ida-star')

    def test_all_four_vertex_directed_graphs(self):
        edges = [(u, v) for u in range(4) for v in range(4) if u != v]
        for mask in range(1 << 12):
            graph = {u: [u] for u in range(4)}
            for bit, (u, v) in enumerate(edges):
                if mask & (1 << bit): graph[u].append(v)
            exact = distances({u: [(v, 1) for v in vs] for u, vs in graph.items()}, 4)
            for goal in range(4):
                path = self.bi['bidirectional_bfs'](graph, 0, goal)
                if exact[0][goal] == float('inf'):
                    self.assertIsNone(path)
                else:
                    self.assertEqual(len(path)-1, exact[0][goal])
                    self.assertEqual((path[0], path[-1]), (0, goal))
                    self.assertTrue(all(v in graph[u] for u, v in zip(path, path[1:])))

    def test_arbitrary_vertex_interleaving_can_stop_too_early(self):
        graph = {'S': ['A', 'B'], 'A': ['C'], 'B': ['D'], 'C': ['E'], 'E': ['G'], 'D': ['G']}
        reverse = {'G': ['E', 'D'], 'E': ['C'], 'D': ['B'], 'C': ['A'], 'A': ['S'], 'B': ['S']}
        queues = [deque(['S']), deque(['G'])]
        seen = [{'S': 0}, {'G': 0}]
        bad_length = None
        for direction in [0, 1, 0, 1]:
            u = queues[direction].popleft()
            for v in [graph, reverse][direction].get(u, ()):
                if v not in seen[direction]:
                    seen[direction][v] = seen[direction][u]+1
                    queues[direction].append(v)
                if v in seen[1-direction]:
                    bad_length = seen[0][v]+seen[1][v]
                    break
            if bad_length is not None: break
        self.assertEqual(bad_length, 4)
        self.assertEqual(self.bi['bidirectional_bfs'](graph, 'S', 'G'), ['S', 'B', 'D', 'G'])

    def test_illustration_and_nonreserved_none_vertices(self):
        data = json.loads((Path(__file__).resolve().parents[1]/'src/data/bidirectional-illustration.json').read_text())
        graph = data['graph']
        forward = {'S', *graph['S']}
        backward = {'G', *(u for u, vs in graph.items() if 'G' in vs)}
        self.assertEqual(forward, {'S', 'A', 'B'})
        self.assertEqual(backward, {'G', 'C', 'D'})
        self.assertFalse(forward & backward)
        self.assertEqual(set(data['positions']), forward | backward)
        self.assertEqual(self.bi['bidirectional_bfs'](graph, 'S', 'G'), ['S', 'A', 'C', 'G'])
        self.assertIsNone(self.bi['bidirectional_bfs'](graph, 'G', 'S'))
        self.assertEqual(self.bi['bidirectional_bfs']({'S': [None], None: ['G']}, 'S', 'G'), ['S', None, 'G'])

    def check_ida(self, graph, n, goal, h):
        exact = distances(graph, n)[0][goal]
        answer = self.ida['ida_star'](graph, 0, goal, h)
        self.assertTrue(all(a < b for a, b in zip(answer['thresholds'], answer['thresholds'][1:])))
        if exact == float('inf'):
            self.assertEqual(answer['status'], 'failure')
        else:
            self.assertEqual(answer['status'], 'found')
            self.assertEqual(answer['cost'], exact)
            self.assertTrue(all(bound <= exact for bound in answer['thresholds']))
            path = answer['path']
            self.assertEqual((path[0], path[-1]), (0, goal))
            self.assertEqual(len(path), len(set(path)))
            self.assertEqual(sum(dict(graph[u])[v] for u, v in zip(path, path[1:])), exact)

    def test_exhaustive_three_vertex_positive_weight_graphs(self):
        edges = [(u, v) for u in range(3) for v in range(3) if u != v]
        for weights in product([0, 1, 3], repeat=6):
            graph = {u: [(u, 1)] for u in range(3)}
            for (u, v), cost in zip(edges, weights):
                if cost: graph[u].append((v, cost))
            all_distances = distances(graph, 3)
            for goal in range(3):
                h = {u: int(all_distances[u][goal]) if u % 2 == 0 and all_distances[u][goal] < float('inf') else 0 for u in range(3)}
                self.check_ida(graph, 3, goal, {})
                self.check_ida(graph, 3, goal, h)

    def test_random_graphs_with_independently_bounded_heuristics(self):
        rng = random.Random(7319)
        for _ in range(40):
            graph = {u: [(v, rng.randint(1, 7)) for v in range(6) if u != v and rng.random() < .35] for u in range(6)}
            exact = distances(graph, 6)
            h = {u: rng.randint(0, int(exact[u][5])) if exact[u][5] < float('inf') else 0 for u in range(6)}
            self.check_ida(graph, 6, 5, h)

    def test_goal_bound_threshold_jumps_and_budget(self):
        graph = {'S': [('A', 3), ('B', 1)], 'B': [('A', 1)], 'A': [('G', 2)]}
        run = self.ida['ida_star']
        result = run(graph, 'S', 'G', {'S': 2, 'A': 1, 'B': 1})
        self.assertEqual(result['thresholds'], [2, 3, 4])
        self.assertEqual(result['cost'], 4)
        self.assertEqual(run(graph, 'S', 'G', {'S': 4, 'B': 3})['cost'], 4)
        self.assertEqual(run({'S': [('G', 7)]}, 'S', 'G')['thresholds'], [0, 7])
        self.assertEqual(run({'S': [('G', 7)]}, 'S', 'G', max_passes=1)['status'], 'limit')
        bad_h_graph = {'S': [('A', 3), ('B', 2)], 'A': [('G', 3)], 'B': [('G', 2)]}
        self.assertEqual(run(bad_h_graph, 'S', 'G', {'B': 10})['cost'], 6)
        self.assertEqual(run(bad_h_graph, 'S', 'G')['cost'], 4)

    def test_invalid_weights_heuristics_and_pass_counts(self):
        run = self.ida['ida_star']
        for weight in [0, -1, True, 1.5]:
            with self.assertRaises(ValueError): run({'S': [('G', weight)]}, 'S', 'G')
        for h in [{'G': 1}, {'S': -1}, {'S': True}, {'A': 1.5}]:
            with self.assertRaises(ValueError): run({'S': [('A', 1)], 'A': [('G', 1)]}, 'S', 'G', h)
        for passes in [0, -1, False, 1.5]:
            with self.assertRaises(ValueError): run({}, 'S', 'G', max_passes=passes)


if __name__ == '__main__':
    unittest.main()
