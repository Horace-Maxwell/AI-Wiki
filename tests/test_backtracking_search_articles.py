"""Independent Cartesian-product and explicit-prefix oracles for backtracking."""
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from itertools import permutations, product
from pathlib import Path
import copy
import random
import re
import unittest

def load_example():
    from test_sample_articles import example as published
    return published('backtracking-csp')

NS=load_example()


def satisfied(partial, constraints):
    for scope, rows in constraints:
        if all(v in partial for v in scope) and tuple(partial[v] for v in scope) not in rows:
            return False
    return True


def explicit_events(domains, constraints, order):
    # Materialize every possible prefix, then sort its domain-index path as DFS order.
    events = []
    for depth in range(1, len(order)+1):
        for indices in product(*(range(len(domains[v])) for v in order[:depth])):
            assignment = {v: domains[v][i] for v, i in zip(order, indices)}
            parent = {v: assignment[v] for v in order[:depth-1]}
            if satisfied(parent, constraints):
                events.append((indices, assignment, satisfied(assignment, constraints)))
    return sorted(events, key=lambda row: row[0])


def full_solutions(domains, constraints):
    variables = tuple(domains)
    return {tuple(values) for values in product(*domains.values())
            if satisfied(dict(zip(variables, values)), constraints)}


class BacktrackingPrototypeChecks(unittest.TestCase):
    def test_schedule_all_orders_and_every_attempt_budget_against_prefix_set(self):
        domains, constraints = NS['DOMAINS'], NS['CONSTRAINTS']
        exact = full_solutions(domains, constraints)
        self.assertEqual(len(exact), 15)
        for order in permutations(domains):
            events = explicit_events(domains, constraints, order)
            for budget in range(len(events)+2):
                result = NS['backtrack'](domains, constraints, order, budget)
                expected = [assignment for path, assignment, valid in events[:budget]
                            if valid and len(path) == len(order)]
                self.assertEqual(result['solutions'], expected)
                self.assertEqual(result['attempts'], min(budget, len(events)))
                self.assertEqual(result['status'], 'exhausted' if budget >= len(events) else 'budget')
            actual = NS['backtrack'](domains, constraints, order)
            self.assertEqual({tuple(s[v] for v in domains) for s in actual['solutions']}, exact)

    def test_known_work_counts_and_first_solution_is_not_best_objective(self):
        run, d, c = NS['backtrack'], NS['DOMAINS'], NS['CONSTRAINTS']
        a, b = run(d, c), run(d, c, ('D', 'B', 'C', 'A'))
        self.assertEqual({k:v for k,v in a.items() if k!='solutions'},
                         dict(status='exhausted', attempts=34, checks=32, rejected=7, nodes=28))
        self.assertEqual((b['attempts'],b['checks'],b['rejected'],b['nodes']),(66,81,21,46))
        self.assertEqual(a['solutions'][0], dict(A=0,B=1,C=1,D=0))
        scores=[2*abs(s['B']-2)+s['D'] for s in a['solutions']]
        self.assertEqual((scores[0],min(scores),scores.count(0)),(2,0,3))
        attempts = Counter(len(path) for path,_,_ in explicit_events(d,c,tuple(d)))
        self.assertEqual(attempts,{1:2,2:6,3:8,4:18})
        # Full-assignment baseline short-circuits constraints in the same input order.
        checks=0
        for values in product(*d.values()):
            assignment=dict(zip(d,values))
            for scope,rows in c:
                checks+=1
                if tuple(assignment[v] for v in scope) not in rows:break
        self.assertEqual(checks,81)

    def test_all_binary_triangle_relations_with_every_variable_order(self):
        domains={v:(0,1) for v in 'ABC'}
        possible=list(product((0,1),repeat=2))
        tables=[tuple(row for i,row in enumerate(possible) if mask&(1<<i)) for mask in range(16)]
        for rows in product(tables,repeat=3):
            constraints=tuple(zip([('A','B'),('B','C'),('A','C')],rows))
            exact=full_solutions(domains,constraints)
            for order in permutations(domains):
                result=NS['backtrack'](domains,constraints,order)
                self.assertEqual(result['status'],'exhausted')
                self.assertEqual({tuple(s[v] for v in domains) for s in result['solutions']},exact)

    def test_random_higher_arity_relations_and_duplicate_rows(self):
        rng=random.Random(2609054)
        domains={v:(3,-2,7) for v in 'ABCD'}
        for _ in range(100):
            constraints=[]
            for _ in range(4):
                scope=tuple(rng.sample(list(domains),rng.randrange(1,5)))
                rows=[row for row in product(*(domains[v] for v in scope)) if rng.random()<.6]
                constraints.append((scope,rows+rows[:1]))
            before=copy.deepcopy((domains,constraints))
            exact=full_solutions(domains,constraints)
            result=NS['backtrack'](domains,constraints,tuple(reversed(domains)))
            self.assertEqual({tuple(s[v] for v in domains) for s in result['solutions']},exact)
            self.assertEqual((domains,constraints),before)
            if len(result['solutions'])>1:
                result['solutions'][0]['A']=999
                self.assertNotEqual(result['solutions'][1]['A'],999)

    def test_empty_domains_zero_variables_and_nullary_constraints(self):
        run=NS['backtrack']
        self.assertEqual(run({},[],budget=0)['solutions'],[{}])
        self.assertEqual(run({},[((),[()])],budget=0)['solutions'],[{}])
        self.assertEqual(run({},[((),[])],budget=0)['solutions'],[])
        for constraints in [[],[(('A',),[])],[((),[()])]]:
            result=run({'A':()},constraints,budget=0)
            self.assertEqual((result['status'],result['attempts'],result['solutions']),('exhausted',0,[]))
        result=run({'A':(0,)},[(('A',),[])],budget=0)
        self.assertEqual((result['status'],result['solutions']),('budget',[]))
        self.assertEqual(run({'A':(0,)},[(('A',),[])],budget=1)['status'],'exhausted')

    def test_partial_consistency_is_not_joint_extension_and_budget_is_not_unsat(self):
        domains={v:(0,1) for v in 'ABC'}
        relations=tuple((scope,((0,1),(1,0))) for scope in [('A','B'),('B','C'),('A','C')])
        self.assertTrue(satisfied({'A':0},relations))
        self.assertFalse(full_solutions(domains,relations))
        self.assertEqual(NS['backtrack'](domains,relations)['status'],'exhausted')
        bounded=NS['backtrack'](domains,relations,budget=1)
        self.assertEqual((bounded['status'],bounded['solutions']),('budget',[]))

    def test_bilingual_formulas_code_and_anchors(self):
        root=Path(__file__).resolve().parents[1]
        paths=[root/f'src/content/articles/{lang}/backtracking-csp.mdx' for lang in ('en','zh')]
        en,zh=[p.read_text() for p in paths]
        for pattern in [r'```python\n([\s\S]*?)```',r'\$\$([\s\S]*?)\$\$',r'<h2 id="([^"]+)"']:
            self.assertEqual(re.findall(pattern,en),re.findall(pattern,zh))
        self.assertEqual(re.findall(r'<h2 id="([^"]+)"',en),['intuition','theory','implementation','limitations','exercises','research'])

    def test_validation_preserves_model(self):
        run=NS['backtrack']
        for domains in [[],{1:(0,)},{'':(0,)},{'A':(True,)},{'A':(1,1)},{'A':(1.5,)}]:
            with self.assertRaises(ValueError):run(domains,[])
        for relation in [ (('B',),[(0,)]), (('A','A'),[(0,0)]), (('A',),[(0,1)]),
                          (('A',),[(True,)]), (('A',),[(1,)]), ((),[(0,)]) ]:
            with self.assertRaises(ValueError):run({'A':(0,)},[relation])
        for order in [(),('A','A'),('B',)]:
            with self.assertRaises(ValueError):run({'A':(0,)},[],order)
        for budget in [-1,True,1.5,'2']:
            with self.assertRaises(ValueError):run({},[],budget=budget)


if __name__=='__main__':unittest.main()
