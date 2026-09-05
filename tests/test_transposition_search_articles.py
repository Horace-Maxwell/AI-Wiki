"""Independent depth-indexed DAG values and transposition bound audits."""
from contextlib import redirect_stdout
from dataclasses import dataclass
from io import StringIO
from itertools import product
from math import inf
from pathlib import Path
import random
import re
import unittest


def article_example():
    from test_sample_articles import example as published
    return published('transposition-tables')


def bottom_up(graph, depth, evaluate):
    # No alpha, beta, cache flags, or recursion. Materialize each exact horizon.
    values = {}
    for left in range(depth+1):
        for node, data in graph.items():
            for is_max in (False, True):
                if type(data) is int:
                    value = data
                elif left == 0:
                    value = evaluate(node, is_max)
                else:
                    children = [values[child, left-1, not is_max] for child in data]
                    value = (max if is_max else min)(children)
                values[node, left, is_max] = value
    return values


class TranspositionChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns = article_example()

    def check_bound(self, value, flag, truth, alpha=None, beta=None):
        if flag == 'exact':
            self.assertEqual(value, truth)
        elif flag == 'lower':
            self.assertLessEqual(value, truth)
            if beta is not None:
                self.assertGreaterEqual(value, beta)
        else:
            self.assertEqual(flag, 'upper')
            self.assertGreaterEqual(value, truth)
            if alpha is not None:
                self.assertLessEqual(value, alpha)

    def test_81_shared_dags_all_depths_players_and_warming_windows(self):
        evaluate = lambda node, is_max: (len(node)*3 % 5 - 2) * (1 if is_max else -1)
        windows = [(-1, 0), (0, 1), (2, 4), (-inf, 0), (0, inf), (-inf, inf)]
        count = 0
        for leaves in product((-2, 0, 3), repeat=4):
            graph = {'R': ('A', 'B'), 'A': ('X', 'Y'), 'B': ('Y', 'X'),
                     'X': ('t0', 't1'), 'Y': ('t2', 't3')}
            graph.update(dict(zip(('t0','t1','t2','t3'), leaves)))
            oracle = bottom_up(graph, 3, evaluate)
            for player in (False, True):
                engine = self.ns['TableSearch'](graph, evaluate)
                for depth in (3, 0, 2, 1, 3):
                    for alpha, beta in windows:
                        result = engine.search('R', depth, player, alpha, beta)
                        self.check_bound(result['value'], result['bound'], oracle['R', depth, player], alpha, beta)
                        for key, entry in engine.table.items():
                            self.check_bound(entry.value, entry.bound, oracle[key])
                        count += 1
                engine.table.clear()
                self.assertEqual(engine.search('R', 3, player)['value'], oracle['R', 3, player])
        self.assertEqual(count, 4860)

    def test_random_ragged_dags_and_different_remaining_depths(self):
        rng = random.Random(26090539)
        for _ in range(100):
            graph = {n: rng.randrange(-9, 10) for n in range(5, 8)}
            for n in reversed(range(5)):
                graph[n] = tuple(rng.sample(range(n+1, 8), rng.randrange(1, min(4, 7-n)+1)))
            evaluate = lambda node, player: (node-2)*(1 if player else -1)
            exact = bottom_up(graph, 5, evaluate)
            engine = self.ns['TableSearch'](graph, evaluate)
            calls = list(product(range(6), (False, True), [(-3, 0), (0, 3), (-inf, inf)]))
            rng.shuffle(calls)
            for depth, player, (a, b) in calls:
                result = engine.search(0, depth, player, a, b)
                self.check_bound(result['value'], result['bound'], exact[0, depth, player], a, b)
                for key, entry in engine.table.items():
                    self.check_bound(entry.value, entry.bound, exact[key])

    def test_counts_and_exact_upper_lower_probe_contracts(self):
        graph = self.ns['graph']; Search = self.ns['TableSearch']
        plain = Search(graph).search('R', 3, use_table=False)
        engine = Search(graph); first = engine.search('R', 3); warm = engine.search('R', 3)
        self.assertEqual((plain['calls'], plain['evaluations']), (12, 6))
        self.assertEqual((first['calls'], first['evaluations'], first['hits'], first['cache_returns']), (10, 4, 1, 1))
        self.assertEqual((warm['calls'], warm['evaluations']), (1, 0))
        upper = Search({'N': ('a', 'b'), 'a': 5, 'b': -9})
        self.assertEqual(upper.search('N', 1, False, alpha=5)['bound'], 'upper')
        hit = upper.search('N', 1, False, alpha=6)
        self.assertEqual((hit['value'], hit['cache_returns'], hit['evaluations']), (5, 1, 0))
        self.assertEqual(upper.search('N', 1, False)['value'], -9)
        lower = Search({'N': ('a', 'b'), 'a': 8, 'b': 12})
        self.assertEqual(lower.search('N', 1, True, beta=5)['bound'], 'lower')
        hit = lower.search('N', 1, True, beta=7)
        self.assertEqual((hit['value'], hit['cache_returns'], hit['evaluations']), (8, 1, 0))
        self.assertEqual(lower.search('N', 1, True)['value'], 12)

    def test_false_exact_label_depth_player_and_changed_context(self):
        Search, Entry = self.ns['TableSearch'], self.ns['Entry']
        graph = {'N': ('a', 'b'), 'a': 5, 'b': -9}
        engine = Search(graph)
        engine.search('N', 1, False, alpha=5)
        self.assertEqual(engine.table['N', 1, False], Entry(5, 'upper'))
        engine.table['N', 1, False] = Entry(5, 'exact')
        self.assertEqual(engine.search('N', 1, False)['value'], 5)
        engine.table.clear()
        self.assertEqual(engine.search('N', 1, False)['value'], -9)
        self.assertEqual(engine.search('N', 1, True)['value'], 5)
        layered = Search({'X': ('Y',), 'Y': ('Z',), 'Z': 9}, lambda *_: -4)
        self.assertEqual(layered.search('X', 2)['value'], 9)
        self.assertEqual(layered.search('X', 1)['value'], -4)
        # Changing the model requires a fresh table; the class does not infer it.
        layered.evaluate = lambda *_: 100
        self.assertEqual(layered.search('X', 1)['value'], -4)
        layered.table.clear()
        self.assertEqual(layered.search('X', 1)['value'], 100)

    def test_hash_collisions_and_full_history_keys(self):
        @dataclass(frozen=True)
        class Key:
            name: str
            def __hash__(self):
                return 0
        raw = self.ns['graph']; ids = {name: Key(name) for name in raw}
        graph = {ids[name]: tuple(ids[c] for c in data) if type(data) is tuple else data
                 for name, data in raw.items()}
        engine = self.ns['TableSearch'](graph)
        self.assertEqual(engine.search(ids['R'], 3)['value'], 5)
        self.assertEqual(engine.search(ids['S'], 1)['value'], 5)
        self.assertEqual(engine.search(ids['U'], 1)['value'], 7)
        # Deliberately storing only a digest cannot distinguish these objects.
        bad = {hash(ids['S']): 5, hash(ids['U']): 7}
        self.assertEqual(bad[hash(ids['S'])], 7)
        history = {('same-board', 0): 1, ('same-board', 2): 0}
        engine = self.ns['TableSearch'](history)
        self.assertEqual(engine.search(('same-board', 0), 0)['value'], 1)
        self.assertEqual(engine.search(('same-board', 2), 0)['value'], 0)
        # An incomplete state key merges different rules/history contexts.
        incomplete = {state[0]: value for state, value in history.items()}
        self.assertEqual(len(incomplete), 1)

    def test_zobrist_xor_update_is_not_an_injectivity_proof(self):
        table = {'piece-at-a': 0b0011, 'piece-at-b': 0b0101, 'turn': 0b1001}
        before = table['piece-at-a']
        after = before ^ table['piece-at-a'] ^ table['piece-at-b'] ^ table['turn']
        self.assertEqual(after, table['piece-at-b'] ^ table['turn'])
        self.assertEqual(after ^ table['piece-at-b'] ^ table['piece-at-a'] ^ table['turn'], before)
        self.assertEqual(0b0011 ^ 0b0101, 0b0110)
        self.assertEqual(0b0000 ^ 0b0110, 0b0110)

    def test_invalid_inputs_terminal_priority_and_disabled_cache(self):
        Search = self.ns['TableSearch']
        for evaluator in (0, False):
            with self.assertRaises(ValueError):
                Search({'T': 1}, evaluator)
        engine = Search({'N': ('T',), 'T': 1}, lambda *_: 999)
        self.assertEqual(engine.search('T', 0)['value'], 1)
        for depth in (-1, True, .5):
            with self.assertRaises(ValueError): engine.search('T', depth)
        for player in (1, 'max'):
            with self.assertRaises(ValueError): engine.search('T', 1, player)
        for a,b in ((0,0),(2,1),(float('nan'),1),(True,3),('0',1)):
            with self.assertRaises(ValueError): engine.search('T', 1, alpha=a, beta=b)
        with self.assertRaises(ValueError): engine.search('T', 1, use_table=1)
        for bad in ((), [], True):
            with self.assertRaises(ValueError): Search({'N': bad}).search('N', 1)
        with self.assertRaises(ValueError): Search({'N': ('T',), 'T': 1}).search('N', 0)
        with self.assertRaises(ValueError): Search({'N': ('T',)}, lambda *_: 1.).search('N', 0)
        disabled = Search(self.ns['graph']); disabled.search('R', 3, use_table=False)
        self.assertEqual(disabled.table, {})

    def test_bilingual_code_equations_and_sections(self):
        root = Path(__file__).resolve().parents[1]
        paths = [root/f'src/content/articles/{locale}/transposition-tables.mdx' for locale in ('en','zh')]
        en,zh = [p.read_text() for p in paths]
        for pattern in (r'```python\n([\s\S]*?)```', r'\$\$([\s\S]*?)\$\$'):
            self.assertEqual(re.findall(pattern,en), re.findall(pattern,zh))
        for body in (en,zh):
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',body),
                             ['intuition','theory','implementation','limitations','exercises','research'])


if __name__ == '__main__':
    unittest.main()
