import contextlib
import copy
import io
import itertools
from pathlib import Path
import random
import re
import runpy
import unittest

ARTICLES=Path(__file__).resolve().parents[1]/'src/content/articles'
def authored():
    texts=[(ARTICLES/lang/'planning-graphs.mdx').read_text() for lang in ('en','zh')]
    codes=[re.search(r'```python\n(.*?)\n```',text,re.S)[1] for text in texts]
    assert codes[0]==codes[1]
    ns={'__name__':'article_example'}
    exec(codes[0],ns)
    return ns

M = authored()
pg, query = M['planning_graph'], M['goal_test']


def concrete_step(states, rows):
    # Enumerate real concurrent action sets, using raw rows and state transitions.
    result = set()
    for state in states:
        usable = [r for r in rows if all(p in state for p in r[1])]
        for mask in range(1 << len(usable)):
            chosen = [r for i, r in enumerate(usable) if mask >> i & 1]
            invalid = any(any(x in b[1] or x in b[2] for x in a[3])
                          or any(x in a[1] or x in a[2] for x in b[3])
                          for a, b in itertools.combinations(chosen, 2))
            if invalid:
                continue
            removed = {x for r in chosen for x in r[3]}
            added = {x for r in chosen for x in r[2]}
            result.add(frozenset(x for x in state if x not in removed) | added)
    return result


def projection(states):
    facts = frozenset(x for s in states for x in s)
    mutex = frozenset(frozenset((p, q)) for p, q in itertools.combinations(facts, 2)
                      if not any(p in s and q in s for s in states))
    return facts, mutex


class PlanningGraphTests(unittest.TestCase):
    def test_01_resource_counterexample(self):
        rows = M['resource_example']()
        g = pg(['token1', 'token2'], rows)
        self.assertEqual([(len(p), len(m)) for p, m in zip(g['facts'], g['fact_mutex'])],
                         [(2, 0), (5, 0), (5, 0)])
        self.assertEqual(query(g, ['A', 'B', 'C']), {'status': 'not-ruled-out', 'first_layer': 1})
        states = {frozenset(('token1', 'token2'))}
        while True:
            nxt = concrete_step(states, rows)
            if nxt == states:
                break
            states = nxt
        self.assertEqual(len(states), 13)
        self.assertFalse(any({'A', 'B', 'C'} <= s for s in states))
        self.assertTrue(all(any(set(t) <= s for s in states)
                            for t in itertools.combinations(('A', 'B', 'C'), 2)))
        self.assertTrue(all(len(s & {'A', 'B', 'C'}) + len(s & {'token1', 'token2'}) <= 2
                            for s in states))

    def test_02_mutex_change_after_fact_stability(self):
        g = pg(['closed'], M['envelope_example']())
        self.assertEqual([len(x) for x in g['facts']], [1, 2, 2, 3, 3])
        self.assertEqual([len(x) for x in g['fact_mutex']], [0, 1, 0, 0, 0])
        self.assertNotIn(('act', 'file'), g['actions'][1])
        self.assertIn(('act', 'file'), g['actions'][2])
        self.assertEqual(query(g, ['filed'])['first_layer'], 3)
        self.assertEqual(query(pg(['closed'], M['envelope_example'](), 2), ['filed'])['status'],
                         'ruled-out-through-horizon')

    def test_03_all_two_atom_models(self):
        atoms = ('p', 'q')
        choices = []
        for pre_mask in range(4):
            for effects in itertools.product(range(3), repeat=2):
                choices.append(([p for i, p in enumerate(atoms) if pre_mask >> i & 1],
                                [p for p, e in zip(atoms, effects) if e == 1],
                                [p for p, e in zip(atoms, effects) if e == 2]))
        models = 0
        for size in (0, 1, 2):
            for specs in itertools.combinations(choices, size):
                rows = [(str(i), *spec) for i, spec in enumerate(specs)]
                for initial_mask in range(4):
                    initial = [p for i, p in enumerate(atoms) if initial_mask >> i & 1]
                    g = pg(initial, rows, 4)
                    states = {frozenset(initial)}
                    for depth, (p, pm) in enumerate(zip(g['facts'], g['fact_mutex'])):
                        self.assertEqual((p, pm), projection(states))
                        states = concrete_step(states, rows)
                    models += 1
        self.assertEqual(models, 2668)

    def test_04_larger_graph_soundness(self):
        rng = random.Random(701)
        atoms = tuple('abcd')
        for _ in range(60):
            initial = [p for p in atoms if rng.randrange(2)]
            rows = []
            for i in range(4):
                pre = [p for p in atoms if rng.randrange(3) == 0]
                effects = [rng.randrange(3) for p in atoms]
                rows.append((str(i), pre, [p for p, e in zip(atoms, effects) if e == 1],
                             [p for p, e in zip(atoms, effects) if e == 2]))
            g = pg(initial, rows, 4)
            states = {frozenset(initial)}
            for p, pm in zip(g['facts'], g['fact_mutex']):
                actual, actual_mutex = projection(states)
                self.assertTrue(actual <= p)
                self.assertTrue(all(not (set(pair) <= s) for pair in pm for s in states))
                states = concrete_step(states, rows)

    def test_05_delete_persistence_and_same_supporter(self):
        g = pg(['p'], [('both', ['p'], ['q', 'r'], ['p'])], 1)
        self.assertIn(frozenset(('p', 'q')), g['fact_mutex'][1])
        self.assertNotIn(frozenset(('q', 'r')), g['fact_mutex'][1])
        self.assertIn(frozenset((('act', 'both'), ('keep', 'p'))), g['action_mutex'][0])
        relaxed = pg(['p'], [('both', ['p'], ['q', 'r'], [])], 1)
        self.assertFalse(relaxed['fact_mutex'][1])
        g = pg(['p'], [('p', ['p'], ['q'], [])])
        self.assertIn(('act', 'p'), g['actions'][0])
        self.assertIn(('keep', 'p'), g['actions'][0])

    def test_06_competing_needs(self):
        rows = [('swap', ['p'], ['q'], ['p']),
                ('left', ['p'], ['x'], []), ('right', ['q'], ['y'], [])]
        g = pg(['p'], rows, 2)
        self.assertIn(frozenset((('act', 'left'), ('act', 'right'))), g['action_mutex'][1])
        self.assertIn(frozenset(('p', 'q')), g['fact_mutex'][1])

    def test_07_empty_horizon_and_reproducibility(self):
        self.assertEqual(pg([], [])['stop'], 'level-off')
        self.assertEqual(len(pg([], [])['actions']), 1)
        self.assertEqual(query(pg([], [], 0), [])['status'], 'empty-plan')
        self.assertEqual(query(pg([], [], 0), ['missing'])['status'], 'ruled-out-through-horizon')
        self.assertEqual(query(pg([], []), ['missing'])['status'], 'unreachable')
        initial, rows = ['p', 'p'], [('a', ['p', 'p'], ['q', 'q'], [])]
        saved = copy.deepcopy((initial, rows))
        self.assertEqual(pg(initial, rows), pg(initial, rows))
        self.assertEqual((initial, rows), saved)
        g = pg(['p'], [('loop', ['q'], ['q'], [])])
        self.assertEqual(query(g, ['q'])['status'], 'unreachable')

    def test_08_input_contract(self):
        bad = [('p', [], None), ([], 'bad', None), ([], [], True), ([], [], -1),
               ([], [('x', [], ['p'], ['p'])], None),
               ([], [('x', [], [], []), ('x', [], [], [])], None),
               ([], [('', [], [], [])], None), ([False], [], None),
               ([], [('x', [''], [], [])], None), ([], [('x', [], [])], None)]
        for initial, rows, limit in bad:
            with self.assertRaises(ValueError):
                pg(initial, rows, limit)
        with self.assertRaises(ValueError):
            query(pg([], []), 'p')

if __name__ == '__main__':
    unittest.main()
