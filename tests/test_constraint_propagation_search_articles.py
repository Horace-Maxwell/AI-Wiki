"""Extensional hull and synchronous-round oracles for interval propagation."""
import contextlib
import copy
import io
from itertools import permutations, product
from pathlib import Path
import random
import re
import unittest


def example():
    from test_sample_articles import example as published
    return published('constraint-propagation')


def holds(a,rule):
    k,x,y=rule[:3]
    return a[x]+rule[3]<=a[y] if k=='le' else a[x]!=a[y]


def solutions(box,rules):
    if box is None:return set()
    return {values for values in product(*(range(lo,hi+1) for lo,hi in box.values()))
            if all(holds(dict(zip(box,values)),r) for r in rules)}


def hull(box,rule):
    # Enumerate satisfying pairs, independently of the article's bound formulas.
    x,y=rule[1:3]
    rows=[(a,b) for a,b in product(range(box[x][0],box[x][1]+1),range(box[y][0],box[y][1]+1))
          if holds({x:a,y:b},rule)]
    if not rows:return None
    return {v:(min(row[j] for row in rows),max(row[j] for row in rows))
            for j,v in enumerate((x,y))}


def synchronous(box,rules):
    box=box.copy()
    if any(lo>hi for lo,hi in box.values()):return None
    while True:
        next_box=box.copy()
        for rule in rules:
            projection=hull(box,rule)
            if projection is None:return None
            for v,(lo,hi) in projection.items():
                a,b=next_box[v];next_box[v]=(max(lo,a),min(hi,b))
        if any(lo>hi for lo,hi in next_box.values()):return None
        if next_box==box:return box
        box=next_box


class ConstraintPropagationChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.ns=example()

    def test_each_operator_against_extensional_hull_and_idempotence(self):
        intervals=[(lo,hi) for lo in range(-2,3) for hi in range(lo,3)]
        rules=[('le','X','Y',c) for c in range(-2,3)]+[('ne','X','Y')]
        for a,b,r in product(intervals,intervals,rules):
            box={'X':a,'Y':b}
            actual=self.ns['revise'](box,r)
            self.assertEqual(actual,hull(box,r))
            if actual is not None:
                self.assertEqual(self.ns['revise'](actual,r),actual)
                self.assertEqual(solutions(box,[r]),solutions(actual,[r]))

    def test_operator_monotonicity_on_all_nested_small_boxes(self):
        intervals=[(lo,hi) for lo in range(-2,3) for hi in range(lo,3)]
        nested=[(small,big) for small,big in product(intervals,repeat=2)
                if big[0]<=small[0]<=small[1]<=big[1]]
        rules=[('le','X','Y',c) for c in range(-2,3)]+[('ne','X','Y')]
        for (sx,bx),(sy,by),r in product(nested,nested,rules):
            small=self.ns['revise']({'X':sx,'Y':sy},r)
            big=self.ns['revise']({'X':bx,'Y':by},r)
            if small is not None:
                self.assertIsNotNone(big)
                for v in small:self.assertTrue(big[v][0]<=small[v][0]<=small[v][1]<=big[v][1])

    def test_chain_counts_solutions_and_all_initial_orders(self):
        box,rules=self.ns['BOUNDS'],self.ns['RULES']
        expected={'A':(0,1),'B':(2,3),'C':(4,4),'D':(5,6)}
        before=solutions(box,rules)
        self.assertEqual(len(before),6)
        self.assertEqual(len(list(product(*(range(a,b+1) for a,b in box.values())))),343)
        self.assertEqual(len(list(product(*(range(a,b+1) for a,b in expected.values())))),8)
        for policy,order in product(('fifo','lifo'),permutations(range(3))):
            result=self.ns['propagate'](box,rules,policy,order)
            self.assertEqual((result['status'],result['bounds']),('fixedpoint',expected))
            self.assertEqual(solutions(result['bounds'],rules),before)
        for policy,changes in [('fifo',4),('lifo',3)]:
            result=self.ns['propagate'](box,rules,policy)
            self.assertEqual((result['calls'],result['changes']),(7,changes))

    def test_known_queue_sequences_and_budget_prefixes(self):
        original=self.ns['revise'];log=[]
        def spy(box,rule):
            out=original(box,rule);log.append((rule,box.copy(),out));return out
        self.ns['revise']=spy
        try:
            for policy,sequence in [('fifo',(0,1,2,0,1,2,0)),('lifo',(2,2,1,1,0,1,0))]:
                log.clear()
                self.ns['propagate'](self.ns['BOUNDS'],self.ns['RULES'],policy)
                self.assertEqual(tuple(self.ns['RULES'].index(r) for r,_,_ in log),sequence)
        finally:self.ns['revise']=original
        full=self.ns['propagate'](self.ns['BOUNDS'],self.ns['RULES'])
        for cap in range(9):
            result=self.ns['propagate'](self.ns['BOUNDS'],self.ns['RULES'],max_calls=cap)
            self.assertEqual(result['calls'],min(cap,7))
            self.assertEqual(result['status'],'budget' if cap<7 else 'fixedpoint')
            if cap>=5:self.assertEqual(result['bounds'],full['bounds'])
            self.assertEqual(solutions(result['bounds'],self.ns['RULES']),solutions(self.ns['BOUNDS'],self.ns['RULES']))

    def test_random_models_against_synchronous_rounds_and_full_solutions(self):
        rng=random.Random(26090591)
        for _ in range(300):
            names=tuple('ABCD'[:rng.randrange(2,5)])
            box={v:tuple(sorted((rng.randrange(-2,4),rng.randrange(-2,4)))) for v in names}
            rules=[]
            for _ in range(rng.randrange(7)):
                x,y=rng.sample(names,2)
                rules.append(('le',x,y,rng.randrange(-2,3)) if rng.random()<.65 else ('ne',x,y))
            before=copy.deepcopy((box,rules));exact=solutions(box,rules);fixed=synchronous(box,rules)
            orders=[tuple(range(len(rules))),tuple(reversed(range(len(rules)))),tuple(rng.sample(range(len(rules)),len(rules)))]
            for policy,order in product(('fifo','lifo'),orders):
                r=self.ns['propagate'](box,rules,policy,order)
                self.assertEqual(r['bounds'],fixed)
                self.assertEqual(r['status'],'failure' if fixed is None else 'fixedpoint')
                self.assertEqual(solutions(r['bounds'],rules),exact)
                self.assertLessEqual(r['calls'],len(rules)*(1+sum(hi-lo for lo,hi in box.values())))
                self.assertLessEqual(r['changes'],sum(hi-lo for lo,hi in box.values()))
            self.assertEqual((box,rules),before)

    def test_fixedpoint_can_retain_unsupported_interior_or_be_unsatisfiable(self):
        b={'X':(0,2),'Y':(1,1)};c=[('ne','X','Y')]
        result=self.ns['propagate'](b,c)
        self.assertEqual(result['bounds'],b)
        self.assertEqual(solutions(b,c),{(0,1),(2,1)})
        b={'X':(0,2),'Y':(0,2)};c=[('le','X','Y',0),('le','Y','X',0),('ne','X','Y')]
        self.assertFalse(solutions(b,c))
        self.assertEqual(self.ns['propagate'](b,c)['status'],'fixedpoint')
        for x,y in product(range(3),repeat=2):
            r=self.ns['propagate']({'X':(x,x),'Y':(y,y)},c)
            self.assertEqual(r['status'],'failure')

    def test_empty_models_initial_failure_and_budget_failures(self):
        run=self.ns['propagate']
        self.assertEqual(run({},[],max_calls=0),dict(status='fixedpoint',bounds={},calls=0,changes=0))
        self.assertEqual(run({'X':(2,1)},[],max_calls=0)['status'],'failure')
        b={'X':(1,1),'Y':(1,1)};r=[('ne','X','Y')]
        self.assertEqual(run(b,r,max_calls=0)['status'],'budget')
        self.assertEqual(run(b,r,max_calls=1),dict(status='failure',bounds=None,calls=1,changes=0))
        self.assertEqual(run({'X':(0,0),'Y':(1,1)},r,max_calls=1)['status'],'fixedpoint')
        x=run({'X':[0,2]},[]);x['bounds']['X']=(9,9)
        self.assertEqual(run({'X':[0,2]},[])['bounds']['X'],(0,2))

    def test_validation_and_bilingual_alignment(self):
        run=self.ns['propagate']
        for box in [[],{'':(0,1)},{1:(0,1)},{'X':(0,)},{'X':(False,1)},{'X':(0,1.5)}]:
            with self.assertRaises(ValueError):run(box,[])
        b={'X':(0,2),'Y':(0,2)}
        for r in [(),('other','X','Y'),('le','X','Y'),('ne','X','Y',0),('le','X','Y',True),('ne','X','X'),('ne','X','Z')]:
            with self.assertRaises(ValueError):run(b,[r])
        for params in [dict(policy='random'),dict(max_calls=True),dict(max_calls=-1),dict(max_calls=.5),dict(order=(True,)),dict(order=()),dict(order=(1,))]:
            with self.assertRaises(ValueError):run(b,[('ne','X','Y')],**params)
        folder=Path(__file__).parent
        paths=[folder/f'{lang}.mdx' for lang in ('en','zh')]
        if not all(p.exists() for p in paths):
            paths=[folder.parent/f'src/content/articles/{lang}/constraint-propagation.mdx' for lang in ('en','zh')]
        en,zh=[p.read_text() for p in paths]
        for regex in (r'```python\n([\s\S]*?)```',r'\$\$([\s\S]*?)\$\$',r'<h2 id="([^"]+)"'):
            self.assertEqual(re.findall(regex,en),re.findall(regex,zh))
        self.assertEqual(re.findall(r'<h2 id="([^"]+)"',en),['intuition','theory','implementation','limitations','exercises','research'])


if __name__=='__main__':unittest.main()
