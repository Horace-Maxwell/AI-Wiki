import contextlib
import io
from itertools import product
from pathlib import Path
import random
import re
import unittest

PATH = Path(__file__).resolve().parents[1]/'src/content/articles/en/propositional-logic.mdx'
CODE = re.search(r'```python\n(.*?)\n```', PATH.read_text(), re.S).group(1)
E = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(CODE, E)
analyze, proof = E['analyze'], E['check_proof']


def support(f, variables):
    # A formula is interpreted as a set of integer-coded worlds, not as a bool evaluator.
    universe = set(range(1 << len(variables)))
    if type(f) is bool:
        return universe if f else set()
    if type(f) is str:
        bit = len(variables) - variables.index(f) - 1
        return {world for world in universe if world >> bit & 1}
    op = f[0]
    left = support(f[1], variables)
    if op == 'not':
        return universe - left
    right = support(f[2], variables)
    if op == 'and':
        return left & right
    if op == 'or':
        return left | right
    if op == 'imp':
        return universe - (left - right)
    return universe - (left ^ right)


def expected(premises, goal):
    leaves = []
    def flatten(f):
        if type(f) is str:
            leaves.append(f)
        elif type(f) is tuple:
            for part in f[1:]:flatten(part)
    for f in [*premises, goal]:flatten(f)
    variables = sorted(set(leaves))
    worlds = set(range(1 << len(variables)))
    for p in premises:worlds &= support(p, variables)
    bad = worlds - support(goal, variables)
    first = min(bad) if bad else None
    cm = None if first is None else {v:bool(first >> (len(variables)-i-1) & 1)
                                    for i,v in enumerate(variables)}
    return dict(entailed=not bad, premise_models=len(worlds),
                countermodel=cm, assignments=1 << len(variables))


def two_atom_functions():
    # Construct all 16 truth functions directly from their selected minterms.
    result = []
    for mask in range(16):
        terms = []
        for row in range(4):
            if mask >> row & 1:
                p = 'P' if row & 2 else ('not','P')
                q = 'Q' if row & 1 else ('not','Q')
                terms.append(('and',p,q))
        f = False
        for term in terms:f=('or',f,term)
        result.append(f)
    return result


class PropositionalLogicTests(unittest.TestCase):
    def test_workshop_arguments_and_certificate(self):
        rule = ('imp',('and','S','P'),'A')
        hypotheses = (rule,'S','P')
        self.assertEqual(analyze(hypotheses,'A'),dict(entailed=True,premise_models=1,countermodel=None,assignments=8))
        self.assertTrue(proof(hypotheses,'A',E['proof']))
        for ps,q,count,cm in [((rule,'A','P'),'S',2,{'A':True,'P':True,'S':False}),
                              ((rule,'S'),'A',3,{'A':False,'P':False,'S':True})]:
            self.assertEqual(analyze(ps,q),dict(entailed=False,premise_models=count,countermodel=cm,assignments=8))
        self.assertFalse(proof(hypotheses,'S',E['proof']))
        broken=(('premise',rule,()),('premise','A',()),('premise','P',()),('mp','S',(0,1)))
        with self.assertRaises(ValueError):proof((rule,'A','P'),'S',broken)

    def test_all_truth_function_premise_pairs_and_goals(self):
        fs=two_atom_functions()
        for a,b,c in product(fs,repeat=3):
            self.assertEqual(analyze((a,b),c),expected((a,b),c))
            self.assertEqual(analyze((a,b),c)['entailed'],analyze((),('imp',('and',a,b),c))['entailed'])
        for a,b in product(fs,repeat=2):
            self.assertEqual(analyze((),('iff',a,b))['entailed'],
                             analyze((a,),b)['entailed'] and analyze((b,),a)['entailed'])

    def test_random_formula_trees_and_monotonicity(self):
        rng=random.Random(1801)
        def formula(depth):
            if depth==0 or rng.random()<.3:return rng.choice(['P','Q','R',True,False])
            op=rng.choice(tuple(E['ARITY']))
            return (op,formula(depth-1)) if op=='not' else (op,formula(depth-1),formula(depth-1))
        for _ in range(800):
            ps=[formula(3) for _ in range(rng.randrange(4))];goal=formula(3)
            before=repr(ps);a=analyze(ps,goal)
            self.assertEqual(a,expected(ps,goal));self.assertEqual(repr(ps),before)
            if a['entailed']:self.assertTrue(analyze(ps+[formula(3)],goal)['entailed'])

    def test_all_rule_instances_are_sound(self):
        fs=two_atom_functions()
        for a,b in product(fs,repeat=2):
            rules=[
                ((a,b),('and',a,b),(('premise',a,()),('premise',b,()),('and-intro',('and',a,b),(0,1)))),
                ((( 'and',a,b),),a,(('premise',('and',a,b),()),('and-left',a,(0,)))),
                ((( 'and',a,b),),b,(('premise',('and',a,b),()),('and-right',b,(0,)))),
                ((('imp',a,b),a),b,(('premise',('imp',a,b),()),('premise',a,()),('mp',b,(0,1))))]
            for ps,g,steps in rules:
                self.assertTrue(proof(ps,g,steps))
                self.assertTrue(expected(ps,g)['entailed'])
                for step in steps:self.assertTrue(expected(ps,step[1])['entailed'])

    def test_bad_certificates_and_unsupported_rules(self):
        ps=('P','Q',('and','P','Q'),('imp','P','Q'))
        cases=[(('premise','R',()),),
               (('premise','P',(0,)),),
               (('premise','P',()),('and-intro',('or','P','P'),(0,0))),
               (('premise',('and','P','Q'),()),('and-left','Q',(0,))),
               (('premise',('and','P','Q'),()),('and-right','P',(0,))),
               (('premise',('imp','P','Q'),()),('premise','Q',()),('mp','P',(0,1))),
               (('premise',('imp','P','Q'),()),('premise','P',()),('mp','Q',(1,0))),
               (('premise','P',()),('mp','Q',(0,2))),
               (('premise','P',()),('and-left','P',(True,))),
               (('premise','P',()),('and-left','P',(-1,))),
               (('premise','P',()),('copy','P',(0,))),
               (('premise','P',()),('and-intro',('and','P','Q'),(0,))),
               (('premise','P',()),('premise','P',(0,)))]
        for steps in cases:
            with self.assertRaises(ValueError,msg=repr(steps)):proof(ps,'P',steps)
        # A bad AND extractor mutant would assert an unentailed disjunct.
        self.assertFalse(expected((('or','P','Q'),),'P')['entailed'])
        with self.assertRaises(ValueError):
            proof((('or','P','Q'),),'P',(('premise',('or','P','Q'),()),('and-left','P',(0,))))

    def test_empty_world_explosion_and_incomplete_proof_language(self):
        self.assertEqual(analyze((),False),dict(entailed=False,premise_models=1,countermodel={},assignments=1))
        self.assertEqual(analyze((False,),False),dict(entailed=True,premise_models=0,countermodel=None,assignments=1))
        self.assertEqual(analyze(('P',('not','P')),'Q')['premise_models'],0)
        self.assertTrue(analyze(('P',('not','P')),'Q')['entailed'])
        taut=('or','P',('not','P'))
        self.assertTrue(analyze((),taut)['entailed']);self.assertFalse(proof((),taut,()))
        self.assertTrue(proof((False,),False,(('premise',False,()),)))
        self.assertEqual(analyze(('P',),'P')['premise_models'],1)
        self.assertEqual(analyze(('P',),'Q')['premise_models'],2)
        self.assertFalse(analyze((),'P')['entailed']);self.assertFalse(analyze((),('not','P'))['entailed'])

    def test_connectives_substitution_and_material_implication(self):
        for p,q in product([False,True],repeat=2):
            got=E['value'](('imp','P','Q'),dict(P=p,Q=q))
            self.assertEqual(got,p<=q)
        for a,b in product(two_atom_functions(),repeat=2):
            pairs=[(('imp',a,b),('or',('not',a),b)),
                   (('imp',a,b),('imp',('not',b),('not',a))),
                   (('not',('and',a,b)),('or',('not',a),('not',b)))]
            for left,right in pairs:self.assertTrue(analyze((),('iff',left,right))['entailed'])
        self.assertFalse(analyze(('P and Q',),('and','P','Q'))['entailed'])

    def test_syntax_validation_and_bilingual_identity(self):
        for bad in [0,1,None,[],{},'',('not',),('not','P','Q'),('and','P'),('xor','P','Q'),
                    ('and','P',0),('imp','P',['Q']),('',True), (False,)]:
            with self.assertRaises(ValueError):analyze((),bad)
        for ps in [iter(()),set(),None]:
            with self.assertRaises(ValueError):analyze(ps,'P')
        for cert in [[('premise','P',[0])],[([], 'P',())],[('premise','P')],iter(())]:
            with self.assertRaises(ValueError):proof(('P',),'P',cert)
        p=Path(__file__).resolve().parents[1]/'src/content/articles/zh/propositional-logic.mdx'
        self.assertEqual(CODE,re.search(r'```python\n(.*?)\n```',p.read_text(),re.S).group(1))


if __name__=='__main__':unittest.main()
