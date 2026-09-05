"""Independent model checks for the constraint-satisfaction article."""
import contextlib
import io
import itertools
import json
from pathlib import Path
import random
import re
import unittest


def article_example():
    from test_sample_articles import example as published
    return published('constraint-satisfaction')


def natural_join_oracle(domains, relations):
    """Join rows relationally; never enumerate complete assignments first."""
    current = [dict()]
    tables = [(r.scope, r.allowed) for r in relations]
    tables += [((x,), [(v,) for v in domain]) for x, domain in domains.items()]
    for scope, rows in tables:
        joined = {}
        for left in current:
            for row in rows:
                right = dict(zip(scope, row))
                common = left.keys() & right.keys()
                if all(left[x] == right[x] for x in common):
                    merged = left | right
                    joined[tuple(sorted(merged.items()))] = merged
        current = list(joined.values())
    return {tuple(row[x] for x in domains) for row in current}


def powerset(values):
    return [tuple(v for i, v in enumerate(values) if mask & (1 << i))
            for mask in range(1 << len(values))]


class CSPArticleChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns = article_example()
        cls.CSP = cls.ns['FiniteCSP']
        cls.R = cls.ns['Relation']

    def tuples(self, model):
        return {tuple(a[x] for x in model.variables) for a in model.solutions()}

    def test_schedule_all_domain_restrictions_against_slot_oracle(self):
        domains = self.ns['domains']
        relations = self.ns['relations']
        # Base-3 decoding of all 81 time choices, directly checking the task.
        intended = []
        for number in range(81):
            value = number
            slots = []
            for _ in range(4):
                slots.append(value % 3)
                value //= 3
            a, b, c, d = slots
            occupancy = [0, 0, 0]
            for slot in slots:
                occupancy[slot] += 1
            if a < c and a != b and max(occupancy) <= 2:
                intended.append(tuple(slots))
        checked = 0
        for subsets in itertools.product(*(powerset(d) for d in domains.values())):
            restricted = dict(zip(domains, subsets))
            tables = tuple(self.R(r.name, r.scope, frozenset(
                row for row in r.allowed
                if all(v in restricted[x] for x, v in zip(r.scope, row))))
                for r in relations)
            model = self.CSP(restricted, tables)
            expected = {row for row in intended
                        if all(v in restricted[x] for x, v in zip(domains, row))}
            self.assertEqual(self.tuples(model), expected)
            checked += 1
        self.assertEqual(checked, 1024)
        model = self.ns['model']
        self.assertEqual(len(self.tuples(model)), 15)
        first = next(model.solutions())
        self.assertEqual(tuple(first.values()), (0, 1, 1, 0))
        self.assertEqual(self.ns['cost'](first), 2)
        self.assertEqual(self.ns['best_cost'], 0)
        self.assertEqual({tuple(a.values()) for a in self.ns['best']},
                         {(0, 2, 1, 0), (0, 2, 2, 0), (1, 2, 2, 0)})
        loose = self.CSP(domains, relations[:2])
        self.assertEqual(len(self.tuples(loose)), 18)
        self.assertEqual(self.tuples(loose) - self.tuples(model),
                         {(0, 1, 1, 1), (0, 2, 2, 2), (1, 2, 2, 2)})
        impossible = self.R('wrong-all-different', tuple(domains), frozenset())
        self.assertEqual(self.tuples(self.CSP(domains, relations + (impossible,))), set())
        extra = self.CSP(domains | {'E': (0, 1)}, relations)
        self.assertEqual(len(self.tuples(extra)), 30)
        self.assertEqual(sum(self.ns['cost'](a) == 0 for a in extra.solutions()), 6)

    def test_random_tables_against_natural_join_and_partial_soundness(self):
        rng = random.Random(903004)
        partial_count = 0
        for case in range(200):
            n = rng.randrange(5)
            domains = {f'x{i}': tuple(range(rng.randrange(4))) for i in range(n)}
            names = tuple(domains)
            tables = []
            for j in range(rng.randrange(6)):
                scope = tuple(rng.sample(names, rng.randrange(min(3, n) + 1)))
                rows = frozenset(row for row in itertools.product(*(domains[x] for x in scope))
                                 if rng.random() < .6)
                tables.append(self.R(f'r{j}', scope, rows))
            model = self.CSP(domains, tables)
            expected = natural_join_oracle(domains, tables)
            self.assertEqual(self.tuples(model), expected, case)
            choices = [(None,) + d for d in domains.values()]
            for values in itertools.product(*choices):
                partial = {x: v for x, v in zip(names, values) if v is not None}
                extensions = {row for row in expected
                              if all(row[names.index(x)] == v for x, v in partial.items())}
                state = model.status(partial)
                if state == 'violated':
                    self.assertFalse(extensions)
                elif state == 'solution':
                    self.assertEqual(len(partial), len(names))
                    self.assertEqual(len(extensions), 1)
                else:
                    self.assertEqual(state, 'open')
                    self.assertLess(len(partial), len(names))
                if not model.has_local_support(partial):
                    self.assertFalse(extensions)
                if extensions:
                    self.assertTrue(model.has_local_support(partial))
                partial_count += 1
        self.assertEqual(partial_count, 2329)
        print('random partial assignments:', partial_count)

    def test_global_and_binary_all_different_for_all_restricted_domains(self):
        names = ('X', 'Y', 'Z')
        all_rows = set(itertools.permutations(range(3)))
        for ds in itertools.product(powerset((0, 1, 2)), repeat=3):
            domains = dict(zip(names, ds))
            rows = frozenset(row for row in all_rows
                             if all(v in domains[x] for x, v in zip(names, row)))
            global_model = self.CSP(domains, [self.R('all', names, rows)])
            binary = []
            for i, j in itertools.combinations(range(3), 2):
                scope = (names[i], names[j])
                allowed = frozenset((a, b) for a in ds[i] for b in ds[j] if a != b)
                binary.append(self.R(f'{i}{j}', scope, allowed))
            self.assertEqual(self.tuples(global_model), self.tuples(self.CSP(domains, binary)))
        domains = {'X': (0, 1), 'Y': (0, 1), 'Z': (0, 1, 2)}
        global_model = self.CSP(domains, [self.R('all', names,
                                                frozenset(((0, 1, 2), (1, 0, 2))))])
        binary = self.CSP(domains, [self.R(f'{x}{y}', (x, y),
            frozenset((a, b) for a in domains[x] for b in domains[y] if a != b))
            for x, y in itertools.combinations(names, 2)])
        self.assertFalse(global_model.has_local_support({'Z': 0}))
        self.assertFalse(global_model.has_local_support({'Z': 1}))
        self.assertTrue(global_model.has_local_support({'Z': 2}))
        for x, domain in domains.items():
            for value in domain:
                self.assertTrue(binary.has_local_support({x: value}))

    def test_parity_projections_and_exact_auxiliary_encoding(self):
        names = ('X', 'Y', 'Z')
        domains = {x: (0, 1) for x in names}
        rows = ((0, 0, 0), (0, 1, 1), (1, 0, 1), (1, 1, 0))
        original = self.CSP(domains, [self.R('parity', names, frozenset(rows))])
        projected = []
        for i, j in itertools.combinations(range(3), 2):
            pairs = frozenset((row[i], row[j]) for row in rows)
            self.assertEqual(len(pairs), 4)
            projected.append(self.R(f'{i}{j}', (names[i], names[j]), pairs))
        self.assertEqual(len(self.tuples(original)), 4)
        self.assertEqual(len(self.tuples(self.CSP(domains, projected))), 8)
        aux = self.CSP(domains | {'T': tuple(range(4))}, [
            self.R(f'coordinate{i}', ('T', x), frozenset((j, row[i]) for j, row in enumerate(rows)))
            for i, x in enumerate(names)])
        assignments = list(aux.solutions())
        self.assertEqual(len(assignments), 4)
        self.assertEqual({tuple(a[x] for x in names) for a in assignments}, set(rows))
        extra = self.CSP(domains | {'U': (0, 1)}, original.relations)
        self.assertEqual(len(self.tuples(extra)), 8)
        self.assertEqual({tuple(a[x] for x in names) for a in extra.solutions()}, set(rows))

    def test_partial_support_and_odd_cycle_counterexamples(self):
        path = self.ns['path']
        partial = {'X': 0, 'Z': 1}
        self.assertEqual(path.status(partial), 'open')
        self.assertTrue(path.has_local_support(partial))
        self.assertEqual(self.tuples(path), {(0, 1, 0), (1, 0, 1)})
        self.assertEqual(path.status({'X': 0, 'Y': 0}), 'violated')
        self.assertFalse(path.has_local_support({'X': 0, 'Y': 0}))
        for n in range(3, 10):
            domains = {f'v{i}': (0, 1) for i in range(n)}
            relations = [self.R(f'e{i}', (f'v{i}', f'v{(i+1)%n}'), self.ns['not_equal'])
                         for i in range(n)]
            model = self.CSP(domains, relations)
            for x in domains:
                for value in domains[x]:
                    self.assertTrue(model.has_local_support({x: value}))
            self.assertEqual(len(self.tuples(model)), 0 if n % 2 else 2)

    def test_boolean_clause_encoding_for_256_formulas(self):
        names = ('X', 'Y', 'Z')
        domains = {x: (0, 1) for x in names}
        # Each mask identifies the sole falsifying assignment for one 3-literal clause.
        for formula_mask in range(256):
            forbidden = [m for m in range(8) if formula_mask & (1 << m)]
            relations = []
            for clause in forbidden:
                # Building tables evaluates the disjunction literally.
                rows = frozenset(row for row in itertools.product((0, 1), repeat=3)
                                 if any(bool(row[i]) if not (clause & (1 << i))
                                        else not bool(row[i]) for i in range(3)))
                relations.append(self.R(f'clause{clause}', names, rows))
            model = self.CSP(domains, relations)
            expected = {tuple((assignment >> i) & 1 for i in range(3))
                        for assignment in range(8) if assignment not in forbidden}
            self.assertEqual(self.tuples(model), expected)

    def test_validation_empty_models_scope_order_and_input_copy(self):
        self.assertEqual(self.tuples(self.CSP({}, [])), {()})
        self.assertEqual(self.CSP({}, []).status({}), 'solution')
        self.assertTrue(self.CSP({}, []).has_local_support({}))
        yes = self.R('true', (), frozenset(((),)))
        no = self.R('false', (), frozenset())
        self.assertEqual(self.tuples(self.CSP({}, [yes])), {()})
        empty = self.CSP({}, [no])
        self.assertEqual(empty.status({}), 'violated')
        self.assertFalse(empty.has_local_support({}))
        self.assertEqual(self.tuples(empty), set())
        empty_domain = self.CSP({'x': ()}, [])
        self.assertEqual(empty_domain.status({}), 'open')
        self.assertFalse(empty_domain.has_local_support({}))
        self.assertEqual(self.tuples(empty_domain), set())
        before = self.ns['relations'][0]
        with self.assertRaises(ValueError):
            self.CSP(self.ns['domains'], [self.R('bad-order', ('C', 'A'), before.allowed)])
        domains = {'x': (0, 1), 'y': (0, 1)}
        model = self.CSP(domains, [self.R('r', ('y', 'x'), frozenset(((1, 0),)))])
        domains['x'] = (1,)
        self.assertEqual(self.tuples(model), {(0, 1)})
        a = next(model.solutions())
        a['x'] = 99
        self.assertEqual(self.tuples(model), {(0, 1)})
        with self.assertRaises(TypeError):
            model.domains['x'] = (1,)
        invalid_models = [
            ([], []), ({'': (0,)}, []), ({'x': [0]}, []), ({'x': (True,)}, []),
            ({'x': (0, 0)}, []), ({'x': (0,)}, [object()]),
            ({'x': (0,)}, [self.R('', ('x',), frozenset())]),
            ({'x': (0,)}, [yes, yes]),
            ({'x': (0,)}, [self.R('r', ['x'], frozenset())]),
            ({'x': (0,)}, [self.R('r', ('z',), frozenset())]),
            ({'x': (0,)}, [self.R('r', ('x', 'x'), frozenset())]),
            ({'x': (0,)}, [self.R('r', ('x',), {(0,)})]),
            ({'x': (0,)}, [self.R('r', ('x',), frozenset(((0, 1),)))]),
            ({'x': (0,)}, [self.R('r', ('x',), frozenset((0,)))]),
            ({'x': (0,)}, [self.R('r', ('x',), frozenset(((True,),)))]),
            ({'x': (0,)}, [self.R('r', ('x',), frozenset(((1,),)))]),
        ]
        for ds, rs in invalid_models:
            with self.assertRaises((TypeError, ValueError)):
                self.CSP(ds, rs)
        for assignment in ([], {'z': 0}, {'x': True}, {'x': 99}):
            for method in (model.status, model.has_local_support):
                with self.assertRaises((TypeError, ValueError)):
                    method(assignment)

    def test_bilingual_code_math_anchors_and_answers(self):
        root = Path(__file__).resolve().parents[1]
        files = [root/f'src/content/articles/{locale}/constraint-satisfaction.mdx' for locale in ('en','zh')]
        texts = [p.read_text() for p in files]
        self.assertEqual(*[re.findall(r'```python\n([\s\S]*?)```', t) for t in texts])
        self.assertEqual(*[re.findall(r'\$\$([\s\S]*?)\$\$', t) for t in texts])
        self.assertEqual(len(re.findall(r'\$\$([\s\S]*?)\$\$', texts[0])), 4)
        expected = ['intuition', 'theory', 'implementation', 'limitations', 'exercises', 'research']
        for text in texts:
            self.assertEqual(re.findall(r'<h2 id="([^"]+)">', text), expected)
            meta = json.loads(text.split('---', 2)[1])
            self.assertEqual(meta['topic'], 'constraint-satisfaction')
            self.assertIn(meta['review'], ('written', 'checked'))
            self.assertEqual(meta['level'], 'beginner')
        self.assertEqual(texts[0].count('<strong>Answer:</strong>'), 4)
        self.assertEqual(texts[1].count('<strong>答案：</strong>'), 4)


if __name__ == '__main__':
    unittest.main()
