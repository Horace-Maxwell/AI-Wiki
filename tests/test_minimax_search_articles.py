"""Independent bitmask state graph and retrograde values for the minimax article."""
from collections import Counter
from itertools import product
from pathlib import Path
import json
import re
import unittest
from test_sample_articles import example

ROOT = Path(__file__).resolve().parents[1]
MASKS = [sum(1 << (3*r+c) for r, c in squares) for squares in
         [[(r, c) for c in range(3)] for r in range(3)]
         + [[(r, c) for r in range(3)] for c in range(3)]
         + [[(r, r) for r in range(3)], [(r, 2-r) for r in range(3)]]]


def terminal(state):
    x, o = state
    if any(x & mask == mask for mask in MASKS): return 1
    if any(o & mask == mask for mask in MASKS): return -1
    return 0 if x | o == 511 else None


def as_board(state):
    x, o = state
    return ''.join('X' if x & 1 << i else 'O' if o & 1 << i else '.' for i in range(9))


def reference_graph():
    # Expand only nonterminal states. No article functions or count-based validator.
    frontier, graph = [(0, 0, True)], {}
    while frontier:
        x, o, x_turn = frontier.pop()
        state = x, o
        if state in graph: continue
        children = []
        if terminal(state) is None:
            for i in range(9):
                if (x | o) & (1 << i): continue
                child = (x | 1 << i, o) if x_turn else (x, o | 1 << i)
                children.append((i, child))
                frontier.append((*child, not x_turn))
        graph[state] = x_turn, children
    # Acyclic retrograde sweep: every child has one more occupied square.
    values, moves = {}, {}
    for state in sorted(graph, key=lambda s: (s[0] | s[1]).bit_count(), reverse=True):
        x_turn, children = graph[state]
        if not children:
            values[state], moves[state] = terminal(state), None
        else:
            scores = [values[child] for _, child in children]
            values[state] = max(scores) if x_turn else min(scores)
            moves[state] = min(i for i, child in children if values[child] == values[state])
    return graph, values, moves


class MinimaxSearchArticleChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns = example('minimax')
        cls.graph, cls.values, cls.moves = reference_graph()
        cls.states = {as_board(state): state for state in cls.graph}

    def test_validation_exactly_matches_reachability_over_all_ternary_boards(self):
        accepted = set()
        for marks in product('.XO', repeat=9):
            board = ''.join(marks)
            try: self.ns['validate'](board)
            except ValueError: continue
            accepted.add(board)
        self.assertEqual(accepted, set(self.states))
        self.assertEqual(len(accepted), 5478)

    def test_all_values_and_first_best_actions_against_retrograde(self):
        for board, state in self.states.items():
            self.assertEqual(self.ns['solve'](board), (self.values[state], self.moves[state]))
            self.assertEqual(self.ns['outcome'](board), terminal(state))
            if self.moves[state] is not None:
                target = dict(self.graph[state][1])[self.moves[state]]
                self.assertEqual(self.ns['play'](board, self.moves[state]), as_board(target))

    def test_counts_cache_and_deterministic_self_play(self):
        self.assertEqual(Counter(terminal(s) for s in self.graph), {None: 4520, 1: 626, -1: 316, 0: 16})
        self.assertEqual(Counter(self.values.values()), {1: 2936, -1: 1474, 0: 1068})
        self.ns['_minimax'].cache_clear()
        self.assertEqual(self.ns['solve']('.........'), (0, 0))
        self.assertEqual(self.ns['_minimax'].cache_info().currsize, 5478)
        board, moves = '.........', []
        while self.ns['outcome'](board) is None:
            move = self.ns['solve'](board)[1]
            moves.append(move)
            board = self.ns['play'](board, move)
        self.assertEqual(moves, [0, 4, 1, 2, 6, 3, 5, 7, 8])
        self.assertEqual((board, self.ns['solve'](board)), ('XXOOOXXOX', (0, None)))

    def test_optimal_fixed_side_cannot_lose_against_any_legal_responses(self):
        for fixed_x in (True, False):
            pending, seen, outcomes = [(0, 0)], set(), set()
            while pending:
                state = pending.pop()
                if state in seen: continue
                seen.add(state)
                turn, children = self.graph[state]
                if not children:
                    outcomes.add(terminal(state))
                elif turn == fixed_x:
                    move = self.ns['solve'](as_board(state))[1]
                    pending.append(dict(children)[move])
                else:
                    pending.extend(child for _, child in children)
            self.assertIn(0, outcomes)
            self.assertNotIn(-1 if fixed_x else 1, outcomes)

    def test_rotations_reflections_preserve_values_but_need_not_preserve_tie_action(self):
        transforms = []
        for reflect in (False, True):
            for turns in range(4):
                mapping = []
                for index in range(9):
                    r, c = divmod(index, 3)
                    if reflect: c = 2-c
                    for _ in range(turns): r, c = c, 2-r
                    mapping.append(3*r+c)
                transforms.append(mapping)
        for board, state in self.states.items():
            for mapping in transforms:
                reflected = ['.']*9
                for old, new in enumerate(mapping): reflected[new] = board[old]
                self.assertEqual(self.ns['solve'](''.join(reflected))[0], self.values[state])
        # Empty board remains identical on rotation; the first-index tie rule stays at 0.
        self.assertEqual(self.ns['solve']('.........')[1], 0)
        self.assertNotEqual(transforms[1][0], 0)

    def test_illustration_all_candidates_against_independent_values(self):
        data = json.loads((ROOT/'src/data/minimax-illustration.json').read_text())
        for position in data['positions']:
            state = self.states[position['board']]
            turn, children = self.graph[state]
            self.assertEqual(position['player'], 'X' if turn else 'O')
            scores = [None]*9
            for move, child in children: scores[move] = self.values[child]
            self.assertEqual(position['values'], scores)
            self.assertEqual(position['move'], self.moves[state])

    def test_public_input_and_terminal_move_boundaries(self):
        for bad in [None, True, 42, [], ['.']*9, '', '..........', '.........x', 'abcdefghi',
                    'O........', 'XX.......', 'XXXOOO...', 'XXXOO.O..', 'OOOXX.X.X']:
            with self.assertRaises(ValueError): self.ns['solve'](bad)
        for bad in [True, False, 1.0, -1, 9, None, '1']:
            with self.assertRaises(ValueError): self.ns['play']('.........', bad)
        with self.assertRaises(ValueError): self.ns['play']('X........', 0)
        with self.assertRaises(ValueError): self.ns['play']('XXXOO....', 5)
        self.assertEqual(self.ns['solve']('XXXOO....'), (1, None))
        self.assertEqual(self.ns['solve']('OOOXX.X..'), (-1, None))

    def test_bilingual_code_formulas_and_anchors(self):
        bodies = [(ROOT/f'src/content/articles/{lang}/minimax.mdx').read_text() for lang in ('en', 'zh')]
        for pattern in [r'```python\n([\s\S]*?)```', r'\$\$([\s\S]*?)\$\$', r'<h2 id="([^"]+)"']:
            self.assertEqual(re.findall(pattern, bodies[0]), re.findall(pattern, bodies[1]))
        self.assertEqual(re.findall(r'<h2 id="([^"]+)"', bodies[0]),
                         ['intuition', 'theory', 'implementation', 'limitations', 'exercises', 'research'])


if __name__ == '__main__':
    unittest.main()
