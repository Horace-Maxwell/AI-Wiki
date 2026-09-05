"""Exact finite-sequence oracles for the beam-search chapter's original decoder."""
from fractions import Fraction
from itertools import product
from math import exp
from pathlib import Path
import random
import re
import unittest
from test_sample_articles import example

EOS = '<eos>'
ROOT = Path(__file__).resolve().parents[1]


def exact_sequences(table, limit):
    """Enumerate strings directly; no beam, ranking loop or completion archive."""
    answers = {}
    for length in range(1, limit+1):
        for prefix in product(('a', 'b'), repeat=length-1):
            tokens, probability = prefix+(EOS,), Fraction(1)
            for index, token in enumerate(tokens):
                row = table.get(tokens[:index], {EOS: Fraction(1)})
                probability *= row.get(token, Fraction(0))
            if probability:
                answers[tokens] = probability
    return answers


def float_model(table):
    return lambda prefix: {token: float(p) for token, p in
                           table.get(prefix, {EOS: Fraction(1)}).items()}


def route_probability(table, tokens):
    probability = Fraction(1)
    for index, token in enumerate(tokens):
        probability *= table.get(tokens[:index], {EOS: Fraction(1)})[token]
    return probability


class BeamSearchArticleChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns = example('beam-search')

    def test_bilingual_code_and_equations_match(self):
        en = (ROOT/'src/content/articles/en/beam-search.mdx').read_text()
        zh = (ROOT/'src/content/articles/zh/beam-search.mdx').read_text()
        self.assertEqual(re.findall(r'```python\n([\s\S]*?)```', en),
                         re.findall(r'```python\n([\s\S]*?)```', zh))
        self.assertEqual(re.findall(r'\$\$([\s\S]*?)\$\$', en),
                         re.findall(r'\$\$([\s\S]*?)\$\$', zh))
        anchors = ['intuition', 'theory', 'implementation', 'limitations', 'exercises', 'research']
        for text in [en, zh]:
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"', text), anchors)

    def test_all_thousand_small_models_against_rational_enumeration(self):
        distributions = [dict(zip(('a', 'b', EOS), (Fraction(a, 3), Fraction(b, 3), Fraction(3-a-b, 3))))
                         for a in range(4) for b in range(4-a)]
        count = 0
        for rows in product(distributions, repeat=3):
            table = dict(zip([(), ('a',), ('b',)], rows))
            exact = exact_sequences(table, 3)
            result = self.ns['beam_search'](float_model(table), 16, 3)
            self.assertEqual(result['status'], 'complete')
            self.assertEqual(route_probability(table, result['tokens']), max(exact.values()))
            self.assertAlmostEqual(exp(result['log_probability']), float(max(exact.values())), places=12)
            count += 1
        self.assertEqual(count, 1000)

    def test_random_caps_and_greedy_contract(self):
        rng = random.Random(2609053)
        run = self.ns['beam_search']
        for _ in range(50):
            table = {}
            for length in range(4):
                for prefix in product(('a', 'b'), repeat=length):
                    a, b, e = [rng.randrange(5) for _ in range(3)]
                    if a+b+e == 0: e = 1
                    total = a+b+e
                    table[prefix] = dict(zip(('a', 'b', EOS), [Fraction(a,total), Fraction(b,total), Fraction(e,total)]))
            for limit in range(6):
                exact = exact_sequences(table, limit)
                result = run(float_model(table), 64, limit)
                if exact:
                    self.assertEqual(result['status'], 'complete')
                    self.assertEqual(route_probability(table, result['tokens']), max(exact.values()))
                else:
                    self.assertEqual(result['status'], 'truncated')
                # A separate greedy decoder selects the largest local probability.
                tokens = ()
                for _ in range(limit):
                    row = table.get(tokens, {EOS: Fraction(1)})
                    token = min((t for t, p in row.items() if p), key=lambda t: (-row[t], t))
                    tokens += (token,)
                    if token == EOS: break
                self.assertEqual(run(float_model(table), 1, limit)['tokens'], tokens)

    def test_accumulated_float_near_ties_can_differ_from_probability_greedy(self):
        def model(prefix):
            if len(prefix) < 8:
                return {'x': .6, EOS: .4}
            if len(prefix) == 8:
                return {'a': .4999999999999999, 'b': .5000000000000001}
            return {EOS: 1.0}
        result = self.ns['beam_search'](model, 1, 10)
        self.assertEqual(result['tokens'], ('x',)*8+('a',EOS))
        row = model(('x',)*8)
        self.assertGreater(row['b'], row['a'])
        # The implementation explicitly ranks accumulated float scores.
        from math import log
        score = 0.0
        for _ in range(8): score += log(.6)
        self.assertEqual(score+log(row['a']), score+log(row['b']))

    def test_unpruned_live_prefixes_do_not_protect_completed_candidates(self):
        run = self.ns['beam_search']
        model = lambda _: {'x': .6, EOS: .4}
        # Every round has only one live child, yet each generated EOS is pruned.
        result = run(model, 1, 2)
        self.assertEqual(result['tokens'], ('x', 'x'))
        self.assertEqual(result['status'], 'truncated')
        self.assertTrue(result['hit_limit'])
        self.assertAlmostEqual(exp(result['log_probability']), .36)
        complete = { (EOS,): Fraction(2,5), ('x',EOS): Fraction(3,5)*Fraction(2,5) }
        self.assertEqual(max(complete.values()), Fraction(2,5))
        wider = run(model, 2, 2)
        self.assertEqual(wider['tokens'], (EOS,))
        self.assertEqual(wider['status'], 'complete')
        self.assertAlmostEqual(exp(wider['log_probability']), .4)

    def test_executed_greedy_and_nonmonotone_width_counterexamples(self):
        run = self.ns['beam_search']
        self.assertAlmostEqual(exp(run(self.ns['greedy_trap'], 1)['log_probability']), .3)
        self.assertAlmostEqual(exp(run(self.ns['greedy_trap'], 2)['log_probability']), .4)
        expected = [(.165, ('A','a',EOS)), (.1125, ('B','a','x',EOS)), (.165, ('A','a',EOS))]
        for width, (probability, tokens) in enumerate(expected, 1):
            result = run(self.ns['width_trap'], width)
            self.assertAlmostEqual(exp(result['log_probability']), probability)
            self.assertEqual(result['tokens'], tokens)
        # Enumerate all possible leaves independently for the stated width trap.
        complete = [Fraction(55,100)*p for p in [Fraction(3,10), Fraction(1,4), Fraction(1,4), Fraction(1,5)]]
        complete += [Fraction(45,100)*Fraction(1,2)*Fraction(1,2)]*4
        self.assertEqual(sum(complete), 1)
        self.assertEqual(max(complete), Fraction(165,1000))

    def test_completion_archive_recovers_temporarily_pruned_answer(self):
        table = {(): {EOS: .1, 'A': .9}, ('A',): {'x': .5, 'y': .5}}
        for token in ['x','y']:
            table[('A',token)] = {letter: .2 for letter in 'abcde'}
        calls = []
        def model(prefix):
            self.assertNotIn(EOS, prefix)
            calls.append(prefix)
            return table.get(prefix, {EOS: 1.0})
        result = self.ns['beam_search'](model, 2, 5)
        self.assertEqual(result['tokens'], (EOS,))
        self.assertAlmostEqual(exp(result['log_probability']), .1)
        self.assertIn(('A','x'), calls)
        self.assertIn(('A','y'), calls)
        self.assertFalse(result['hit_limit'])

    def test_zero_eos_ties_and_length_limits(self):
        run = self.ns['beam_search']
        for limit in [0, 1, 3]:
            result = run(lambda _: {'x': 1.0, EOS: 0.0}, 2, limit)
            self.assertEqual(result, {'tokens': ('x',)*limit, 'log_probability': 0.0,
                                     'status': 'truncated', 'hit_limit': True})
        result = run(lambda _: {EOS: 1.0}, 2, 1)
        self.assertEqual(result['tokens'], (EOS,))
        self.assertEqual(result['status'], 'complete')
        self.assertFalse(result['hit_limit'])
        # A completed answer and a live alternative at the cap are distinct facts.
        result = run(lambda _: {EOS: .1, 'x': .9}, 2, 1)
        self.assertEqual(result['tokens'], (EOS,))
        self.assertEqual(result['status'], 'complete')
        self.assertTrue(result['hit_limit'])
        for row in [{'b': .5, 'a': .5}, {'a': .5, 'b': .5}]:
            self.assertEqual(run(self.ns['table_model']({(): row}), 1)['tokens'], ('a',EOS))
        self.assertEqual(run(lambda _: {'x': 1-5e-13}, 1, 1)['log_probability'], 0.0)

    def test_invalid_budgets_and_queried_distributions(self):
        run = self.ns['beam_search']
        for width in [0, -1, 1.5, True]:
            with self.assertRaises(ValueError): run(lambda _: {EOS: 1.0}, width, 1)
        for limit in [-1, 1.5, True]:
            with self.assertRaises(ValueError): run(lambda _: {EOS: 1.0}, 1, limit)
        invalid = [{}, [], {'': 1.0}, {1: 1.0}, {'x': True}, {'x': -1}, {'x': 1.1},
                   {'x': float('nan')}, {'x': float('inf')}, {'x': .2}, {'x': '1'},
                   {'x': 1-2e-12}, {'x': 0.0}, {'x': 10**400}]
        for row in invalid:
            with self.subTest(row=row), self.assertRaises(ValueError):
                run(lambda _, row=row: row, 2, 1)


if __name__ == '__main__':
    unittest.main()
