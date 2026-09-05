"""Alpha-beta checks against an exhaustive bottom-up oracle, runnable as drafts."""
from itertools import product
from math import inf
from pathlib import Path
import contextlib
import io
import random
import re
import unittest


def example(topic):
    folder = Path(__file__).resolve().parent
    draft = folder / 'en.mdx'
    if not draft.exists():
        from test_sample_articles import example as published_example
        return published_example(topic)
    text = draft.read_text()
    namespace = {}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(re.search(r'```python\n([\s\S]*?)```', text)[1], namespace)
    return namespace


def binary_tree(leaves):
    layer = list(leaves)
    while len(layer) > 1:
        layer = [tuple(layer[i:i+2]) for i in range(0, len(layer), 2)]
    return layer[0]


def exhaustive(tree, depth, maximizing, evaluate):
    # Explicit frontier followed by a bottom-up sweep: no alpha/beta recursion.
    nodes = {(): (tree, depth, maximizing)}
    values = {}
    stack = [()]
    while stack:
        path = stack.pop()
        node, remaining, is_max = nodes[path]
        if type(node) is int:
            values[path] = node
        elif remaining == 0:
            values[path] = evaluate(node, is_max)
        else:
            for i, child in enumerate(node):
                address = path + (i,)
                nodes[address] = child, remaining-1, not is_max
                stack.append(address)
    for path in sorted(nodes, key=len, reverse=True):
        if path in values:
            continue
        node, _, is_max = nodes[path]
        scores = [values[path+(i,)] for i in range(len(node))]
        values[path] = max(scores) if is_max else min(scores)
    if type(tree) is int or depth == 0:
        move = None
    else:
        move = next(i for i in range(len(tree)) if values[(i,)] == values[()])
    return values[()], move


class AlphaBetaChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = example('alpha-beta')

    def test_all_6561_binary_trees_full_values_actions_and_window_bounds(self):
        run = self.m['alpha_beta']
        windows = [(-inf, inf), (-2, -1), (-1, 0), (0, 1), (1, 2)]
        for leaves in product((-1, 0, 1), repeat=8):
            tree = binary_tree(leaves)
            for is_max in (True, False):
                true, action = exhaustive(tree, 3, is_max, None)
                for a, b in windows:
                    result = run(tree, 3, maximizing=is_max, alpha=a, beta=b)
                    value = result['value']
                    if result['bound'] == 'upper':
                        self.assertLessEqual(true, value)
                        self.assertLessEqual(value, a)
                    elif result['bound'] == 'lower':
                        self.assertGreaterEqual(true, value)
                        self.assertGreaterEqual(value, b)
                    else:
                        self.assertEqual(value, true)
                        self.assertEqual(result['move'], action)
                    self.assertLessEqual(result['evaluations'], 8)
                    if (a, b) == (-inf, inf):
                        self.assertEqual(result['bound'], 'exact')

    def test_example_tie_bound_and_move_order_counts(self):
        run, tree = self.m['alpha_beta'], self.m['TREE']
        self.assertEqual(run(tree, 2), {'value': 5, 'bound': 'exact', 'move': 0,
                                      'evaluations': 5, 'cutoffs': 2})
        self.assertEqual(run((tree[1], tree[2], tree[0]), 2),
                         {'value': 5, 'bound': 'exact', 'move': 2,
                          'evaluations': 9, 'cutoffs': 0})
        self.assertEqual(run(tree[1], 1, maximizing=False, alpha=5),
                         {'value': 5, 'bound': 'upper', 'move': 0,
                          'evaluations': 1, 'cutoffs': 1})
        self.assertEqual(exhaustive(tree[1], 1, False, None)[0], -9)
        # Changing the root's selected move on equal returned values is wrong.
        returned_child_values = [run(child, 1, maximizing=False, alpha=5)['value']
                                 for child in tree]
        erroneous_move = max(i for i, value in enumerate(returned_child_values) if value == 5)
        self.assertEqual(erroneous_move, 1)
        self.assertLess(exhaustive(tree[erroneous_move], 1, False, None)[0], 5)

    def test_depth_cutoffs_and_terminal_priority_against_ragged_oracle(self):
        run = self.m['alpha_beta']
        rng = random.Random(1975)
        def generate(depth):
            if depth == 0 or rng.random() < .25:
                return rng.randrange(-10, 11)
            return tuple(generate(depth-1) for _ in range(rng.randrange(1, 4)))
        estimate = lambda node, is_max: len(node) * (1 if is_max else -1)
        for _ in range(120):
            tree = generate(4)
            for depth, is_max in product(range(5), (True, False)):
                true, move = exhaustive(tree, depth, is_max, estimate)
                result = run(tree, depth, maximizing=is_max, evaluate=estimate)
                self.assertEqual((result['value'], result['move'], result['bound']),
                                 (true, move, 'exact'))
        def forbidden(node, is_max):
            raise AssertionError('terminal utility must take precedence')
        self.assertEqual(run(7, 0, evaluate=forbidden)['value'], 7)
        tree = self.m['TREE']
        estimates = {tree[0]: 0, tree[1]: 9, tree[2]: 1}
        shallow = run(tree, 1, evaluate=lambda node, is_max: estimates[node])
        self.assertEqual((shallow['value'], shallow['move']), (9, 1))
        self.assertEqual(exhaustive(tree[1], 1, False, None)[0], -9)

    def test_uniform_perfect_order_leaf_formula(self):
        run = self.m['alpha_beta']
        def zero_tree(branching, depth):
            if depth == 0:
                return 0
            return tuple(zero_tree(branching, depth-1) for _ in range(branching))
        for b, d in product((2, 3, 4), range(1, 6)):
            result = run(zero_tree(b, d), d)
            self.assertEqual(result['evaluations'], b**((d+1)//2) + b**(d//2) - 1)
            self.assertEqual(result['value'], 0)
            self.assertEqual(result['move'], 0)

    def test_minimax_duality_and_nonclipped_fail_soft_values(self):
        run = self.m['alpha_beta']
        tree = self.m['TREE']
        def negate(node):
            return -node if type(node) is int else tuple(map(negate, node))
        original = run(tree, 2)
        dual = run(negate(tree), 2, maximizing=False)
        self.assertEqual(dual['value'], -original['value'])
        self.assertEqual(dual['move'], original['move'])
        self.assertEqual(dual['evaluations'], original['evaluations'])
        high = run((8, 12), 1, beta=5)
        self.assertEqual((high['value'], high['bound']), (8, 'lower'))
        self.assertEqual(exhaustive((8, 12), 1, True, None)[0], 12)
        low = run((-8, -12), 1, maximizing=False, alpha=-5)
        self.assertEqual((low['value'], low['bound']), (-8, 'upper'))
        self.assertEqual(exhaustive((-8, -12), 1, False, None)[0], -12)

    def test_input_contract_and_conservative_bound_labels(self):
        run = self.m['alpha_beta']
        for tree in (True, 1.0, (), [], (False,)):
            with self.assertRaises(ValueError):
                run(tree, 1)
        for depth in (-1, True, .5, '2'):
            with self.assertRaises(ValueError):
                run(0, depth)
        for a, b in ((0, 0), (1, -1), (float('nan'), 2), (0, True), (inf, inf)):
            with self.assertRaises(ValueError):
                run(0, 0, alpha=a, beta=b)
        with self.assertRaises(ValueError):
            run(0, 0, maximizing=1)
        with self.assertRaises(ValueError):
            run((0, 1), 0)
        for bad in (False, 1.0, inf):
            with self.assertRaises(ValueError):
                run((0, 1), 0, evaluate=lambda node, is_max: bad)
        with self.assertRaises(ValueError):
            run(0, 0, evaluate=1)
        # A true terminal still receives a conservative window-based label.
        self.assertEqual(run(5, 0, alpha=5)['bound'], 'upper')
        self.assertEqual(run(5, 0, beta=5)['bound'], 'lower')

    def test_bilingual_blocks_and_anchors(self):
        folder = Path(__file__).resolve().parent
        if (folder/'en.mdx').exists():
            paths = [folder/'en.mdx', folder/'zh.mdx']
        else:
            paths = [folder.parent/'src/content/articles'/locale/'alpha-beta.mdx'
                     for locale in ('en', 'zh')]
        texts = [p.read_text() for p in paths]
        for pattern in (r'```python\n([\s\S]*?)```', r'\$\$([\s\S]*?)\$\$'):
            self.assertEqual(re.findall(pattern, texts[0]), re.findall(pattern, texts[1]))
        for text in texts:
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"', text),
                             ['intuition', 'theory', 'implementation', 'limitations', 'exercises', 'research'])


if __name__ == '__main__':
    unittest.main()
