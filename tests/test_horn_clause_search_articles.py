"""Whole-model semantics, intersections and unit-resolution certificate auditing."""
import contextlib
import copy
import io
from itertools import combinations_with_replacement, product
from pathlib import Path
import random
import re
import unittest


def example():
    from test_sample_articles import example as published
    return published('horn-clauses')


def all_models(n,clauses):
    result=[]
    for bits in range(1<<n):
        true_literals={i+1 if bits>>i&1 else -i-1 for i in range(n)}
        if all(true_literals.intersection(clause) for clause in clauses):
            result.append(tuple(bool(bits>>i&1) for i in range(n)))
    return result


def audit_certificate(n,clauses,proof,conflict):
    # Resolve original clause against earlier positive units, one parent at a time.
    units=[]
    for sid,record in enumerate(proof):
        head,cid,parents=record
        if type(head) is not int or not 1<=head<=n or head in units:raise ValueError('head')
        if type(cid) is not int or not 0<=cid<len(clauses):raise ValueError('clause ID')
        clause=set(clauses[cid])
        if {p for p in clause if p>0}!={head}:raise ValueError('rule head')
        for parent in parents:
            if type(parent) is not int or not 0<=parent<sid:raise ValueError('parent ID')
            if -units[parent] not in clause:raise ValueError('irrelevant/duplicate parent')
            clause.remove(-units[parent])
        if clause!={head}:raise ValueError('missing condition')
        units.append(head)
    if conflict is None:return tuple(units)
    cid,parents=conflict
    if type(cid) is not int or not 0<=cid<len(clauses):raise ValueError('conflict ID')
    clause=set(clauses[cid])
    if any(p>0 for p in clause):raise ValueError('not a negative constraint')
    for parent in parents:
        if type(parent) is not int or not 0<=parent<len(units):raise ValueError('conflict parent')
        if -units[parent] not in clause:raise ValueError('wrong conflict premise')
        clause.remove(-units[parent])
    if clause:raise ValueError('not empty')
    return tuple(units)


class HornClauseChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns=example();cls.solve=staticmethod(cls.ns['horn_sat']);cls.ask=staticmethod(cls.ns['ask_literal'])

    def audit(self,n,cnf,out):
        models=all_models(n,cnf)
        self.assertEqual(out['status']=='SAT',bool(models))
        units=audit_certificate(n,cnf,out['proof'],out['conflict'])
        self.assertEqual(tuple(sorted(units)),out['closure'])
        definite=tuple(c for c in cnf if any(p>0 for p in c))
        dm=all_models(n,definite)
        least=tuple(all(row[i] for row in dm) for i in range(n))
        self.assertEqual(out['closure'],tuple(i+1 for i,v in enumerate(least) if v))
        self.assertLessEqual(out['passes'],n+1)
        self.assertEqual(out['rule_visits'],out['passes']*len(cnf))
        if models:
            meet=tuple(all(row[i] for row in models) for i in range(n))
            self.assertEqual(out['model'],meet);self.assertIn(meet,models);self.assertIsNone(out['conflict'])
            for a,b in product(models,repeat=2):self.assertIn(tuple(x and y for x,y in zip(a,b)),models)
        else:self.assertIsNone(out['model']);self.assertIsNotNone(out['conflict'])
        return models

    def audit_query(self,n,cnf,literal,models):
        out=self.ask(n,cnf,literal)
        yes=all(row[abs(literal)-1]==(literal>0) for row in models)
        self.assertEqual(out['entailed'],yes);self.assertEqual(out['consistent'],bool(models))
        if not yes:
            self.assertIn(out['countermodel'],models)
            self.assertNotEqual(out['countermodel'][abs(literal)-1],literal>0)
        else:self.assertIsNone(out['countermodel'])
        assumed=out['assumed_true']
        if assumed is None:evidence_cnf=cnf
        else:
            self.assertTrue(models);self.assertEqual(assumed,-literal)
            evidence_cnf=tuple(cnf)+((assumed,),)
        self.audit(n,evidence_cnf,out['evidence'])

    def test_all_two_variable_horn_formulas_and_signed_queries(self):
        pool=[tuple((i+1)*sign for i,sign in enumerate(signs) if sign)
              for signs in product((-1,0,1),repeat=2) if sum(s>0 for s in signs)<=1]
        self.assertEqual(len(pool),8)
        for mask in range(256):
            cnf=tuple(c for i,c in enumerate(pool) if mask>>i&1)
            models=self.audit(2,cnf,self.solve(2,cnf))
            for literal in (-2,-1,1,2):self.audit_query(2,cnf,literal,models)

    def test_three_variable_small_formulas_and_intersection(self):
        pool=[tuple((i+1)*sign for i,sign in enumerate(signs) if sign)
              for signs in product((-1,0,1),repeat=3) if sum(s>0 for s in signs)<=1]
        self.assertEqual(len(pool),20)
        count=0
        for size in range(4):
            for cnf in combinations_with_replacement(pool,size):
                self.audit(3,cnf,self.solve(3,cnf));count+=1
        self.assertEqual(count,1771)
        # Horn models need not be closed under union; non-Horn under intersection.
        self.assertNotIn((True,True),all_models(2,((-1,-2),)))
        self.assertNotIn((False,False),all_models(2,((1,2),)))

    def test_seeded_raw_inputs_and_permutations(self):
        rng=random.Random(682173)
        for i in range(300):
            n=i%7;cnf=[]
            for _ in range(rng.randrange(9)):
                body=[-p for p in range(1,n+1) if rng.randrange(3)==0]
                head=[] if n==0 or rng.randrange(3)==0 else [rng.randrange(1,n+1)]
                row=body+head
                if row and rng.randrange(2):row.append(rng.choice(row))
                rng.shuffle(row);cnf.append(row)
            before=copy.deepcopy(cnf)
            models=self.audit(n,cnf,self.solve(n,cnf))
            reverse=self.solve(n,list(reversed(cnf)))
            self.assertEqual(reverse['status'],self.solve(n,cnf)['status'])
            self.assertEqual(reverse['model'],self.solve(n,cnf)['model'])
            if n:self.audit_query(n,cnf,rng.choice((-1,1))*rng.randrange(1,n+1),models)
            self.assertEqual(cnf,before)

    def test_main_counts_and_negative_query_assumption(self):
        cnf=self.ns['CNF'];out=self.solve(6,cnf)
        self.assertEqual(out['model'],(True,True,True,False,False,False))
        self.assertEqual((out['passes'],out['rule_visits'],out['constraints_checked']),(2,12,1))
        self.assertEqual(len(self.audit(6,cnf,out)),3)
        self.assertEqual(out['proof'],((1,0,()),(2,1,(0,)),(3,2,(1,))))
        bad=self.solve(6,cnf+((4,),));self.audit(6,cnf+((4,),),bad)
        self.assertEqual(bad['conflict'],(5,(2,3)))
        self.assertEqual(bad['closure'],(1,2,3,4))
        negative=self.ask(6,cnf,-4)
        self.assertTrue(negative['consistent']);self.assertTrue(negative['entailed'])
        self.assertEqual(negative['assumed_true'],4);self.assertEqual(negative['evidence'],bad)
        for p in (5,6):
            self.assertFalse(self.ask(6,cnf,p)['entailed'])
            self.assertFalse(self.ask(6,cnf,-p)['entailed'])

    def test_empty_constraints_tautologies_cycles_and_scan_bound(self):
        for n in (0,4):
            self.audit(n,(),self.solve(n,()))
            self.audit(n,((),),self.solve(n,((),)))
        self.assertEqual(self.solve(0,((),))['conflict'],(0,()))
        for cnf in (((-1,),),((1,-1),),((-1,2),(-2,1)),((1,1),(1,),(-1,-1))):
            self.audit(2,cnf,self.solve(2,cnf))
        for n in range(1,9):
            chain=tuple((-i,i+1) for i in range(n-1,0,-1))+((1,),)
            out=self.solve(n,chain)
            self.assertEqual(out['passes'],n+1)
            self.assertEqual(out['model'],(True,)*n)
        # All-true is always a model of a definite-only formula, not general Horn.
        self.assertIn((True,True),all_models(2,((-1,2),(-2,1))))
        self.assertNotIn((True,True),all_models(2,((-1,-2),)))

    def test_certificates_and_invalid_shortcuts(self):
        cnf=self.ns['CNF'];proof=self.solve(6,cnf)['proof']
        for altered in (proof[:2]+((3,2,()),),proof[:2]+((3,2,(2,)),),proof[:2]+((3,1,(1,)),)):
            with self.assertRaises(ValueError):audit_certificate(6,cnf,altered,None)
        with self.assertRaises(ValueError):audit_certificate(6,cnf,proof,(5,(2,)))
        with self.assertRaises(ValueError):audit_certificate(6,cnf,proof,(2,(1,)))
        # Executed shortcut variants have observable false conclusions.
        bad=cnf+((4,),)
        ignore_constraints=tuple(c for c in bad if any(p>0 for p in c))
        self.assertEqual(self.solve(6,ignore_constraints)['status'],'SAT')
        self.assertEqual(self.solve(6,bad)['status'],'UNSAT')
        wrongly_negated=not self.solve(6,cnf)['model'][4]
        self.assertTrue(wrongly_negated);self.assertFalse(self.ask(6,cnf,-5)['entailed'])
        # A negative constraint forbids its whole body, not each atom separately.
        self.assertEqual(self.solve(2,((1,),(-1,-2)))['status'],'SAT')
        self.assertEqual(self.solve(2,((1,),(-1,),(-2,)))['status'],'UNSAT')

    def test_validation_and_inconsistent_query_semantics(self):
        for n,cnf in ((True,()),(-1,()),(1,None),(1,(None,)),(1,((0,),)),(1,((True,),)),
                      (1,((1.0,),)),(1,((2,),)),(2,((1,2),)),(2,((1,-1,2),))):
            with self.assertRaises(ValueError):self.solve(n,cnf)
        with self.assertRaises(ValueError):self.solve(1,((),(2,)))
        for p in (True,0,1.0,3):
            with self.assertRaises(ValueError):self.ask(2,(),p)
        for p in (-1,1):
            out=self.ask(1,((1,),(-1,)),p)
            self.assertTrue(out['entailed']);self.assertFalse(out['consistent'])
            self.assertIsNone(out['countermodel']);self.assertIsNone(out['assumed_true'])

    def test_bilingual_code_equations_and_anchors(self):
        paths=[Path(__file__).resolve().parents[1]/f'src/content/articles/{loc}/horn-clauses.mdx' for loc in ('en','zh')]
        texts=[p.read_text() for p in paths]
        for pattern in (r'```python\n([\s\S]*?)```',r'\$\$([\s\S]*?)\$\$'):
            self.assertEqual(*[re.findall(pattern,t) for t in texts])
        for t in texts:
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',t),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(len(re.findall(r'<strong>(?:Answer:|答案：)</strong>',t)),4)


if __name__=='__main__':unittest.main()
