import contextlib
import copy
from fractions import Fraction as F
import io
import itertools
from pathlib import Path
import re
import unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'one-class-svm.mdx').read_text()


def program():
    return re.search(r'```python\n(.*?)\n```', article_text('en'), re.S).group(1)


def namespace():
    result = {'__name__': 'article_test'}
    exec(program(), result)
    return result


def primal_reference(x, nu):
    # For each sign of w, a hinge optimum in rho exists at rho=w*x[j].
    # Substitution leaves .5*w^2 + a*w on a half-line: solve analytically.
    x, nu = tuple(map(F, x)), F(nu)
    cap = 1 / (nu * len(x))
    candidates = [(F(0), F(0), F(0))]
    for t in x:
        for sign in (-1, 1):
            slope = cap * sum((t - v for v in x if sign * (t - v) > 0), F(0)) - t
            w = max(F(0), -slope) if sign == 1 else min(F(0), -slope)
            rho = w * t
            objective = w*w/2 + cap*sum((max(F(0), rho-w*v) for v in x), F(0)) - rho
            candidates.append((objective, w, rho))
    return min(candidates)


class OneClassSVMArticles(unittest.TestCase):
    def setUp(self):
        self.api = namespace()

    def certificate(self, model):
        x, a, cap = model['x'], model['alpha'], model['cap']
        w, rho, xi = model['w'], model['rho'], model['slacks']
        self.assertEqual(sum(a), 1)
        self.assertTrue(all(0 <= v <= cap for v in a))
        self.assertEqual(sum(v*u for v, u in zip(a, x)), w)
        for v, weight, slack in zip(x, a, xi):
            self.assertGreaterEqual(slack, 0)
            self.assertGreaterEqual(w*v-rho+slack, 0)
            self.assertEqual(weight*(w*v-rho+slack), 0)
            self.assertEqual((cap-weight)*slack, 0)
        self.assertEqual(model['primal'], model['dual'])
        self.assertEqual(model['gap'], 0)
        self.assertLessEqual(F(len(model['outside']), len(x)), model['nu'])
        self.assertGreaterEqual(F(len(model['support']), len(x)), model['nu'])

    def test_complete_bilingual_program_and_output(self):
        self.assertEqual(program(), re.search(r'```python\n(.*?)\n```', article_text('zh'), re.S).group(1))
        expected = re.search(r'```text\n(.*?)\n```', article_text('en'), re.S).group(1)
        self.assertEqual(expected, re.search(r'```text\n(.*?)\n```', article_text('zh'), re.S).group(1))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            exec(program(), {'__name__': '__main__'})
        self.assertEqual(out.getvalue().strip(), expected)

    def test_independent_primal_piecewise_optimum(self):
        fixtures = [(1,), (0,), (-2,), (1, 2, 3, 6), (-3, -1, -1),
                    (-1, 1), (2, 2, 2), (0, 0, 3), (-4, -1, 2, 7),
                    (F(-1, 3), F(2, 5), F(7, 4))]
        for x, nu in itertools.product(fixtures, (F(1, 7), F(3, 8), F(1, 2), F(4, 5), F(1))):
            model = self.api['fit'](x, nu)
            self.certificate(model)
            objective, w, _ = primal_reference(x, nu)
            self.assertEqual(model['primal'], objective)
            self.assertEqual(model['w'], w)

    def test_visible_non_equal_nu_counts(self):
        model = self.api['fit']((1, 2, 3, 6), F(3, 8))
        self.assertEqual(model['alpha'], (F(2, 3), F(1, 3), 0, 0))
        self.assertEqual((model['w'], model['rho']), (F(4, 3), F(8, 3)))
        self.assertEqual(model['margins'], (F(-4, 3), 0, F(4, 3), F(16, 3)))
        self.assertEqual((model['support'], model['outside']), ((0, 1), (0,)))
        self.assertEqual(self.api['predict'](model, (100,)), ((F(392, 3), 'inside'),))

    def test_offsets_without_free_support(self):
        model = self.api['fit']((1, 2, 3, 6), F(1, 2))
        self.assertEqual(model['rho_bounds'], (3, F(9, 2)))
        self.assertEqual(model['rho'], F(15, 4))
        one = self.api['fit']((1, 2, 3, 6), 1)
        self.assertEqual(one['alpha'], (F(1, 4),)*4)
        self.assertEqual(one['rho_bounds'], (18, None))
        self.assertEqual(one['rho'], 18)
        self.certificate(one)

    def test_ties_origin_and_non_translation_invariance(self):
        model = self.api['fit']((2, 2, 2), F(1, 3))
        self.assertEqual(model['support'], (0,))
        self.assertEqual(model['margins'], (0, 0, 0))
        zero = self.api['fit']((-1, 1), F(1, 2))
        self.assertEqual((zero['w'], zero['rho']), (0, 0))
        self.assertEqual(self.api['predict'](zero, (-100, 100)), ((0, 'boundary'),)*2)
        shifted = self.api['fit']((1, 3), F(1, 2))
        self.assertNotEqual(self.api['predict'](zero, (1,)), self.api['predict'](shifted, (3,)))

    def test_permutation_equivariance_of_unique_weight(self):
        for x in itertools.permutations((1, 2, 3)):
            for nu in (F(1, 4), F(1, 2), 1):
                model = self.api['fit'](x, nu)
                baseline = self.api['fit']((1, 2, 3), nu)
                self.assertEqual((model['w'], model['rho']), (baseline['w'], baseline['rho']))
                self.certificate(model)

    def test_empty_queries_and_no_mutation(self):
        values = [F(1, 2), 2, 4]
        before = list(values)
        model = self.api['fit'](values, F(2, 3))
        old = copy.deepcopy(model)
        self.assertEqual(self.api['predict'](model, []), ())
        self.api['predict'](model, [0, 2])
        self.assertEqual(values, before)
        self.assertEqual(model, old)

    def test_invalid_inputs(self):
        for values in ([], '123', [True], [1.0], [None], [[1]]):
            with self.assertRaises(ValueError): self.api['fit'](values, F(1, 2))
        for nu in (0, -1, 2, True, .5, '1/2', None):
            with self.assertRaises(ValueError): self.api['fit']((1, 2), nu)
        model = self.api['fit']((1, 2), F(1, 2))
        for queries in ('12', [False], [1.0], [None]):
            with self.assertRaises(ValueError): self.api['predict'](model, queries)


if __name__ == '__main__':
    unittest.main()
