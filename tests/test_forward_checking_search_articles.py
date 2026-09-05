"""Exhaustive witnesses plus a separate event/trail auditor for forward checking."""
import contextlib
import io
from itertools import combinations, permutations, product
from pathlib import Path
import random
import re
import unittest


def example():
    from test_sample_articles import example as published
    return published('forward-checking')


def exhaustive(domains, constraints, order=None):
    names = tuple(domains) if order is None else tuple(order)
    answers = []
    for values in product(*(domains[x] for x in names)):
        a = dict(zip(names, values))
        if all(tuple(a[x] for x in scope) in rows for scope, rows in constraints):
            answers.append(a)
    return answers


def audit(test, result, domains, constraints):
    """Replay observable mutations and validate each deletion from original rules."""
    live = {x: set(d) for x, d in domains.items()}
    initial = {x: set(d) for x, d in domains.items()}
    stack, removed, assigned, found = [], [], {}, []
    for event in result['events']:
        action, depth, *args = event
        if action == 'assign':
            x, v = args
            test.assertEqual(depth, len(stack))
            test.assertNotIn(x, assigned)
            test.assertIn(v, live[x])
            stack.append((x, v, len(removed), {y: set(d) for y, d in live.items()}))
            assigned[x] = v
            for scope, rows in constraints:
                if set(scope) <= assigned.keys():
                    test.assertIn(tuple(assigned[y] for y in scope), rows)
        elif action == 'prune':
            y, w = args
            x, v, _, _ = stack[-1]
            test.assertEqual(depth, len(stack)-1)
            test.assertNotIn(y, assigned)
            test.assertIn(w, live[y])
            pair = {x: v, y: w}
            violated = [tuple(pair[z] for z in scope) not in rows
                        for scope, rows in constraints if set(scope) == {x, y}]
            test.assertTrue(any(violated))
            live[y].remove(w)
            removed.append((y, w))
        elif action == 'restore':
            y, w = args
            test.assertEqual(depth, len(stack)-1)
            test.assertEqual(removed.pop(), (y, w))
            test.assertNotIn(w, live[y])
            live[y].add(w)
        elif action == 'unassign':
            x, v = args
            old_x, old_v, mark, before = stack.pop()
            test.assertEqual((x, v), (old_x, old_v))
            test.assertEqual(len(removed), mark)
            test.assertEqual(live, before)
            test.assertEqual(assigned.pop(x), v)
        elif action == 'wipeout':
            test.assertFalse(live[args[0]])
        elif action == 'filtered':
            # Surviving future values are compatible with every assigned neighbor.
            for scope, rows in constraints:
                past = [x for x in scope if x in assigned]
                if len(past) == 1:
                    y = next(x for x in scope if x not in assigned)
                    for w in live[y]:
                        candidate = assigned | {y: w}
                        test.assertIn(tuple(candidate[x] for x in scope), rows)
        elif action == 'solution':
            test.assertEqual(len(assigned), len(domains))
            test.assertTrue(all(tuple(assigned[x] for x in scope) in rows
                                for scope, rows in constraints))
            found.append(assigned.copy())
        else:
            test.fail('unexpected event '+str(event))
    test.assertFalse(stack or removed or assigned)
    test.assertEqual(live, initial)
    test.assertEqual(result['domains_after'], {x: frozenset(d) for x, d in domains.items()})
    test.assertEqual(result['trail_size'], 0)
    test.assertEqual(result['assignment_after'], {})
    test.assertEqual(result['deletions'], result['restorations'])
    test.assertEqual(found, result['solutions'])
    test.assertEqual(sum(e[0] == 'assign' for e in result['events']), result['attempts'])


class ForwardCheckingChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns = example()
        cls.solve = staticmethod(cls.ns['forward_check'])

    def test_chain_filtering_is_not_arc_consistency(self):
        ds, rs = self.ns['DOMAINS'], self.ns['CONSTRAINTS']
        result = self.solve(ds, rs, first=True, trace=True)
        self.assertEqual((result['status'], result['solutions']),
                         ('found', [{'A': 1, 'B': 0, 'C': 1}]))
        self.assertEqual(tuple(result[k] for k in ('attempts','checks','deletions','restorations')), (5,6,3,3))
        self.assertEqual(result['events'][:3],
                         (('assign',0,'A',0), ('prune',0,'B',0), ('filtered',0,'A')))
        self.assertIn(('prune',1,'C',1), result['events'])
        self.assertIn(('wipeout',1,'C'), result['events'])
        audit(self, result, ds, rs)

    def test_budget_found_and_exhausted_boundaries_restore_domains(self):
        ds, rs = self.ns['DOMAINS'], self.ns['CONSTRAINTS']
        for budget in range(8):
            for first in (False, True):
                result = self.solve(ds, rs, budget=budget, first=first, trace=True)
                self.assertEqual(result['status'], 'budget' if budget < 5 else 'found' if first else 'exhausted')
                self.assertEqual(result['attempts'], min(budget, 5))
                self.assertEqual(len(result['solutions']), int(budget >= 5))
                audit(self, result, ds, rs)
        # Exhaustion can occur exactly at the cap: there is no untried candidate.
        result = self.solve({'X': (0,)}, (), budget=1, trace=True)
        self.assertEqual((result['status'], result['solutions']), ('exhausted', [{'X': 0}]))
        audit(self, result, {'X': (0,)}, ())

    def test_all_four_vertex_two_color_graphs_and_orders(self):
        names = ('A','B','C','D')
        edges = list(combinations(names, 2))
        ds = {x: (0,1) for x in names}
        checked = 0
        for mask in range(64):
            selected = [edge for i, edge in enumerate(edges) if mask & (1 << i)]
            rs = [(edge, ((0,1),(1,0))) for edge in selected]
            # Independent graph-color oracle reads edges, not relation tables.
            expected = {tuple((bits >> i) & 1 for i in range(4)) for bits in range(16)
                        if all(((bits >> names.index(x)) ^ (bits >> names.index(y))) & 1
                               for x,y in selected)}
            for order in permutations(names):
                result = self.solve(ds, rs, order=order)
                self.assertEqual(result['status'], 'exhausted')
                self.assertEqual({tuple(a[x] for x in names) for a in result['solutions']}, expected)
                self.assertEqual(len(result['solutions']), len(expected))
                checked += 1
        self.assertEqual(checked,1536)

    def test_direction_parallel_constraints_and_intersection(self):
        ds = {'X': (0,1,2), 'Y': (0,1,2)}
        rng = random.Random(903051)
        universe = tuple(product(range(3), repeat=2))
        for _ in range(120):
            r1 = tuple(row for row in universe if rng.randrange(2))
            r2 = tuple(row for row in universe if rng.randrange(2))
            constraints = ((('X','Y'),r1),(('Y','X'),r2))
            merged = tuple((x,y) for x,y in r1 if (y,x) in r2)
            for order in (('X','Y'),('Y','X')):
                result = self.solve(ds, constraints, order=order, trace=True)
                self.assertEqual(result['solutions'], exhaustive(ds,constraints,order))
                single = self.solve(ds, ((('X','Y'),merged),), order=order, trace=True)
                self.assertEqual(result, single)
                audit(self,result,ds,constraints)
        impossible = ((('X','Y'),((0,0),(1,1),(2,2))),
                      (('Y','X'),tuple((a,b) for a,b in universe if a != b)))
        self.assertEqual(self.solve(ds, impossible)['solutions'], [])

    def test_random_models_and_budget_prefixes_with_trail_audit(self):
        rng = random.Random(903052)
        calls = 0
        for _ in range(120):
            n = rng.randrange(5)
            ds = {f'V{i}': tuple(range(rng.randrange(4))) for i in range(n)}
            names = tuple(ds)
            constraints = []
            for _ in range(rng.randrange(6) if n >= 2 else 0):
                scope = tuple(rng.sample(names,2))
                allowed = tuple(row for row in product(*(ds[x] for x in scope)) if rng.randrange(2))
                constraints.append((scope,allowed))
            order = tuple(rng.sample(names,n))
            exact = exhaustive(ds,constraints,order)
            for first,budget in product((False,True),(0,1,4,None)):
                result = self.solve(ds,constraints,order,budget,first,True)
                audit(self,result,ds,constraints)
                self.assertEqual(result['solutions'], exact[:len(result['solutions'])])
                if result['status'] == 'exhausted':
                    self.assertEqual(result['solutions'],exact)
                elif result['status'] == 'found':
                    self.assertTrue(first)
                    self.assertEqual(result['solutions'],exact[:1])
                    self.assertEqual(len(result['solutions']),1)
                else:
                    self.assertEqual(result['status'],'budget')
                    self.assertEqual(result['attempts'],budget)
                calls += 1
        self.assertEqual(calls,960)

    def test_empty_models_no_root_propagation_and_nonmutation(self):
        for first in (False,True):
            empty = self.solve({},(),budget=0,first=first,trace=True)
            self.assertEqual((empty['status'],empty['solutions'],empty['attempts']),
                             ('found' if first else 'exhausted',[{}],0))
            audit(self,empty,{},())
            ds = {'X': (), 'Y': (0,1)}
            result = self.solve(ds,(),budget=0,first=first,trace=True)
            self.assertEqual((result['status'],result['solutions'],result['attempts']),('exhausted',[],0))
            audit(self,result,ds,())
        ds, rs = {'X': (1,0), 'Y': (2,1)}, [(('Y','X'),[(1,0),(2,1)])]
        original = repr((ds,rs))
        result = self.solve(ds,rs,trace=True)
        self.assertEqual(repr((ds,rs)),original)
        self.assertEqual(result['solutions'], [{'X':1,'Y':2},{'X':0,'Y':1}])
        self.assertEqual(result, self.solve(ds,rs,trace=True))
        result['solutions'][0]['X'] = 999
        self.assertEqual(self.solve(ds,rs)['solutions'], exhaustive(ds,rs))
        impossible = self.solve({'X':(0,), 'Y':(0,)}, ((('X','Y'),()),), budget=0,trace=True)
        self.assertEqual((impossible['status'],impossible['checks'],impossible['events']),('budget',0,()))

    def test_validation_and_binary_only_contract(self):
        ds = {'X':(0,1),'Y':(0,1)}
        bad_domains = [[], {'':(0,)}, {'X':[0]}, {'X':(True,)}, {'X':(0,0)}]
        for domain in bad_domains:
            with self.assertRaises(ValueError): self.solve(domain,())
        for scope, rows in [((),((),)), (('X',),((0,),)), (('X','Y','Z'),()),
                            (('X','X'),()), (('X','Z'),()), ('XY',()),
                            (('X','Y'),((0,2),)), (('X','Y'),((True,0),)),
                            (('X','Y'),([0,1],))]:
            with self.assertRaises(ValueError): self.solve(ds,((scope,rows),))
        for kwargs in [dict(order=('X','X')),dict(order=('X',)),dict(order=([],)),
                       dict(budget=-1),dict(budget=True),dict(first=1),dict(trace=1)]:
            with self.assertRaises(ValueError): self.solve(ds,(),**kwargs)

    def test_bilingual_code_math_anchors_and_answers(self):
        folder=Path(__file__).parent
        if not (folder/'en.mdx').exists():
            if (folder/'example.py').exists(): self.skipTest('MDX drafts not assembled yet')
            folder=folder.parent/'src/content/articles'
            paths=[folder/locale/'forward-checking.mdx' for locale in ('en','zh')]
        else: paths=[folder/f'{locale}.mdx' for locale in ('en','zh')]
        texts=[p.read_text() for p in paths]
        for pattern in (r'```python\n([\s\S]*?)```',r'\$\$([\s\S]*?)\$\$'):
            self.assertEqual(*[re.findall(pattern,t) for t in texts])
        for text in texts:
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',text),
                             ['intuition','theory','implementation','limitations','exercises','research'])
        self.assertEqual(texts[0].count('<strong>Answer:</strong>'),4)
        self.assertEqual(texts[1].count('<strong>答案：</strong>'),4)


if __name__=='__main__': unittest.main()
