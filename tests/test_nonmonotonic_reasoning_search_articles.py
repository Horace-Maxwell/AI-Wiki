"""Independent model truth + all well-founded support orders, not GL iteration."""
from pathlib import Path
from itertools import combinations, permutations, product
import contextlib, copy, io, random, re, unittest


def code_text():
    p=Path(__file__).resolve().parents[1]/'src/content/articles/en/nonmonotonic-reasoning.mdx'
    return re.search(r'```python\n([\s\S]*?)```',p.read_text())[1]


def example():
    ns = {'__name__': 'check'}
    exec(code_text(), ns)
    return ns


def subsets(items):
    return [frozenset(group) for k in range(len(items) + 1)
            for group in combinations(items, k)]


def support_order_reference(atoms, rules):
    """An original-rule model with a strictly earlier support for each true atom."""
    result = set()
    for candidate in subsets(atoms):
        if any(set(pos) <= candidate and not (set(neg) & candidate)
               and (head is None or head not in candidate)
               for head, pos, neg in rules):
            continue
        for order in permutations(candidate):
            rank = {atom: i for i, atom in enumerate(order)}
            if all(any(head == atom and not (set(neg) & candidate)
                       and all(body in rank and rank[body] < rank[atom] for body in pos)
                       for head, pos, neg in rules) for atom in order):
                result.add(candidate)
                break
    return result


class NonmonotonicChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.solve = staticmethod(example()['stable_models'])

    def compare(self, atoms, rules, audit=False):
        result = self.solve(atoms, rules, audit=audit)
        wanted = support_order_reference(atoms, rules)
        self.assertEqual({frozenset(m) for m in result['models']}, wanted)
        self.assertEqual(len(result['models']), len(wanted))
        self.assertEqual(result['status'], 'models' if wanted else 'no-stable-model')
        self.assertEqual(result['candidates'], 2 ** len(atoms))
        self.assertTrue(result['candidates'] <= result['rounds'] <=
                        result['candidates'] * (len(atoms) + 1))
        if wanted:
            self.assertEqual(set(result['credulous']), {a for a in atoms if any(a in m for m in wanted)})
            self.assertEqual(set(result['skeptical']), {a for a in atoms if all(a in m for m in wanted)})
        else:
            self.assertIsNone(result['credulous'])
            self.assertIsNone(result['skeptical'])
        if audit:
            self.assertEqual(len(result['audit']), result['candidates'])
            self.assertEqual(result['rounds'], sum(len(r['layers']) + 1 for r in result['audit']))
            self.assertEqual(result['derivations'], sum(len(r['closure']) for r in result['audit']))
            for row in result['audit']:
                candidate = set(row['candidate'])
                kept = tuple(i for i, (_, _, neg) in enumerate(rules) if not candidate.intersection(neg))
                self.assertEqual(row['kept'], kept)
                seen = set()
                for layer in row['layers']:
                    new = set(layer)
                    self.assertTrue(new and not new.intersection(seen))
                    for atom in new:
                        self.assertTrue(any(rules[i][0] == atom and set(rules[i][1]) <= seen for i in kept))
                    # No eligible head is postponed to a later synchronous layer.
                    self.assertTrue(all(h is None or not set(p) <= seen or h in seen | new
                                        for i in kept for h, p, _ in (rules[i],)))
                    seen.update(new)
                self.assertEqual(seen, set(row['closure']))
                self.assertTrue(all(h is None or not set(p) <= seen or h in seen
                                    for i in kept for h, p, _ in (rules[i],)))
                self.assertEqual(row['violated'], tuple(i for i in kept
                    if rules[i][0] is None and set(rules[i][1]) <= seen))
                self.assertEqual(row['stable'], frozenset(candidate) in wanted)
        else:
            self.assertEqual(result['audit'], ())
        return result

    def test_archive_retraction_and_counts(self):
        atoms = ('record', 'indexed', 'release', 'blocked', 'hold')
        rules = (('record', (), ()), ('indexed', ('record',), ('blocked',)),
                 ('release', ('indexed',), ('hold',)))
        before = self.compare(atoms, rules, True)
        after = self.compare(atoms, rules + (('hold', (), ()),), True)
        self.assertEqual(before['models'], (('record', 'indexed', 'release'),))
        self.assertEqual(after['models'], (('record', 'indexed', 'hold'),))
        self.assertEqual((before['candidates'], before['rounds'], before['derivations']), (32, 88, 56))
        self.assertEqual((after['candidates'], after['rounds'], after['derivations']), (32, 88, 88))
        self.assertTrue(self.solve(atoms, rules, 'release')['query']['skeptical'])
        self.assertFalse(self.solve(atoms, rules + (('hold', (), ()),), 'release')['query']['credulous'])
        self.assertEqual(self.compare(atoms, rules + (('blocked', (), ()),), True)['models'], (('record', 'blocked'),))

    def test_two_models_exact_trace_and_constraint(self):
        atoms = ('local', 'remote')
        rules = (('local', (), ('remote',)), ('remote', (), ('local',)))
        result = self.compare(atoms, rules, True)
        self.assertEqual(result['models'], (('remote',), ('local',)))
        self.assertEqual(result['query'], None)
        self.assertEqual(self.solve(atoms, rules, 'local')['query'],
                         {'atom': 'local', 'credulous': True, 'skeptical': False})
        self.assertEqual([r['kept'] for r in result['audit']], [(0, 1), (1,), (0,), ()])
        self.assertEqual([r['layers'] for r in result['audit']],
                         [(('local', 'remote'),), (('remote',),), (('local',),), ()])
        self.assertEqual((result['candidates'], result['rounds'], result['derivations']), (4, 7, 4))
        filtered = self.compare(atoms, rules + ((None, ('remote',), ()),), True)
        self.assertEqual(filtered['models'], (('local',),))
        # A constraint alone does not support local.
        self.assertEqual(self.compare(atoms, ((None, (), ('local',)),))['models'], ())

    def test_odd_cycle_and_zero_models_are_not_empty_model(self):
        result = self.compare(('ready',), (('ready', (), ('ready',)),), True)
        self.assertEqual(result['status'], 'no-stable-model')
        self.assertEqual(self.solve(('ready',), (('ready', (), ('ready',)),), 'ready')['query'],
                         {'atom': 'ready', 'credulous': None, 'skeptical': None})
        self.assertEqual(self.compare((), ())['models'], ((),))
        self.assertEqual(self.compare((), ((None, (), ()),))['models'], ())
        self.assertEqual(self.compare(('p',), ())['models'], ((),))
        # This head and body look negative to a reader, but are just atom strings.
        signed = (('p', (), ()), ('not p', (), ()))
        self.assertEqual(self.compare(('p', 'not p'), signed)['models'], (('p', 'not p'),))
        self.assertEqual(self.compare(('p', 'not p'), signed + ((None, ('p', 'not p'), ()),))['models'], ())

    def test_positive_cycles_and_duplicate_bodies(self):
        cycle = (('a', ('b',), ()), ('b', ('a',), ()))
        self.assertEqual(self.compare(('a', 'b'), cycle, True)['models'], ((),))
        self.assertEqual(self.compare(('a', 'b'), cycle + (('a', (), ()),), True)['models'], (('a', 'b'),))
        repeated = (('a', (), ()), ('b', ('a', 'a'), ('c', 'c')), ('b', ('a',), ('c',)))
        self.assertEqual(self.compare(('a', 'b', 'c'), repeated, True)['models'], (('a', 'b'),))
        contradiction = (('b', ('a',), ('a',)),)
        self.assertEqual(self.compare(('a', 'b'), contradiction, True)['models'], ((),))

    def test_exhaustive_all_one_atom_programs(self):
        pool = [(h, p, n) for h in (None, 'a') for p in ((), ('a',)) for n in ((), ('a',))]
        for selected in subsets(tuple(range(len(pool)))):
            self.compare(('a',), tuple(pool[i] for i in sorted(selected)), True)

    def test_exhaustive_two_atom_rule_families(self):
        bodies = ((), ('a',), ('b',), ('a', 'b'))
        pool = [(h, p, n) for h in (None, 'a', 'b') for p in bodies for n in bodies]
        for length in range(3):
            for rules in combinations(pool, length):
                self.compare(('a', 'b'), rules, True)
        short = [(h, p, n) for h in (None, 'a', 'b') for p in bodies[:3] for n in bodies[:3]]
        for length in range(4):
            for rules in combinations(short, length):
                self.compare(('a', 'b'), rules, True)

    def test_seeded_mixed_programs_renaming_and_order(self):
        rng = random.Random(19880905)
        for i in range(650):
            atoms = tuple('abcde'[:rng.randrange(6)])
            body = lambda: tuple(rng.choice(atoms) for _ in range(rng.randrange(5))) if atoms else ()
            rules = tuple((rng.choice((None,) + atoms), body(), body()) for _ in range(rng.randrange(11)))
            original = self.compare(atoms, rules, True)
            if i < 200:
                rename = {a: f'原子/{len(atoms)-j}:not {a}' for j, a in enumerate(atoms)}
                renamed = tuple((None if h is None else rename[h], tuple(rename[x] for x in p), tuple(rename[x] for x in n))
                                for h, p, n in reversed(rules))
                other = self.solve(tuple(rename[a] for a in reversed(atoms)), renamed)
                self.assertEqual({frozenset(rename[a] for a in m) for m in original['models']},
                                 {frozenset(m) for m in other['models']})
                self.assertEqual(original['rounds'], other['rounds'])
                self.assertEqual(original['derivations'], other['derivations'])
            for atom in atoms:
                answer = self.solve(atoms, rules, atom)['query']
                self.assertEqual(answer['credulous'], None if not original['models'] else atom in original['credulous'])
                self.assertEqual(answer['skeptical'], None if not original['models'] else atom in original['skeptical'])

    def test_input_boundary_and_isolation(self):
        bad = [dict(atoms='a', rules=[]), dict(atoms=['a', 'a'], rules=[]),
               dict(atoms=[''], rules=[]), dict(atoms=[True], rules=[]),
               dict(atoms=['a'], rules='a'), dict(atoms=['a'], rules=[('a', ())]),
               dict(atoms=['a'], rules=[(True, (), ())]), dict(atoms=['a'], rules=[('b', (), ())]),
               dict(atoms=['a'], rules=[('a', 'a', ())]), dict(atoms=['a'], rules=[('a', (False,), ())]),
               dict(atoms=['a'], rules=[('a', (), ('b',))]), dict(atoms=['a'], rules=[], query='b'),
               dict(atoms=['a'], rules=[], query=False), dict(atoms=[], rules=[], audit=1)]
        for kwargs in bad:
            with self.assertRaises(ValueError):self.solve(**kwargs)
        atoms = ['a', 'b']; rules = [['a', [], []], ['b', ['a'], []]]
        original = copy.deepcopy((atoms, rules))
        result = self.solve(atoms, rules, audit=True)
        self.assertEqual((atoms, rules), original)
        rules[0][0] = 'b'; rules[1][1].append('b')
        self.assertEqual(result['models'], (('a', 'b'),))
        result['audit'][0]['stable'] = 'mutated returned record'
        self.assertEqual(self.solve(*original)['models'], (('a', 'b'),))
        larger = self.solve(('a', 'b', 'unused'), original[1])
        self.assertEqual(larger['models'], (('a', 'b'),))
        self.assertEqual(larger['candidates'], 8)

    def test_complete_bilingual_code_equations_and_demo(self):
        p=Path(__file__).resolve().parents[1]/'src/content/articles'
        en=(p/'en/nonmonotonic-reasoning.mdx').read_text();zh=(p/'zh/nonmonotonic-reasoning.mdx').read_text()
        code = lambda text: re.search(r'```python\n([\s\S]*?)```', text)[1]
        self.assertEqual(code(en), code(zh))
        self.assertEqual(re.findall(r'\$\$([^\n]+)\$\$', en), re.findall(r'\$\$([^\n]+)\$\$', zh))
        for text in (en, zh):
            for cost in ('$O(2^n(n+1)s)$', '$O(s+k(n+1))$', '$O(2^n(n+r+1))$'):
                self.assertIn(cost, text)
            self.assertFalse(re.search(r'\$\$[^\n]+ +$', text, re.M))
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"', text),
                             ['intuition', 'theory', 'implementation', 'limitations', 'exercises', 'research'])
        output = io.StringIO()
        with contextlib.redirect_stdout(output):exec(code(en), {'__name__': '__main__'})
        self.assertIn("odd no-stable-model {'atom': 'ready', 'credulous': None, 'skeptical': None}", output.getvalue())


if __name__ == '__main__':
    unittest.main()
