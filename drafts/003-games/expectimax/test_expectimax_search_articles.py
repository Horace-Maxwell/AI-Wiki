"""Exact policy enumeration independent of recursive expectation/MAX backups."""
from fractions import Fraction
from itertools import product
from pathlib import Path
import random
import re
import unittest
from test_sample_articles import example


def policy_value(tree, root, policy, depth, estimate=None):
    # Follow every terminal path under a fixed policy, multiplying its probability.
    total = Fraction(0)
    stack = [(root, Fraction(1), depth)]
    while stack:
        node, mass, left = stack.pop()
        kind, data = tree[node]
        if kind == 'terminal':
            total += mass * data
        elif left == 0:
            total += mass * estimate[node]
        elif kind == 'max':
            stack.append((dict(data)[policy[node, left]], mass, left - 1))
        else:
            for probability, child in data:
                if probability:
                    stack.append((child, mass * probability, left - 1))
    return total


def policy_oracle(tree, root, depth, estimate=None):
    # A shared node can be reached at different remaining depths. Enumerate
    # decisions for each reachable (node, depth), without computing any values.
    pending, visited, names = [(root, depth)], set(), []
    while pending:
        node, left = pending.pop()
        if (node, left) in visited:
            continue
        visited.add((node, left))
        kind, data = tree[node]
        if kind == 'terminal' or left == 0:
            continue
        if kind == 'max':
            names.append((node, left))
            pending.extend((child, left - 1) for _, child in data)
        else:
            pending.extend((child, left - 1) for probability, child in data if probability)
    choices = [[action for action, _ in tree[node][1]] for node, _ in names]
    records = []
    for actions in product(*choices):
        policy = dict(zip(names, actions))
        records.append((policy_value(tree, root, policy, depth, estimate), policy))
    best = max(value for value, _ in records)
    if tree[root][0] != 'max' or depth == 0:
        return best, None
    # Independent global-policy enumeration, then the earliest maximizing root action.
    winners = {policy[root, depth] for value, policy in records if value == best}
    action = next(action for action, _ in tree[root][1] if action in winners)
    return best, action


class ExpectimaxSearchChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns = example('expectimax')

    def test_all_2025_two_lottery_trees_against_policy_enumeration(self):
        run = self.ns['expectimax']
        fractions = [Fraction(i, 4) for i in range(5)]
        cases = 0
        for a, b, c, d in product((-2, 0, 3), repeat=4):
            for p, q in product(fractions, repeat=2):
                tree = {
                    'R': ('max', [('A', 'A'), ('B', 'B')]),
                    'A': ('chance', [(p, 'a'), (1-p, 'b')]),
                    'B': ('chance', [(q, 'c'), (1-q, 'd')]),
                    'a': ('terminal', a), 'b': ('terminal', b),
                    'c': ('terminal', c), 'd': ('terminal', d),
                }
                value, action = policy_oracle(tree, 'R', 2)
                result = run(tree, 'R', 2)
                self.assertEqual((result['value'], result['action']), (value, action))
                self.assertFalse(result['used_cutoff'])
                cases += 1
        self.assertEqual(cases, 2025)

    def test_contingent_policies_and_random_nested_decisions(self):
        rng = random.Random(26090521)
        for _ in range(100):
            p = Fraction(rng.randrange(5), 4)
            tree = {'R': ('max', [('safe', 'S'), ('observe', 'C')]),
                    'S': ('terminal', rng.randrange(-3, 10)),
                    'C': ('chance', [(p, 'UP'), (1-p, 'DOWN')])}
            for branch in ('UP', 'DOWN'):
                tree[branch] = ('max', [('left', branch+'L'), ('right', branch+'R')])
                tree[branch+'L'] = ('terminal', rng.randrange(-3, 10))
                tree[branch+'R'] = ('terminal', rng.randrange(-3, 10))
            result = self.ns['expectimax'](tree, 'R', 3)
            self.assertEqual((result['value'], result['action']), policy_oracle(tree, 'R', 3))
        observed = {'C': ('chance', [(Fraction(1, 2), 'UP'), (Fraction(1, 2), 'DOWN')]),
                    'UP': ('max', [('left', 'N'), ('right', 'Z')]),
                    'DOWN': ('max', [('left', 'Z'), ('right', 'N')]),
                    'N': ('terminal', 9), 'Z': ('terminal', 0)}
        self.assertEqual(self.ns['expectimax'](observed, 'C', 2)['value'], 9)
        self.assertEqual(policy_value(observed, 'C', {('UP', 1): 'left', ('DOWN', 1): 'left'}, 2), Fraction(9, 2))

    def test_shared_max_node_requires_decisions_by_remaining_depth(self):
        tree = {
            'R': ('chance', [(Fraction(1, 2), 'X'), (Fraction(1, 2), 'D')]),
            'D': ('chance', [(1, 'X')]),
            'X': ('max', [('risky', 'C'), ('safe', 'S')]),
            'C': ('chance', [(1, 'N')]),
            'S': ('terminal', 4), 'N': ('terminal', 9),
        }
        estimates = {'C': 0}
        run = self.ns['expectimax']
        self.assertEqual(run(tree, 'X', 2, estimates)['action'], 'risky')
        self.assertEqual(run(tree, 'X', 1, estimates)['action'], 'safe')
        self.assertEqual(policy_oracle(tree, 'R', 3, estimates), (Fraction(13, 2), None))
        self.assertEqual(run(tree, 'R', 3, estimates),
                         {'value': Fraction(13, 2), 'action': None, 'used_cutoff': True})
        # A stationary node-only policy incorrectly couples these choices.
        coupled = [policy_value(tree, 'R', {('X', 2): action, ('X', 1): action}, 3, estimates)
                   for action in ('risky', 'safe')]
        self.assertEqual(coupled, [Fraction(9, 2), Fraction(4)])
        self.assertLess(max(coupled), Fraction(13, 2))
        for numerator in range(5):
            p = Fraction(numerator, 4)
            tree['R'] = ('chance', [(p, 'X'), (1-p, 'D')])
            wanted = p*9 + (1-p)*4
            self.assertEqual(policy_oracle(tree, 'R', 3, estimates), (wanted, None))
            self.assertEqual(run(tree, 'R', 3, estimates)['value'], wanted)

    def test_depth_boundaries_and_conservative_cutoff_flag(self):
        run, tree = self.ns['expectimax'], self.ns['tree']
        for depth, estimates in [(0, {'root': 8}), (1, {'coin': 0}), (2, {})]:
            result = run(tree, 'root', depth, estimates)
            self.assertEqual((result['value'], result['action']), policy_oracle(tree, 'root', depth, estimates))
            self.assertEqual(result['used_cutoff'], depth < 2)
        self.assertEqual(run(tree, 'four', 0, {'four': 999}),
                         {'value': Fraction(4), 'action': None, 'used_cutoff': False})
        self.assertEqual(run(tree, 'root', 1, {'coin': -100})['used_cutoff'], True)
        # Chance and action edges both consume one depth unit.
        self.assertEqual(run(tree, 'coin', 1)['value'], Fraction(9, 2))
        self.assertEqual(run(tree, 'coin', 0, {'coin': -1})['value'], -1)

    def test_affine_invariance_and_nonlinear_risk_reversal(self):
        run, tree = self.ns['expectimax'], self.ns['tree']
        base = run(tree, 'root', 2)
        self.assertEqual((base['value'], base['action']), (Fraction(9, 2), 'draw'))
        for scale, offset in product((Fraction(1, 3), Fraction(2), Fraction(5, 2)), (-7, 0, 9)):
            changed = {node: (kind, scale*data+offset) if kind == 'terminal' else (kind, data)
                       for node, (kind, data) in tree.items()}
            result = run(changed, 'root', 2)
            self.assertEqual(result['value'], scale*base['value']+offset)
            self.assertEqual(result['action'], base['action'])
            short = run(changed, 'root', 1, {'coin': offset})
            self.assertEqual(short['value'], scale*4+offset)
            self.assertEqual(short['action'], 'safe')
        risk = run(self.ns['risk_averse'], 'root', 2)
        self.assertEqual((risk['value'], risk['action']), (Fraction(2), 'safe'))
        worst_case_draw = min(tree['zero'][1], tree['nine'][1])
        self.assertLess(worst_case_draw, tree['four'][1])

    def test_partial_chance_bounds_do_not_use_a_minimum(self):
        run = self.ns['expectimax']
        def tree(unseen):
            return {'R': ('max', [('safe', 'S'), ('chance', 'C')]),
                    'S': ('terminal', 4), 'Z': ('terminal', 0), 'U': ('terminal', unseen),
                    'C': ('chance', [(Fraction(1, 2), 'Z'), (Fraction(1, 2), 'U')])}
        self.assertEqual(run(tree(0), 'R', 2)['action'], 'safe')
        self.assertEqual(run(tree(12), 'R', 2)['action'], 'chance')
        for unseen in range(9):
            value = 2 + Fraction(1, 4) * unseen
            self.assertTrue(2 <= value <= 4)
            self.assertLess(value, 5)
        self.assertGreater(2 + Fraction(1, 4)*100, 5)

    def test_exact_probability_validation_zero_branches_and_ties(self):
        run = self.ns['expectimax']
        tree = {'C': ('chance', [(0, 'not-supplied'), (1, 'T')]), 'T': ('terminal', -3)}
        self.assertEqual(run(tree, 'C', 1)['value'], -3)
        # Distinct events may lead to the same state with probabilities added.
        tree['C'] = ('chance', [(Fraction(1, 3), 'T'), (Fraction(2, 3), 'T')])
        self.assertEqual(run(tree, 'C', 1)['value'], -3)
        tied = {'R': ('max', [('z', 'T'), ('a', 'T')]), 'T': ('terminal', 1)}
        self.assertEqual(run(tied, 'R', 1)['action'], 'z')
        for probabilities in ((Fraction(1, 3), Fraction(1, 3)), (0, 0), (-1, 2), (.5, .5), (True, 0)):
            bad = {'C': ('chance', [(probabilities[0], 'T'), (probabilities[1], 'T')]), 'T': ('terminal', 0)}
            with self.assertRaises(ValueError):
                run(bad, 'C', 1)
        for value in (True, 0., '1', float('inf')):
            with self.assertRaises(ValueError):
                run({'T': ('terminal', value)}, 'T', 0)
            with self.assertRaises(ValueError):
                run({'R': ('max', [('a', 'T')])}, 'R', 0, {'R': value})
        for depth in (-1, True, 1.5):
            with self.assertRaises(ValueError):
                run({'T': ('terminal', 1)}, 'T', depth)
        for bad in ({'R': ('unknown', 1)}, {'R': ('max', [])},
                    {'R': ('chance', [])}, {'R': ('max', [('a', 'missing')])},
                    {'R': ('max', [('a', 'T'), ('a', 'T')]), 'T': ('terminal', 0)}):
            with self.assertRaises(ValueError):
                run(bad, 'R', 2)
        with self.assertRaises(ValueError):
            run(self.ns['tree'], 'root', 0)

    def test_bilingual_code_equations_and_sections(self):
        # The temporary harness sets DRAFT_ROOT; the published file uses repo paths.
        import os
        drafts = os.environ.get('AIWIKI_EXPECTIMAX_DRAFT_ROOT')
        if drafts:
            paths = [Path(drafts)/(locale+'.mdx') for locale in ('en', 'zh')]
        else:
            root = Path(__file__).resolve().parents[1]
            paths = [root/f'src/content/articles/{locale}/expectimax.mdx' for locale in ('en', 'zh')]
        bodies = [p.read_text() for p in paths]
        for pattern in (r'```python\n([\s\S]*?)```', r'\$\$([\s\S]*?)\$\$'):
            self.assertEqual(re.findall(pattern, bodies[0]), re.findall(pattern, bodies[1]))
        for body in bodies:
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"', body),
                             ['intuition', 'theory', 'implementation', 'limitations', 'exercises', 'research'])


if __name__ == '__main__':
    unittest.main()
