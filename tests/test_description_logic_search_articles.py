"""ALC type elimination and set semantics independent of witness-tree search."""
import copy
import itertools
import json
from pathlib import Path
import random
import re
import unittest


def example():
    from test_sample_articles import example as published
    return published('description-logics')


def extension(c, model):
    domain = set(range(len(model['labels'])))
    if type(c) is bool:
        return domain if c else set()
    if type(c) is str:
        return {i for i, names in enumerate(model['labels']) if c in names}
    tag = c[0]
    if tag == 'not':
        return domain - extension(c[1], model)
    if tag in ('and', 'or'):
        a, b = extension(c[1], model), extension(c[2], model)
        return a & b if tag == 'and' else a | b
    child = extension(c[2], model)
    bad_or_good = {x for x, role, y in model['edges']
                   if role == c[1] and ((y in child) if tag == 'some' else (y not in child))}
    return bad_or_good if tag == 'some' else domain - bad_or_good


def type_oracle(root):
    # Propositional types for all atoms/modal subformulas, then delete unsupported types.
    # No NNF, recursive successor construction, branch search, or author helpers.
    variables, modalities, terms = [], [], []
    def collect(c):
        if c in terms: return
        terms.append(c)
        if type(c) is bool: return
        if type(c) is str:
            if c not in variables: variables.append(c)
            return
        if c[0] in ('some', 'all'):
            variables.append(c); modalities.append(c); collect(c[2])
        else:
            for child in c[1:]: collect(child)
    collect(root)
    index = {v: i for i, v in enumerate(variables)}
    count = 1 << len(variables)
    all_types = (1 << count) - 1
    def truth(c, valuation):
        if type(c) is bool: return c
        if c in index: return bool(valuation >> index[c] & 1)
        if c[0] == 'not': return not truth(c[1], valuation)
        a, b = truth(c[1], valuation), truth(c[2], valuation)
        return a and b if c[0] == 'and' else a or b
    masks = {c: sum(1 << row for row in range(count) if truth(c, row)) for c in terms}
    conditions = []
    for row in range(count):
        allowed, required = {}, []
        for modal in modalities:
            tag, role, child = modal
            value = truth(modal, row)
            child_mask = masks[child]
            if tag == 'all' and value:
                allowed[role] = allowed.get(role, all_types) & child_mask
            elif tag == 'some' and not value:
                allowed[role] = allowed.get(role, all_types) & (all_types ^ child_mask)
            else:
                required.append((role, child_mask if tag == 'some' else all_types ^ child_mask))
        conditions.append((allowed, required))
    alive = all_types
    while True:
        retained = 0
        for row, (allowed, required) in enumerate(conditions):
            if alive >> row & 1 and all(alive & allowed.get(role, all_types) & wanted
                                       for role, wanted in required):
                retained |= 1 << row
        if retained == alive:
            return bool(alive & masks[root])
        alive = retained


def roles_and_names(c):
    roles, names = set(), set()
    def walk(t):
        if type(t) is bool:return
        if type(t) is str:names.add(t);return
        if t[0] in ('some', 'all'):roles.add(t[1]);walk(t[2])
        else:
            for a in t[1:]:walk(a)
    walk(c)
    return roles, names


class DescriptionLogicTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns = example(); cls.solve = staticmethod(cls.ns['alc_satisfiable'])

    def assert_model(self, c, result):
        if not result['satisfiable']:
            self.assertIsNone(result['model']);return
        m = result['model']; self.assertGreaterEqual(len(m['labels']), 1)
        self.assertEqual(m['root'], 0)
        roles, names = roles_and_names(c)
        incoming = [0]*len(m['labels'])
        for labels in m['labels']:
            self.assertEqual(labels, tuple(sorted(set(labels))))
            self.assertTrue(set(labels) <= names)
        for a, r, b in m['edges']:
            self.assertTrue(0 <= a < b < len(m['labels']))
            self.assertIn(r, roles);incoming[b] += 1
        self.assertEqual(incoming, [0] + [1]*(len(incoming)-1))
        self.assertIn(0, extension(c, m))

    def test_primitive_boolean_and_modal_cases(self):
        basic = [True, False, 'A', ('not','A'), 'B', ('not','B')]
        pool = basic + [(tag,'r',c) for tag in ('some','all') for c in basic]
        for c in pool + [('not',c) for c in pool]:
            r = self.solve(c);self.assertEqual(r['satisfiable'],type_oracle(c));self.assert_model(c,r)
        for a,b in itertools.product(pool, repeat=2):
            for tag in ('and','or'):
                c=(tag,a,b);r=self.solve(c)
                self.assertEqual(r['satisfiable'],type_oracle(c),(c,r));self.assert_model(c,r)

    def test_random_nested_concepts_and_subsumption_reduction(self):
        rng=random.Random(2012)
        def make(depth):
            if depth==0 or rng.random()<0.28:return rng.choice([True,False,'A','B'])
            tag=rng.choice(['not','and','or','some','all'])
            if tag=='not':return (tag,make(depth-1))
            if tag in ('some','all'):return (tag,rng.choice(['r','s']),make(depth-1))
            return (tag,make(depth-1),make(depth-1))
        for _ in range(350):
            c=make(3);snapshot=copy.deepcopy(c);r=self.solve(c)
            self.assertEqual(r['satisfiable'],type_oracle(c),(c,r));self.assert_model(c,r)
            self.assertEqual(c,snapshot)
        for c,d in [('A',('or','A','B')),(('and','A','B'),'A'),
                    (('all','r','A'),('some','r','A')),
                    (('some','r','A'),('all','r','A'))]:
            counter=('and',c,('not',d));r=self.solve(counter)
            self.assertEqual(r['satisfiable'],type_oracle(counter));self.assert_model(counter,r)
        self.assertTrue(self.solve(('and',('all','r','A'),('not',('some','r','A'))))['satisfiable'])

    def test_nnf_equivalence_over_all_two_element_interpretations(self):
        concepts=[('not',('some','r',('and','A',('not','B')))),
                  ('not',('all','r',('or','A','B'))),('not',('not','A')),
                  ('not',True),('not',False),('not',('and','A',('all','r','B')))]
        def external(t):
            if type(t) is bool:return t
            if t[0]=='lit':return t[1] if t[2] else ('not',t[1])
            if t[0] in ('some','all'):return (t[0],t[1],external(t[2]))
            return (t[0],external(t[1]),external(t[2]))
        for marks in range(16):
            labels=tuple(tuple(a for j,a in enumerate(('A','B')) if marks>>(2*i+j)&1) for i in range(2))
            for links in range(16):
                m=dict(labels=labels,edges=tuple((i,'r',j) for i,j in itertools.product(range(2),repeat=2) if links>>(2*i+j)&1),root=0)
                for c in concepts:
                    self.assertEqual(extension(c,m),extension(external(self.ns['nnf'](c)),m))

    def test_witnesses_cannot_always_be_merged(self):
        c=('and',('some','r','A'),('some','r',('not','A')))
        r=self.solve(c);self.assertTrue(r['satisfiable']);self.assertEqual(len(r['model']['labels']),3);self.assert_model(c,r)
        for names in [(),('A',)]:
            m=dict(labels=((),names),edges=((0,'r',1),),root=0)
            self.assertNotIn(0,extension(c,m))
        compact=dict(labels=((),('A',)),edges=((0,'r',0),(0,'r',1)),root=0)
        self.assertIn(0,extension(c,compact))
        self.assertFalse(self.solve(('and',('all','r','A'),('some','r',('not','A'))))['satisfiable'])
        separate=('and',('all','s','A'),('some','r',('not','A')))
        self.assertTrue(self.solve(separate)['satisfiable'])

    def test_main_trace_and_empty_success_model(self):
        r=self.solve(self.ns['SHIPMENT'])
        self.assertEqual(r['stats'],dict(calls=4,conjunctions=4,splits=1,successors=1,clashes=1))
        self.assertEqual(r['model'],dict(labels=(('Cold','Shipment'),('Fragile','Insured')),edges=((0,'contains',1),),root=0))
        only=self.solve(('all','r','A'))
        self.assertEqual(only['model'],dict(labels=((),),edges=(),root=0))
        self.assertTrue(only['satisfiable']);self.assertIsNotNone(only['model'])
        # Failure in a later child must cause the parent's alternative to be tried.
        bad=('and',('some','r','B'),('and',('some','s',False),'A'))
        chosen=self.solve(('or',bad,'C'))
        self.assertEqual(chosen['model'],dict(labels=(('C',),),edges=(),root=0))

    def test_role_depth_and_no_leaked_branch_symbols(self):
        for depth in (0,1,2,5,20):
            c='A'
            for _ in range(depth):c=('some','r',c)
            r=self.solve(c);self.assertEqual(len(r['model']['labels']),depth+1);self.assert_model(c,r)
        c=('or',('and','Bad',('and',('some','r','Bad'),False)),'Good')
        r=self.solve(c);self.assertEqual(r['model']['labels'],(('Good',),));self.assertEqual(r['model']['edges'],())
        # Universals do not create successors by themselves.
        for c in [('all','r',False),('all','r',('some','s',False))]:
            self.assertEqual(len(self.solve(c)['model']['labels']),1)

    def test_rejects_non_alc_inputs_including_dead_branches(self):
        for c in [0,1,'',[],('lit','A',True),('and','A'),('or','A','B','C'),
                  ('some','','A'),('some',True,'A'),('all','r',0),('not',),
                  ('at-least',2,'r','A'),('not','A','B'),('and',False,[]),('or',True,[])]:
            with self.assertRaises(ValueError,msg=repr(c)):self.solve(c)

    def test_bilingual_contract(self):
        base=Path(__file__).resolve().parents[1]/'src/content/articles';texts=[(base/l/'description-logics.mdx').read_text() for l in ('en','zh')]
        for regex in (r'```python\n([\s\S]*?)```',r'\$\$([\s\S]*?)\$\$'):
            self.assertEqual(*[re.findall(regex,t) for t in texts])
        for t in texts:
            self.assertEqual(json.loads(t.split('---',2)[1])['kind'],'concept')
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',t),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(len(re.findall(r'<strong>(?:Answer:|答案：)</strong>',t)),4)


if __name__=='__main__':unittest.main()
