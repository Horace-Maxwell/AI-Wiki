"""Independent all-pairs closure and direct integer-model checks for SMT."""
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
    return example('smt')


def cnf_value(bits, clauses):
    # Count false literals; do not use the article's nested all/any expression.
    for clause in clauses:
        false_count = sum((bits[abs(lit) - 1] and lit < 0)
                          or (not bits[abs(lit) - 1] and lit > 0) for lit in clause)
        if false_count == len(clause):
            return False
    return True


def all_pairs_feasible(nodes, atoms, bits):
    # Floyd-Warshall closes all pairs; no relaxation rounds or predecessor chain.
    index = {node: i for i, node in enumerate(nodes)}
    size = len(nodes)
    distance = [[None] * size for _ in nodes]
    for i in range(size):
        distance[i][i] = 0
    for (x, y, c), bit in zip(atoms, bits):
        target, source, bound = (x, y, c) if bit else (y, x, -(c + 1))
        i, j = index[source], index[target]
        old = distance[i][j]
        distance[i][j] = bound if old is None else min(old, bound)
    for k in range(size):
        for i in range(size):
            for j in range(size):
                a, b = distance[i][k], distance[k][j]
                if a is not None and b is not None:
                    old = distance[i][j]
                    distance[i][j] = a + b if old is None else min(old, a + b)
    return all(distance[i][i] >= 0 for i in range(size))


def integer_truth_patterns(names, atoms):
    # A feasible branch has a shifted shortest-path witness in [-n*C, n*C]^n.
    # n is the number of non-anchor variables; C bounds either sign's weight.
    largest = max([0] + [max(abs(c), abs(c + 1)) for _, _, c in atoms])
    bound = len(names) * largest
    patterns = set()
    for values in itertools.product(range(-bound, bound + 1), repeat=len(names)):
        model = {'$0': 0, **dict(zip(names, values))}
        patterns.add(tuple(model[x] - model[y] <= c for x, y, c in atoms))
    return patterns


class SMTArticleChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns = article_example()
        cls.solve = staticmethod(cls.ns['solve_smt'])
        cls.idl = staticmethod(cls.ns['_idl'])

    def check_witness(self, nodes, atoms, bits, values):
        self.assertEqual(set(values), set(nodes))
        self.assertEqual(values['$0'], 0)
        self.assertTrue(all(type(value) is int for value in values.values()))
        self.assertEqual(tuple(values[x] - values[y] <= c for x, y, c in atoms), bits)

    def check_cycle(self, atoms, bits, cycle):
        self.assertTrue(cycle)
        self.assertLess(sum(edge[2] for edge in cycle), 0)
        for edge, following in zip(cycle, cycle[1:] + cycle[:1]):
            u, v, w, literal = edge
            self.assertEqual(v, following[0])
            x, y, c = atoms[abs(literal) - 1]
            self.assertEqual(bits[abs(literal) - 1], literal > 0)
            self.assertEqual((u, v, w), (y, x, c) if literal > 0 else (x, y, -c - 1))

    def test_main_and_every_budget_prefix(self):
        names = ('A', 'B')
        atoms = (('A', 'B', -2), ('B', 'A', -1), ('A', 'B', 0))
        clauses = ((1, 2), (3,))
        answer = self.solve(names, atoms, clauses)
        self.assertEqual((answer['status'], answer['tested'], answer['theory_checks']), ('SAT', 6, 2))
        self.assertEqual(answer['values'], {'$0': 0, 'A': -2, 'B': 0})
        self.assertEqual(answer['boolean'], (True, False, True))
        conflict = answer['last_conflict']
        self.assertEqual(conflict['boolean'], (False, True, True))
        self.assertEqual(conflict['cycle'], (('B', 'A', 0, 3), ('A', 'B', -1, 2)))
        patterns = integer_truth_patterns(names, atoms)
        for formula in (clauses, clauses + ((2,),), ((),), ()):
            ordered = list(itertools.product((False, True), repeat=3))
            for cap in range(10):
                first = next((i for i, bits in enumerate(ordered) if bits in patterns and cnf_value(bits, formula)), None)
                seen = min(cap, 8, first + 1 if first is not None else 8)
                status = 'SAT' if first is not None and first < seen else 'UNSAT' if seen == 8 else 'UNKNOWN'
                result = self.solve(names, atoms, formula, budget=cap)
                self.assertEqual((result['status'], result['tested']), (status, seen))
                self.assertEqual(result['theory_checks'], sum(cnf_value(bits, formula) for bits in ordered[:seen]))

    def test_integer_negation_and_equality_boundary(self):
        for c in range(-4, 5):
            for value in range(-6, 7):
                atoms = (('X', '$0', c), ('X', '$0', value), ('$0', 'X', -value))
                expected = value > c
                result = self.solve(('X',), atoms, ((-1,), (2,), (3,)))
                self.assertEqual(result['status'] == 'SAT', expected)
                if expected:
                    self.assertEqual(result['values']['X'], value)
            # The incorrect negation -c would admit equality; correct code rejects it.
            self.assertEqual(self.solve(('X',), (('X', '$0', c), ('$0', 'X', -c)), ((-1,), (-2,)))['status'], 'UNSAT')

    def test_exhaustive_conjunctions_against_all_pairs(self):
        nodes = ('$0', 'X', 'Y')
        pool = tuple((x, y, c) for x in nodes for y in nodes for c in (-1, 0, 1))
        queries = 0
        for length in range(4):
            for atoms in itertools.combinations_with_replacement(pool, length):
                for bits in itertools.product((False, True), repeat=length):
                    values, cycle = self.idl(nodes, atoms, bits)
                    feasible = all_pairs_feasible(nodes, atoms, bits)
                    self.assertEqual(values is not None, feasible)
                    if feasible:
                        self.assertEqual(cycle, ())
                        self.check_witness(nodes, atoms, bits, values)
                    else:
                        self.check_cycle(atoms, bits, cycle)
                    queries += 1
        self.assertEqual(queries, 30799)

    def test_full_smt_against_direct_integer_models(self):
        randomizer = random.Random(711)
        names = ('X', 'Y')
        nodes = ('$0',) + names
        pool = [(x, y, c) for x in nodes for y in nodes for c in (-1, 0, 1)]
        clauses = [tuple(sign * (i + 1) for i, sign in enumerate(signs) if sign)
                   for signs in itertools.product((-1, 0, 1), repeat=3)]
        formulas = [()] + [(clause,) for clause in clauses] + list(itertools.combinations_with_replacement(clauses, 2))
        self.assertEqual(len(formulas), 406)
        for _ in range(48):
            atoms = tuple(randomizer.choice(pool) for _ in range(3))
            patterns = integer_truth_patterns(names, atoms)
            for formula in formulas:
                eligible = sorted(bits for bits in patterns if cnf_value(bits, formula))
                result = self.solve(names, atoms, formula)
                self.assertEqual(result['status'] == 'SAT', bool(eligible))
                if eligible:
                    self.assertEqual(result['boolean'], eligible[0])
                    self.check_witness(nodes, atoms, eligible[0], result['values'])

    def test_disconnected_empty_and_constant_cases(self):
        atoms = (('X', 'Y', -1), ('Y', 'X', 0))
        result = self.solve(('UNUSED', 'X', 'Y'), atoms, ((1,), (2,)))
        self.assertEqual(result['status'], 'UNSAT')
        self.check_cycle(atoms, result['last_conflict']['boolean'], result['last_conflict']['cycle'])
        self.assertEqual(self.solve(('X', 'Y'), (('X', 'Y', 0), ('Y', 'X', 0)), ((1,), (2,)))['status'], 'SAT')
        for names in ((), ('UNUSED',)):
            self.assertEqual(self.solve(names, (), (), budget=0)['status'], 'UNKNOWN')
            self.assertEqual(self.solve(names, (), (), budget=1)['status'], 'SAT')
            self.assertEqual(self.solve(names, (), ((),), budget=0)['status'], 'UNKNOWN')
            self.assertEqual(self.solve(names, (), ((),), budget=1)['status'], 'UNSAT')
        self.assertEqual(self.solve((), (('$0', '$0', -1),), ((1,),))['status'], 'UNSAT')
        self.assertEqual(self.solve((), (('$0', '$0', 0),), ((1,),))['status'], 'SAT')
        # Identical atoms cannot independently take opposite truth values.
        self.assertEqual(self.solve(('X',), (('X', '$0', 0),) * 2, ((1,), (-2,)))['status'], 'UNSAT')

    def test_big_integers_and_edge_orders(self):
        huge = 10 ** 100
        atoms = (('X', '$0', huge), ('$0', 'X', -huge), ('Y', 'X', -huge - 7))
        for order in itertools.permutations(range(3)):
            reordered = tuple(atoms[i] for i in order)
            result = self.solve(('X', 'Y'), reordered, ((1,), (2,), (3,)))
            self.assertEqual(result['status'], 'SAT')
            self.assertEqual(result['values']['X'], huge)
            self.check_witness(('$0', 'X', 'Y'), reordered, (True,) * 3, result['values'])
        atoms = (('X', 'Y', 2), ('Y', 'Z', -4), ('Z', 'X', 1))
        for reordered in itertools.permutations(atoms):
            result = self.solve(('Z', 'X', 'Y'), reordered, ((1,), (2,), (3,)))
            self.assertEqual(result['status'], 'UNSAT')
            self.check_cycle(reordered, (True,) * 3, result['last_conflict']['cycle'])

    def test_validation_and_input_immutability(self):
        names, atoms, clauses = ['X'], [['X', '$0', 2]], [[1, 1, -1]]
        before = copy.deepcopy((names, atoms, clauses))
        self.solve(names, atoms, clauses)
        self.assertEqual((names, atoms, clauses), before)
        cases = [(None, (), ()), (['X', 'X'], (), ()), (['$0'], (), ()), ([''], (), ()),
                 ([True], (), ()), (('X',), (('Y', '$0', 0),), ()),
                 (('X',), (('X', '$0', True),), ()), (('X',), (('X', '$0', 1.0),), ()),
                 (('X',), (('X', '$0'),), ()), ((), (), ((0,),)), ((), (), ((1,),)),
                 (('X',), (('X', '$0', 0),), ((True,),)), ((), (), ('not a clause',)),
                 ((), iter(()), ())]
        for args in cases:
            with self.assertRaises(ValueError):
                self.solve(*args)
        for cap in (-1, True, 1.5):
            with self.assertRaises(ValueError):
                self.solve((), (), (), budget=cap)

    def test_bilingual_structure_and_executable_parity(self):
        root = Path(__file__).resolve().parents[1]
        paths = [root / 'src/content/articles' / locale / 'smt.mdx' for locale in ('en', 'zh')]
        contents = [path.read_text() for path in paths]
        codes = [re.findall(r'```python\n([\s\S]*?)```', text) for text in contents]
        self.assertEqual(codes[0], codes[1])
        equations = [re.findall(r'^\$\$\n([\s\S]*?)\n\$\$', text, re.M) for text in contents]
        self.assertEqual(equations[0], equations[1])
        self.assertGreaterEqual(len(equations[0]), 4)
        for text in contents:
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"', text), ['intuition', 'theory', 'implementation', 'limitations', 'exercises', 'research'])
            self.assertEqual(len(re.findall(r'^### [1-4][.．]', text, re.M)), 4)
            frontmatter = json.loads(text.split('---', 2)[1])
            self.assertEqual(frontmatter['review'], 'checked')


if __name__ == '__main__':
    unittest.main()
