"""Independent finite-model and certificate checks for the forward chaining chapter."""
import contextlib
import copy
import io
import itertools
import json
from pathlib import Path
import random
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
TOPIC = 'forward-chaining'


def program():
    article = ROOT / 'src/content/articles/en' / (TOPIC + '.mdx')
    code = re.search(r'```python\n(.*?)\n```', article.read_text(), re.S)[1]
    namespace = {'__name__': 'article_test'}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(code, TOPIC, 'exec'), namespace)
    return namespace['forward_chain']


def worlds(facts, rules, atoms):
    # Semantic reference: enumerate interpretations, never propagate a rule.
    models = []
    for mask in range(1 << len(atoms)):
        truth = {p for i, p in enumerate(atoms) if mask >> i & 1}
        if set(facts) <= truth and all(not set(body) <= truth or head in truth
                                       for body, head in rules):
            models.append(truth)
    return models


def event_oracle(facts, rules, query, cap):
    # Re-scan all bodies after each event. No dependency index or counters.
    norm = [(tuple(dict.fromkeys(body)), head) for body, head in rules]
    known, proof, fired, processed = [], [], [], []

    def add(head, idx, body):
        if head not in known:
            known.append(head)
            proof.append((head, idx, body))

    for head in facts:
        add(head, None, ())
    for i, (body, head) in enumerate(norm):
        if not body:
            fired.append(i)
            add(head, i, body)
    pos = 0
    while pos < len(known) and (cap is None or pos < cap):
        p = known[pos]
        processed.append(p)
        pos += 1
        for i, (body, head) in enumerate(norm):
            if i not in fired and set(body) <= set(processed):
                fired.append(i)
                add(head, i, body)
    done = pos == len(known)
    return {'status': 'ENTAILED' if query in known else 'NOT_ENTAILED' if done else 'UNKNOWN',
            'complete': done, 'known': tuple(known), 'processed': tuple(processed),
            'pending': tuple(known[pos:]), 'remaining': tuple(len(set(b)-set(processed)) for b, h in norm),
            'fired': tuple(fired), 'visits': sum(len(set(b)&set(processed)) for b, h in norm),
            'proof': tuple(proof)}


class ForwardChainingArticleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.solve = staticmethod(program())

    def assert_certificate(self, facts, rules, result):
        established = set()
        for p, rid, parents in result['proof']:
            self.assertNotIn(p, established)
            if rid is None:
                self.assertIn(p, facts)
                self.assertEqual(parents, ())
            else:
                body, head = rules[rid]
                self.assertEqual(p, head)
                self.assertEqual(parents, tuple(dict.fromkeys(body)))
                self.assertTrue(set(parents) <= established)
            established.add(p)
        self.assertEqual(established, set(result['known']))
        self.assertEqual(tuple(p for p, _, _ in result['proof']), result['known'])
        self.assertEqual(result['known'], result['processed'] + result['pending'])
        self.assertEqual(len(result['known']), len(established))

    def test_all_two_atom_rule_sets_and_budget_events(self):
        atoms = ('a', 'b')
        bodies = [tuple(p for j, p in enumerate(atoms) if i >> j & 1) for i in range(4)]
        ruleset = [(b, h) for b in bodies for h in atoms]
        for rmask in range(256):
            rules = [r for j, r in enumerate(ruleset) if rmask >> j & 1]
            for facts in bodies:
                models = worlds(facts, rules, atoms)
                least = set.intersection(*models)
                for q in (*atoms, 'fresh'):
                    result = self.solve(facts, rules, q)
                    self.assertTrue(result['complete'])
                    self.assertEqual(set(result['known']), least)
                    self.assertIn(least, models)
                    self.assertEqual(result['status'], 'ENTAILED' if q in least else 'NOT_ENTAILED')
                    self.assert_certificate(facts, rules, result)
                    for cap in range(4):
                        self.assertEqual(self.solve(facts, rules, q, cap), event_oracle(facts, rules, q, cap))

    def test_three_atom_semantics_and_least_model_counterexamples(self):
        atoms = ('a', 'b', 'c')
        bodies = [tuple(p for j, p in enumerate(atoms) if i >> j & 1) for i in range(8)]
        pool = [(b, h) for b in bodies for h in atoms]
        programs = [()] + [(r,) for r in pool] + list(itertools.combinations(pool, 2))
        for rules in programs:
            for facts in bodies:
                models = worlds(facts, rules, atoms)
                self.assertTrue(models)  # All-true is a model of every definite program.
                common = set.intersection(*models)
                got = self.solve(facts, rules, 'fresh')
                self.assertEqual(set(got['known']), common)
                self.assertTrue(all(common <= model for model in models))
                self.assertIn(common, models)
                self.assert_certificate(facts, rules, got)

    def test_random_prefixes_order_and_input_preservation(self):
        rng = random.Random(1977)
        atoms = list('abcde')
        for _ in range(500):
            facts = rng.choices(atoms, k=rng.randrange(7))
            rules = [(rng.choices(atoms, k=rng.randrange(6)), rng.choice(atoms))
                     for _ in range(rng.randrange(12))]
            snapshot = copy.deepcopy((facts, rules))
            models = worlds(facts, rules, atoms)
            least = set.intersection(*models)
            old = set()
            for cap in range(7):
                q = rng.choice(atoms + ['fresh'])
                got = self.solve(facts, rules, q, cap)
                self.assertEqual(got, event_oracle(facts, rules, q, cap))
                self.assertTrue(old <= set(got['known']) <= least)
                old = set(got['known'])
                self.assert_certificate(facts, rules, got)
            shuffled = list(rules)
            rng.shuffle(shuffled)
            full = self.solve(list(reversed(facts)), shuffled, 'fresh')
            self.assertEqual(set(full['known']), least)
            self.assertEqual((facts, rules), snapshot)

    def test_fulfillment_example_and_budget_statuses(self):
        facts = ('order', 'stock')
        rules = [(('order', 'stock'), 'packed'), (('packed', 'label'), 'ready'),
                 (('ready',), 'notified'), (('notified',), 'ready'), ((), 'label'),
                 (('manual',), 'ready'), (('ready',), 'ready')]
        for cap, status, done, pops, visits in [
                (0, 'UNKNOWN', False, 0, 0), (2, 'UNKNOWN', False, 2, 2),
                (4, 'UNKNOWN', False, 4, 4), (5, 'ENTAILED', False, 5, 6),
                (6, 'ENTAILED', True, 6, 7)]:
            got = self.solve(facts, rules, 'notified', cap)
            self.assertEqual((got['status'], got['complete'], len(got['processed']), got['visits']),
                             (status, done, pops, visits))
        result = self.solve(facts, rules, 'manual')
        self.assertEqual(result['fired'], (4, 0, 1, 2, 6, 3))
        self.assertEqual(result['remaining'], (0, 0, 0, 0, 0, 1, 0))
        self.assertEqual(len(worlds(facts, rules, ('order','stock','packed','ready','notified','label','manual'))), 2)
        self.assertEqual(set(self.solve(('order',), rules, 'notified')['known']), {'order', 'label'})
        self.assertEqual(self.solve(facts, rules, 'label', 0)['status'], 'ENTAILED')
        self.assertEqual(self.solve(facts, rules, 'manual', 5)['status'], 'UNKNOWN')

    def test_cycles_duplicates_and_empty_language(self):
        cycle = [(('a',), 'b'), (('b',), 'a'), (('a',), 'a')]
        self.assertEqual(self.solve([], cycle, 'a')['known'], ())
        self.assertEqual(self.solve(['a'], cycle, 'b')['known'], ('a', 'b'))
        duplicate = self.solve(['a', 'a'], [(('a', 'a'), 'b'), (('a',), 'b')], 'b')
        self.assertEqual((duplicate['known'], duplicate['visits'], duplicate['fired']),
                         (('a', 'b'), 2, (0, 1)))
        no_rules = self.solve(['a'], [], 'b', 0)
        self.assertEqual((no_rules['status'], no_rules['complete']), ('UNKNOWN', False))
        self.assertEqual(self.solve([], [], 'b', 0)['status'], 'NOT_ENTAILED')
        names = self.solve(['not a', 'A', 'a b'], [(('A',), 'a')], 'a')
        self.assertEqual(set(names['known']), {'not a', 'A', 'a b', 'a'})

    def test_invalid_inputs_and_no_boolean_budget(self):
        invalid = [('', [], 'q', None), (set(), [], 'q', None),
                   ([True], [], 'q', None), ([0], [], 'q', None),
                   ([], {}, 'q', None), ([], ['ab'], 'q', None),
                   ([], [((),)], 'q', None), ([], [('a', 'b')], 'q', None),
                   ([], [(([1]), 'b')], 'q', None), ([], [((), '')], 'q', None),
                   ([], [], '', None), ([], [], True, None),
                   ([], [], 'q', True), ([], [], 'q', -1), ([], [], 'q', 1.0)]
        for args in invalid:
            with self.assertRaises(ValueError, msg=repr(args)):
                self.solve(*args)

    def test_linear_work_bound_on_reverse_order_chain(self):
        for n in (0, 1, 2, 10, 100, 500):
            facts = ['p0']
            rules = [((f'p{i}',), f'p{i+1}') for i in reversed(range(n))]
            got = self.solve(facts, rules, f'p{n}')
            self.assertEqual((len(got['processed']), got['visits'], len(got['fired'])), (n+1,n,n))
            self.assert_certificate(facts, rules, got)

    def test_bilingual_structure_and_code_identity(self):
        directory = ROOT / 'src/content/articles'
        paths = [directory / lang / (TOPIC + '.mdx') for lang in ('en', 'zh')]
        bodies = [p.read_text() for p in paths]
        codes = [re.search(r'```python\n(.*?)\n```', x, re.S)[1] for x in bodies]
        self.assertEqual(*codes)
        for body in bodies:
            fm = json.loads(body.split('---', 2)[1])
            self.assertEqual(fm['topic'], TOPIC)
            self.assertEqual(fm['kind'], 'concept')
            self.assertEqual(fm['review'], 'checked')
            self.assertGreaterEqual(len(fm['sources']), 2)
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"', body),
                             ['intuition','theory','implementation','experiment','limitations','exercises','research'])
            self.assertEqual(body.count('<details>'), 4)
            self.assertGreaterEqual(len(re.findall(r'^\$\$.+\$\$$', body, re.M)), 3)


if __name__ == '__main__':
    unittest.main()
