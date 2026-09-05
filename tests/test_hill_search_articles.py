"""Independent board enumeration and local-optimum certificates for hill climbing."""
from collections import Counter
from itertools import product
from pathlib import Path
import random
import re
import unittest

from test_sample_articles import example


def line_pair_count(board):
    """Count shared rows/diagonals, without pairwise attack comparisons."""
    families = (
        Counter(board),
        Counter(row - col for col, row in enumerate(board)),
        Counter(row + col for col, row in enumerate(board)),
    )
    return sum(size * (size - 1) // 2
               for family in families for size in family.values())


class HillSearchChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.module = example('hill-climbing')
        cls.boards = tuple(product(range(4), repeat=4))
        cls.cost = {board: line_pair_count(board) for board in cls.boards}
        # Build adjacency from all assignments and Hamming distance, independently
        # of the article's tuple-splice successor generator.
        cls.neighbors = {
            board: [other for other in cls.boards
                    if sum(a != b for a, b in zip(board, other)) == 1]
            for board in cls.boards
        }

    def independent_descent(self, start, budget):
        board = start
        trace = [self.cost[board]]
        if self.cost[board] == 0:
            return 'solved', board, trace
        for _ in range(budget):
            # Sort independently by cost, changed column, and destination row.
            def rank(other):
                col = next(i for i in range(4) if board[i] != other[i])
                return self.cost[other], col, other[col]
            best = min(self.neighbors[board], key=rank)
            if self.cost[best] >= self.cost[board]:
                return 'local', board, trace
            board = best
            trace.append(self.cost[board])
            if self.cost[board] == 0:
                return 'solved', board, trace
        return 'limit', board, trace

    def test_scores_against_row_and_diagonal_occupancy_counts(self):
        score = self.module['conflicts']
        for n in range(1, 6):
            for board in product(range(n), repeat=n):
                self.assertEqual(score(board), line_pair_count(board), board)
        rng = random.Random(260905)
        for n in (8, 12):
            for _ in range(100):
                board = tuple(rng.randrange(n) for _ in range(n))
                self.assertEqual(score(board), line_pair_count(board), board)

    def test_all_256_starts_against_independent_neighborhood_graph(self):
        run = self.module['hill_climb']
        outcomes = Counter()
        basins = Counter()
        nonzero = Counter()
        for start in self.boards:
            for budget in range(8):
                self.assertEqual(run(start, budget),
                                 self.independent_descent(start, budget),
                                 (start, budget))
            status, final, trace = run(start)
            outcomes[status] += 1
            self.assertTrue(all(b < a for a, b in zip(trace, trace[1:])))
            self.assertLessEqual(len(trace)-1, self.cost[start])
            self.assertEqual(trace[-1], self.cost[final])
            if status == 'solved':
                self.assertEqual(self.cost[final], 0)
                basins[final] += 1
            else:
                self.assertEqual(status, 'local')
                self.assertTrue(all(self.cost[final] <= self.cost[neighbor]
                                    for neighbor in self.neighbors[final]))
                nonzero[self.cost[final]] += 1
        self.assertEqual(outcomes, {'solved': 101, 'local': 155})
        self.assertEqual(basins, {(1, 3, 0, 2): 52, (2, 0, 3, 1): 49})
        self.assertEqual(nonzero, {1: 137, 2: 18})
        self.assertEqual({b for b in self.boards if self.cost[b] == 0},
                         {(1, 3, 0, 2), (2, 0, 3, 1)})

    def test_plateau_escape_and_larger_local_certificate(self):
        run = self.module['hill_climb']
        path = [(0, 1, 3, 2), (0, 3, 3, 2), (0, 3, 0, 2), (1, 3, 0, 2)]
        self.assertEqual([self.cost[b] for b in path], [2, 2, 1, 0])
        self.assertTrue(all(b in self.neighbors[a] for a, b in zip(path, path[1:])))
        self.assertEqual(run(path[0]), ('local', path[0], [2]))
        status, board, trace = run((0,)*8)
        self.assertEqual((status, trace), ('local', [28, 21, 15, 10, 6, 3, 1]))
        for col in range(8):
            for row in range(8):
                candidate = list(board)
                candidate[col] = row
                self.assertGreaterEqual(line_pair_count(candidate), 1)
        self.assertEqual(run((0, 4, 7, 5, 2, 6, 1, 3), 0),
                         ('solved', (0, 4, 7, 5, 2, 6, 1, 3), [0]))

    def test_incremental_conflict_exercise_for_every_small_board_move(self):
        for board in self.boards:
            for col in range(4):
                # Remove one queen and directly enumerate the three line counts.
                other = [(j, v) for j, v in enumerate(board) if j != col]
                def involving(row):
                    return (sum(v == row for _, v in other)
                            + sum(v-j == row-col for j, v in other)
                            + sum(v+j == row+col for j, v in other))
                for row in range(4):
                    candidate = list(board)
                    candidate[col] = row
                    updated = self.cost[board] - involving(board[col]) + involving(row)
                    self.assertEqual(updated, line_pair_count(candidate))

    def test_restart_claim_by_counting_independent_pairs_of_starts(self):
        solved = {start for start in self.boards
                  if self.independent_descent(start, 100)[0] == 'solved'}
        success_pairs = sum(a in solved or b in solved
                            for a, b in product(self.boards, repeat=2))
        self.assertEqual(success_pairs, 256**2 - 155**2)
        self.assertAlmostEqual(1-(155/256)**5, 0.918631058903884)
        # Repeating the same start does not create independent trials.
        repeated_start_successes = sum(a in solved or a in solved for a in self.boards)
        self.assertEqual(repeated_start_successes, 101)

    def test_validation_budget_boundary_and_input_preservation(self):
        run = self.module['hill_climb']
        for bad in [(), (4, 0, 0, 0), (-1, 0, 0, 0), (True,), (0.0,), ('0',)]:
            with self.assertRaises(ValueError):
                run(bad)
        for bad in [-1, True, 1.5, '2']:
            with self.assertRaises(ValueError):
                run((0,), bad)
        start = [0, 0, 0, 0]
        self.assertEqual(run(start, 0), ('limit', (0, 0, 0, 0), [6]))
        self.assertEqual(run(start, 1), ('limit', (0, 3, 0, 0), [6, 3]))
        self.assertEqual(start, [0, 0, 0, 0])
        self.assertEqual(run(iter(start)), run(start))
        self.assertEqual(run((0,), 0), ('solved', (0,), [0]))

    def test_bilingual_code_equations_and_section_anchors_match(self):
        root = Path(__file__).resolve().parents[1]
        bodies = [(root / 'src/content/articles' / locale / 'hill-climbing.mdx').read_text()
                  for locale in ('en', 'zh')]
        for pattern in (r'```python\n([\s\S]*?)```', r'\$\$([\s\S]*?)\$\$'):
            self.assertEqual(re.findall(pattern, bodies[0]), re.findall(pattern, bodies[1]))
        expected = ['intuition', 'theory', 'implementation', 'limitations', 'exercises', 'research']
        for text in bodies:
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"', text), expected)


if __name__ == '__main__':
    unittest.main()
