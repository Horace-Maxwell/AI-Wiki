"""Independent graph-distance and exhaustive-tree checks for authored search code."""
from itertools import product
import unittest
from test_sample_articles import example


class DepthSearchChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dfs_module = example('depth-first-search')
        cls.deep_module = example('iterative-deepening')

    def assert_path(self, graph, start, goal, path):
        self.assertEqual((path[0], path[-1]), (start, goal))
        self.assertEqual(len(path), len(set(path)))
        self.assertTrue(all(v in graph.get(u, ()) for u, v in zip(path, path[1:])))

    def test_all_four_vertex_directed_graphs_against_floyd_warshall(self):
        edges = [(a, b) for a in range(4) for b in range(4) if a != b]
        for mask in range(1 << len(edges)):
            graph = {a: [a] for a in range(4)}  # Self-loops must be harmless.
            distance = [[0 if a == b else 99 for b in range(4)] for a in range(4)]
            for bit, (a, b) in enumerate(edges):
                if mask & (1 << bit):
                    graph[a].append(b)
                    distance[a][b] = 1
            for k, a, b in product(range(4), repeat=3):
                distance[a][b] = min(distance[a][b], distance[a][k] + distance[k][b])
            for goal in range(4):
                path = self.dfs_module['dfs'](graph, 0, goal)
                status, shortest, trace = self.deep_module['iterative_deepening'](graph, 0, goal, 3)
                if distance[0][goal] == 99:
                    self.assertIsNone(path)
                    self.assertEqual(status, 'failure')
                    self.assertIsNone(shortest)
                else:
                    self.assert_path(graph, 0, goal, path)
                    self.assertEqual(status, 'found')
                    self.assert_path(graph, 0, goal, shortest)
                    self.assertEqual(len(shortest)-1, distance[0][goal])
                    self.assertEqual(trace[-1][0], distance[0][goal])

    def test_bounded_revisit_and_budget_status(self):
        graph = {'S': ['A', 'X'], 'A': ['X'], 'X': ['G']}
        run = self.deep_module['iterative_deepening']
        self.assertEqual(run(graph, 'S', 'G', 1)[0], 'limit')
        result = run(graph, 'S', 'G', 2)
        self.assertEqual(result[:2], ('found', ['S', 'X', 'G']))
        self.assertEqual(result[2], [(0, 1, 'cutoff'), (1, 3, 'cutoff'), (2, 5, 'found')])
        self.assertEqual(run({'S': ['S']}, 'S', 'G', 0)[0], 'failure')
        self.assertEqual(run({}, 'S', 'S', 0)[:2], ('found', ['S']))

    def test_tree_counts_against_level_population(self):
        for b, depth in [(1, 3), (2, 3), (10, 3), (2, 7)]:
            graph = {}
            layer = [()]
            for _ in range(depth):
                next_layer = []
                for parent in layer:
                    graph[parent] = [parent+(j,) for j in range(b)]
                    next_layer.extend(graph[parent])
                layer = next_layer
            # Last leaf is visited only after every earlier branch in the final pass.
            goal = (b-1,)*depth
            status, path, trace = self.deep_module['iterative_deepening'](graph, (), goal, depth)
            self.assertEqual(status, 'found')
            self.assertEqual([visits for _, visits, _ in trace],
                             [sum(b**i for i in range(limit+1)) for limit in range(depth+1)])
            self.assertEqual(sum(visits for _, visits, _ in trace),
                             sum((depth-i+1)*b**i for i in range(depth+1)))

    def test_explicit_stack_and_adjacency_order(self):
        graph = {i: [i, i+1] for i in range(5000)}
        self.assertEqual(self.dfs_module['dfs'](graph, 0, 5000), list(range(5001)))
        first = {'S': ['A', 'G'], 'A': ['B'], 'B': ['G']}
        self.assertEqual(len(self.dfs_module['dfs'](first, 'S', 'G')), 4)
        first['S'].reverse()
        self.assertEqual(self.dfs_module['dfs'](first, 'S', 'G'), ['S', 'G'])

    def test_depth_boundaries(self):
        for bad in [-1, 201, True, 1.5, '2']:
            for name in ['depth_limited', 'iterative_deepening']:
                with self.assertRaises(ValueError):
                    self.deep_module[name]({}, 'S', 'G', bad)


if __name__ == '__main__':
    unittest.main()
