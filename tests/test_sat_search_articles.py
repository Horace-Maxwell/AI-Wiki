import contextlib
import io
import itertools
from pathlib import Path
import random
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / 'src/content/articles/en/sat.mdx'
CODE = re.search(r'```python\n(.*?)\n```', PATH.read_text(), re.S).group(1)
ENV = {'__name__': 'sat_article_test'}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(CODE, str(PATH), 'exec'), ENV)
solve, pair, block = (ENV[x] for x in ('enumerate_cnf', 'pair_formula', 'block'))


def truth_mask(n, clauses):
    # Parallel truth functions over all truth-table rows, using bitwise algebra.
    rows = 1 << n
    universe = (1 << rows) - 1
    planes = [sum(1 << row for row in range(rows)
                  if row & (1 << (n - i - 1))) for i in range(n)]
    result = universe
    for clause in clauses:
        accepting = 0
        for lit in clause:
            plane = planes[abs(lit) - 1]
            accepting |= plane if lit > 0 else universe ^ plane
        result &= accepting
    return result


def rows_for(n, mask, stop=None):
    stop = 1 << n if stop is None else min(stop, 1 << n)
    return [tuple(bool(row & (1 << (n-i-1))) for i in range(n))
            for row in range(stop) if mask & (1 << row)]


class SATArticleTests(unittest.TestCase):
    def test_workshop_and_exact_budget_boundary(self):
        cnf = ((1, 2), (-1, 3), (-2, 3))
        for budget in range(11):
            r = solve(3, cnf, budget)
            expected = rows_for(3, truth_mask(3, cnf), budget)
            self.assertEqual(r, dict(verdict='SAT' if expected else
                                    ('UNSAT' if budget >= 8 else 'UNKNOWN'),
                                    complete=budget >= 8, tested=min(budget, 8), models=expected))
        self.assertEqual(solve(3, cnf)['models'], [(False, True, True),
                         (True, False, True), (True, True, True)])
        self.assertEqual(solve(3, cnf + ((-3,),), 4)['verdict'], 'UNKNOWN')
        self.assertEqual(solve(3, cnf + ((-3,),))['verdict'], 'UNSAT')

    def test_all_two_variable_cnf_subsets_and_prefixes(self):
        # Nine canonical clauses, including the empty one: all 512 conjunctions.
        clauses = [tuple((i+1)*s for i, s in enumerate(signs) if s)
                   for signs in itertools.product((-1, 0, 1), repeat=2)]
        for included in range(1 << len(clauses)):
            cnf = tuple(c for i, c in enumerate(clauses) if included >> i & 1)
            mask = truth_mask(2, cnf)
            for budget in (0, 1, 2, 3, 4, 5, None):
                r = solve(2, cnf, budget)
                self.assertEqual(r['models'], rows_for(2, mask, budget))
                complete = budget is None or budget >= 4
                self.assertEqual(r['complete'], complete)
                self.assertEqual(r['tested'], 4 if budget is None else min(budget, 4))
                self.assertEqual(r['verdict'], 'SAT' if r['models'] else
                                 ('UNSAT' if complete else 'UNKNOWN'))

    def test_random_unsimplified_formulas(self):
        rng = random.Random(4096)
        for _ in range(500):
            n = rng.randrange(1, 6)
            cnf = [tuple(rng.choice((-1, 1)) * rng.randint(1, n)
                         for _ in range(rng.randrange(7))) for _ in range(rng.randrange(8))]
            before = repr(cnf)
            expected = rows_for(n, truth_mask(n, cnf))
            self.assertEqual(solve(n, cnf)['models'], expected)
            self.assertEqual(solve(n, list(reversed(cnf)))['models'], expected)
            self.assertEqual(repr(cnf), before)

    def test_pair_projection_unique_extensions_and_counts(self):
        for k in range(1, 5):
            base_n, distributed = pair(k)
            aux_n, encoded = pair(k, True)
            base = solve(base_n, distributed)
            aux = solve(aux_n, encoded)
            intended = [v for v in itertools.product((False, True), repeat=2*k)
                        if sum(v[2*i] * v[2*i+1] for i in range(k)) >= 1]
            self.assertEqual(base['models'], intended)
            projections = [v[:2*k] for v in aux['models']]
            self.assertEqual(sorted(projections), intended)
            self.assertEqual(len(set(projections)), len(projections))
            for v in aux['models']:
                self.assertEqual(v[2*k:], tuple(v[2*i] and v[2*i+1] for i in range(k)))
            self.assertEqual(len(aux['models']), 4**k - 3**k)
            self.assertEqual((base_n, len(distributed), sum(map(len, distributed))),
                             (2*k, 2**k, k*2**k))
            self.assertEqual((aux_n, len(encoded), sum(map(len, encoded))), (3*k, 3*k+1, 8*k))
            self.assertEqual((base['tested'], aux['tested']), (2**(2*k), 2**(3*k)))

    def test_bad_implication_and_free_auxiliary_counterexamples(self):
        wrong = ((3, -1, -2), (3,))
        self.assertEqual(len(solve(3, wrong)['models']), 4)
        fixed = wrong + ((-3, 1), (-3, 2))
        self.assertEqual(solve(3, fixed)['models'], [(True, True, True)])
        # A free extra bit doubles full models while projections stay fixed.
        n, cnf = pair(2, True)
        a, b = solve(n, cnf)['models'], solve(n+1, cnf)['models']
        self.assertEqual(len(b), 2*len(a))
        self.assertEqual({v[:-1] for v in b}, set(a))
        # Merely equisatisfiable formulas need not preserve original solutions.
        self.assertNotEqual(solve(2, ((1,),))['models'], solve(2, ((2,),))['models'])
        self.assertEqual(solve(2, ((1,),))['verdict'], solve(2, ((2,),))['verdict'])

    def test_blocking_every_assignment_and_projection(self):
        for n in range(7):
            universe = (1 << (1 << n)) - 1
            for row, values in enumerate(itertools.product((False, True), repeat=n)):
                self.assertEqual(truth_mask(n, (block(values),)), universe ^ (1 << row))
        cnf = ((1, 2), (-1, 3), (-2, 3))
        models = solve(3, cnf)['models']
        for i, model in enumerate(models):
            cnf += (block(model),)
            self.assertEqual(solve(3, cnf)['models'], models[i+1:])
        self.assertEqual(solve(3, cnf)['verdict'], 'UNSAT')
        # Blocking the base of a free-auxiliary model removes two extensions.
        extended = ((1,),)
        self.assertEqual(len(solve(2, extended)['models']), 2)
        self.assertEqual(solve(2, extended + (block((True,)),))['models'], [])

    def test_empty_cases_tautologies_and_unused_variables(self):
        self.assertEqual(solve(0, (), 0), dict(verdict='UNKNOWN', complete=False, models=[], tested=0))
        self.assertEqual(solve(0, (), 1), dict(verdict='SAT', complete=True, models=[()], tested=1))
        self.assertEqual(solve(0, ((),)), dict(verdict='UNSAT', complete=True, models=[], tested=1))
        self.assertEqual(solve(1, ((1, -1),))['models'], [(False,), (True,)])
        self.assertEqual(len(solve(4, ((1,),))['models']), 8)
        self.assertEqual(solve(4, ())['tested'], 16)
        self.assertEqual(block(()), ())
        self.assertEqual(solve(2, ((),), 0)['verdict'], 'UNKNOWN')

    def test_validation_and_bilingual_program_identity(self):
        for n, cnf, budget in [(True, (), None), (-1, (), None), (1.0, (), None),
                              (1, ((0,),), None), (1, ((True,),), None), (1, ((2,),), None),
                              (1, ((-2,),), None), (1, (), True), (1, (), -1), (1, (), 0.5),
                              (1, iter(()), None), (1, (iter(()),), None)]:
            with self.assertRaises(ValueError):
                solve(n, cnf, budget)
        for args in [(0,), (True,), (-1,), (2, 1)]:
            with self.assertRaises(ValueError):
                pair(*args)
        with self.assertRaises(ValueError):
            block((1,))
        zh = ROOT / 'src/content/articles/zh/sat.mdx'
        self.assertEqual(CODE, re.search(r'```python\n(.*?)\n```', zh.read_text(), re.S).group(1))


if __name__ == '__main__':
    unittest.main()
