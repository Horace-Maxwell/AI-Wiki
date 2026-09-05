"""Finite-domain oracles that do not repeat the AC-3 queue algorithm."""
import contextlib
import copy
import io
import itertools
import json
from pathlib import Path
import random
import re
import unittest


def article_example():
    from test_sample_articles import example
    return example('arc-consistency')


def subsets(values):
    return [tuple(v for i, v in enumerate(values) if mask & (1 << i))
            for mask in range(1 << len(values))]


def joined_pair_ok(x, a, y, b, constraints):
    # Interpret raw scopes directly, with simultaneous satisfaction of duplicates.
    for u, v, allowed in constraints:
        if (u, v) == (x, y) and (a, b) not in allowed:
            return False
        if (u, v) == (y, x) and (b, a) not in allowed:
            return False
    return True


def is_ac(domains, constraints):
    pairs = {frozenset((u, v)) for u, v, _ in constraints}
    for x in domains:
        for y in domains:
            if x == y or frozenset((x, y)) not in pairs:
                continue
            for a in domains[x]:
                if not any(joined_pair_ok(x, a, y, b, constraints) for b in domains[y]):
                    return False
    return True


def greatest_subdomain_oracle(domains, constraints):
    # Enumerate every subdomain vector; union all arc-consistent vectors.
    # No value-revision step, work queue or iterative pruning is used.
    union = {x: set() for x in domains}
    for vector in itertools.product(*(subsets(d) for d in domains.values())):
        candidate = dict(zip(domains, vector))
        if is_ac(candidate, constraints):
            for x in domains:
                union[x].update(candidate[x])
    return {x: tuple(v for v in domain if v in union[x]) for x, domain in domains.items()}


def full_solutions(domains, constraints):
    solutions = set()
    for values in itertools.product(*domains.values()):
        assignment = dict(zip(domains, values))
        if all((assignment[u], assignment[v]) in allowed for u, v, allowed in constraints):
            solutions.add(values)
    return solutions


class ArcConsistencyArticleChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns = article_example()
        cls.ac3 = staticmethod(cls.ns['ac3'])

    def check_oracles(self, domains, constraints):
        original = copy.deepcopy((domains, constraints))
        result = self.ac3(domains, constraints)
        self.assertEqual(result['domains'], greatest_subdomain_oracle(domains, constraints))
        self.assertTrue(is_ac(result['domains'], constraints))
        self.assertEqual(full_solutions(domains, constraints), full_solutions(result['domains'], constraints))
        self.assertEqual((domains, constraints), original)
        second = self.ac3(result['domains'], constraints)
        self.assertEqual(second['domains'], result['domains'])
        self.assertEqual(second['stats']['deleted'], 0)
        self.assertEqual(result['stats']['deleted'], sum(len(domains[x]) - len(result['domains'][x]) for x in domains))
        self.assertEqual(result['stats']['pushes'], result['stats']['revisions'])
        expected_status = 'domain-wipeout' if any(not d for d in result['domains'].values()) else 'arc-consistent'
        self.assertEqual(result['status'], expected_status)
        return result

    def test_all_4096_binary_triangle_tables(self):
        domains = {'X': (0, 1), 'Y': (0, 1), 'Z': (0, 1)}
        tables = [frozenset(rows) for rows in subsets(((0, 0), (0, 1), (1, 0), (1, 1)))]
        checked = 0
        for xy, zy, xz in itertools.product(tables, repeat=3):
            constraints = (('X', 'Y', xy), ('Z', 'Y', zy), ('X', 'Z', xz))
            self.check_oracles(domains, constraints)
            checked += 1
        self.assertEqual(checked, 4096)

    def test_all_256_duplicate_relations_and_reverse_scopes(self):
        domains = {'X': (0, 1), 'Y': (0, 1)}
        tables = [frozenset(rows) for rows in subsets(((0, 0), (0, 1), (1, 0), (1, 1)))]
        for first, second in itertools.product(tables, repeat=2):
            constraints = (('X', 'Y', first), ('Y', 'X', second))
            result = self.check_oracles(domains, constraints)
            joint = {(a, b) for a, b in first if (b, a) in second}
            self.assertEqual(result['domains']['X'], tuple(a for a in domains['X'] if any(row[0] == a for row in joint)))
            self.assertEqual(result['domains']['Y'], tuple(b for b in domains['Y'] if any(row[1] == b for row in joint)))
        same, different = self.ns['same'], self.ns['different']
        self.assertEqual(self.ac3(self.ns['duplicate_domains'], (same,))['domains'], self.ns['duplicate_domains'])
        self.assertEqual(self.ac3(self.ns['duplicate_domains'], (different,))['domains'], self.ns['duplicate_domains'])
        self.assertEqual(self.ac3(self.ns['duplicate_domains'], (same, different))['domains'], {'P': (), 'Q': ()})

    def test_random_empty_disconnected_and_extra_table_values(self):
        rng = random.Random(903005)
        for _ in range(150):
            n = rng.randrange(5)
            domains = {f'x{i}': tuple(range(rng.randrange(3))) for i in range(n)}
            constraints = []
            if n >= 2:
                for _ in range(rng.randrange(6)):
                    u, v = rng.sample(tuple(domains), 2)
                    # A fixed relation may contain values outside the working domains.
                    table = frozenset(row for row in itertools.product(range(3), repeat=2)
                                      if rng.random() < .4)
                    constraints.append((u, v, table))
            self.check_oracles(domains, tuple(constraints))
        domains = {'A': (0,), 'B': (), 'C': (2, 3)}
        result = self.check_oracles(domains, (('A', 'B', frozenset(((0, 1),))),))
        self.assertEqual(result['domains'], {'A': (), 'B': (), 'C': (2, 3)})
        self.assertEqual(result['status'], 'domain-wipeout')
        self.assertEqual(self.check_oracles({}, ())['domains'], {})
        self.assertEqual(self.ac3({}, ())['stats'], {'revisions': 0, 'pair_checks': 0, 'deleted': 0, 'pushes': 0})

    def test_reported_counts_changes_and_unique_configuration(self):
        result = self.check_oracles(self.ns['domains'], self.ns['constraints'])
        self.assertEqual(result['domains'], {'A': (1,), 'B': (1,), 'C': (0,), 'D': (1,)})
        self.assertEqual(result['stats'], {'revisions': 12, 'pair_checks': 34, 'deleted': 5, 'pushes': 12})
        self.assertEqual(result['changes'], [('C', 'D', (1,)), ('B', 'D', (0,)), ('B', 'C', (2,)), ('A', 'B', (0, 2))])
        self.assertEqual(full_solutions(self.ns['domains'], self.ns['constraints']), {(1, 1, 0, 1)})
        self.assertEqual(result, self.ac3(self.ns['domains'], self.ns['constraints']))

    def test_order_and_orientation_preserve_fixed_point(self):
        expected = self.ns['result']['domains']
        count = 0
        observed_checks = set()
        for permutation in itertools.permutations(self.ns['constraints']):
            for flags in itertools.product((False, True), repeat=4):
                oriented = tuple((v, u, frozenset((b, a) for a, b in allowed)) if flip else (u, v, allowed)
                                 for (u, v, allowed), flip in zip(permutation, flags))
                result = self.ac3(self.ns['domains'], oriented)
                self.assertEqual(result['domains'], expected)
                observed_checks.add(result['stats']['pair_checks'])
                count += 1
        self.assertEqual(count, 384)
        self.assertGreater(len(observed_checks), 1)
        reversed_domains = {x: tuple(reversed(d)) for x, d in self.ns['domains'].items()}
        self.assertEqual(self.ac3(reversed_domains, self.ns['constraints'])['domains'], expected)

    def test_arc_consistent_odd_cycles_need_global_search(self):
        for n in range(3, 10):
            domains = {f'v{i}': (0, 1) for i in range(n)}
            constraints = tuple((f'v{i}', f'v{(i+1)%n}', self.ns['unequal']) for i in range(n))
            result = self.ac3(domains, constraints)
            self.assertEqual(result['domains'], domains)
            self.assertEqual(result['stats']['deleted'], 0)
            self.assertEqual(result['status'], 'arc-consistent')
            self.assertEqual(len(full_solutions(domains, constraints)), 0 if n % 2 else 2)
        self.assertEqual(self.ac3(self.ns['bits'], self.ns['ring'])['stats'],
                         {'revisions': 10, 'pair_checks': 30, 'deleted': 0, 'pushes': 10})

    def test_input_contract_and_invalid_relations(self):
        domains = {'x': (0, 1), 'y': (0, 1)}
        invalid = [([], ()), ({'': (0,)}, ()), ({'x': [0]}, ()), ({'x': (True,)}, ()),
                   ({'x': (0, 0)}, ()), (domains, (('x', 'y'),)),
                   (domains, ((0, 'y', frozenset()),)),
                   (domains, (('x', 'z', frozenset()),)),
                   (domains, (('x', 'x', frozenset()),)),
                   (domains, (('x', 'y', {(0, 1)}),)),
                   (domains, (('x', 'y', frozenset((0,))),)),
                   (domains, (('x', 'y', frozenset(((0,),))),)),
                   (domains, (('x', 'y', frozenset(((True, 0),))),))]
        for ds, constraints in invalid:
            with self.assertRaises((TypeError, ValueError)):
                self.ac3(ds, constraints)
        with self.assertRaises(TypeError):
            self.ac3(domains, iter(()))
        result = self.ac3(domains, ())
        result['domains']['x'] = (99,)
        self.assertEqual(domains['x'], (0, 1))
        # Asymmetric relation: (x,y)=(0,1), not (1,0).
        result = self.check_oracles(domains, (('x', 'y', frozenset(((0, 1), (5, 6)))),))
        self.assertEqual(result['domains'], {'x': (0,), 'y': (1,)})

    def test_bilingual_code_math_anchors_and_answers(self):
        base = Path(__file__).parent
        paths = [base / f'{locale}.mdx' for locale in ('en', 'zh')]
        if not paths[0].exists():
            paths = [base.parent / f'src/content/articles/{locale}/arc-consistency.mdx' for locale in ('en', 'zh')]
        texts = [p.read_text() for p in paths]
        for pattern in (r'```python\n([\s\S]*?)```', r'\$\$([\s\S]*?)\$\$'):
            self.assertEqual(*[re.findall(pattern, t) for t in texts])
        self.assertEqual(len(re.findall(r'\$\$([\s\S]*?)\$\$', texts[0])), 4)
        for text in texts:
            self.assertEqual(re.findall(r'<h2 id="([^"]+)">', text),
                             ['intuition', 'theory', 'implementation', 'limitations', 'exercises', 'research'])
            self.assertEqual(json.loads(text.split('---', 2)[1])['topic'], 'arc-consistency')
        self.assertEqual(texts[0].count('<strong>Answer:</strong>'), 4)
        self.assertEqual(texts[1].count('<strong>答案：</strong>'), 4)


if __name__ == '__main__':
    unittest.main()
