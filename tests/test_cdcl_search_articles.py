"""Truth-table entailment, resolution and implication-graph audits for CDCL."""
import contextlib
import copy
import io
from itertools import combinations, product
from pathlib import Path
import random
import re
import unittest


def example():
    from test_sample_articles import example as published
    return published('cdcl')


def models(n,clauses):
    # Full assignments test the original, unnormalized clauses directly.
    return [a for a in product((False,True),repeat=n)
            if all(any(a[abs(p)-1]==(p>0) for p in c) for c in clauses)]


def audit(test,n,original,result):
    # Canonicalize with sets, independently of the article's dictionary deduplication.
    db=[]
    for c in original:
        row=set(c)
        if not any(-p in row for p in row):db.append(row)
    truth=models(n,original)
    trail=[];assigned={};level=0;working=None;expected_assertion=None
    decision_count=propagation_count=conflict_count=resolution_count=0
    for event in result['events']:
        kind,*rest=event
        if kind=='assign':
            p,dl,reason=rest;v=abs(p)
            test.assertNotIn(v,assigned)
            if reason is None:
                level+=1;test.assertEqual(dl,level);decision_count+=1
            else:
                test.assertEqual(dl,level);test.assertIn(p,db[reason]);propagation_count+=1
                for q in db[reason]-{p}:
                    test.assertIn(abs(q),assigned)
                    test.assertNotEqual(assigned[abs(q)][0],q)
                if expected_assertion is not None:
                    test.assertEqual((p,reason),expected_assertion);expected_assertion=None
            trail.append(p);assigned[v]=(p,dl,reason)
        elif kind=='conflict':
            cid,dl,recorded=rest;conflict_count+=1
            test.assertEqual((dl,recorded),(level,tuple(trail)))
            test.assertTrue(all(abs(p) in assigned and assigned[abs(p)][0]==-p for p in db[cid]))
            working=set(db[cid])
            if level:
                decision=next(p for p in trail if assigned[abs(p)][1]==level and assigned[abs(p)][2] is None)
                # Dominators of paths from the current decision to the conflict.
                # This builds a graph property rather than repeating resolution.
                dom={decision:{decision}}
                for p in trail:
                    _,dl,reason=assigned[abs(p)]
                    if dl!=level or p==decision:continue
                    incoming=[-q for q in db[reason]-{p} if -q in dom]
                    test.assertTrue(incoming)
                    dom[p]={p}|set.intersection(*(dom[q] for q in incoming))
                incoming=[-q for q in db[cid] if -q in dom]
                test.assertTrue(incoming)
                shared=set.intersection(*(dom[q] for q in incoming))
                first_uip=max(shared,key=trail.index)
        elif kind=='resolve':
            pivot,rid,before,after=rest;resolution_count+=1
            test.assertEqual(set(before),working)
            test.assertEqual(assigned[abs(pivot)],(pivot,level,rid))
            test.assertIn(-pivot,working);test.assertIn(pivot,db[rid])
            current=[p for p in trail if assigned[abs(p)][1]==level and -p in working]
            test.assertEqual(pivot,current[-1])
            expected=(working-{-pivot})|(db[rid]-{pivot})
            test.assertEqual(set(after),expected)
            test.assertFalse(any(-q in expected for q in expected))
            working=expected
        elif kind=='learn':
            cid,clause,old,target=rest
            test.assertEqual(cid,len(db));test.assertEqual(old,level)
            test.assertEqual(set(clause),working)
            test.assertEqual(sum(assigned[abs(p)][1]==level for p in clause),1)
            test.assertEqual(clause[0],-first_uip)
            test.assertEqual(target,max((assigned[abs(p)][1] for p in clause[1:]),default=0))
            test.assertLess(target,level)
            test.assertNotIn(set(clause),db)  # No repeated learned clause in audited runs.
            for a in truth:test.assertTrue(any(a[abs(p)-1]==(p>0) for p in clause))
            db.append(set(clause));expected_assertion=(clause[0],cid)
        elif kind=='backjump':
            old,target,removed=rest
            test.assertEqual(old,level)
            expected=tuple(p for p in reversed(trail) if assigned[abs(p)][1]>target)
            test.assertEqual(removed,expected)
            for p in removed:test.assertEqual(trail.pop(),p);del assigned[abs(p)]
            level=target
        else:test.fail('unknown event '+kind)
    test.assertIsNone(expected_assertion)
    test.assertEqual(tuple((p,assigned[abs(p)][1],assigned[abs(p)][2]) for p in trail),result['trail'])
    test.assertEqual([set(c) for c in result['clauses']],db)
    test.assertEqual((decision_count,propagation_count,conflict_count,resolution_count),
                     tuple(result[k] for k in ('decisions','propagations','conflicts','resolutions')))
    if result['verdict']=='SAT':
        test.assertIn(result['model'],truth)
        for p in trail:test.assertEqual(result['model'][abs(p)-1],p>0)
    elif result['verdict']=='UNSAT':
        test.assertFalse(truth);test.assertEqual(level,0)
        test.assertEqual(result['events'][-1][0],'conflict')
    else:
        test.assertEqual((result['verdict'],result['stop'],result['model']),('UNKNOWN','budget',None))


class CDCLChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.ns=example()

    def test_nondecision_first_uip_and_nonchronological_jump(self):
        c=self.ns['CNF'];r=self.ns['cdcl'](7,c,trace=True)
        self.assertEqual(r['verdict'],'SAT')
        self.assertEqual(r['learned'],((-4,-1),))
        self.assertEqual(r['model'],(True,True,False,False,True,False,False))
        self.assertEqual(tuple(r[k] for k in ('decisions','propagations','conflicts','resolutions')),(5,6,1,2))
        self.assertIn(('learn',5,(-4,-1),3,1),r['events'])
        self.assertIn(('backjump',3,1,(6,5,4,3,2)),r['events'])
        self.assertIn(('assign',-4,1,5),r['events'])
        self.assertIn(('assign',-3,1,0),r['events'])
        audit(self,7,c,r)

    def test_all_two_variable_clause_sets(self):
        clauses=[tuple(p for p in choice if p) for choice in product((0,1,-1),(0,2,-2))]
        self.assertEqual(len(clauses),9)
        for mask in range(1<<len(clauses)):
            cnf=tuple(c for i,c in enumerate(clauses) if mask&(1<<i))
            r=self.ns['cdcl'](2,cnf,trace=True)
            self.assertEqual(r['verdict'],'SAT' if models(2,cnf) else 'UNSAT')
            audit(self,2,cnf,r)

    def test_all_three_variable_formulas_with_up_to_three_nontautological_clauses(self):
        clauses=[tuple(p for p in choice if p) for choice in product((0,1,-1),(0,2,-2),(0,3,-3)) if any(choice)]
        for count in range(4):
            for cnf in combinations(clauses,count):
                r=self.ns['cdcl'](3,cnf,trace=True)
                self.assertEqual(r['verdict'],'SAT' if models(3,cnf) else 'UNSAT')
                audit(self,3,cnf,r)

    def test_random_original_semantics_entailment_and_traces(self):
        rng=random.Random(26090603);learning=0
        for _ in range(800):
            n=rng.randrange(1,8)
            pool=tuple(range(1,n+1))+tuple(range(-1,-n-1,-1))
            cnf=[tuple(rng.choice(pool) for _ in range(rng.randrange(1,5))) for _ in range(rng.randrange(1,25))]
            before=copy.deepcopy(cnf);order=tuple(rng.sample(range(1,n+1),n))
            for cap in (0,1,3,None):
                r=self.ns['cdcl'](n,cnf,order,budget=cap,trace=True)
                audit(self,n,cnf,r)
                if cap is not None:self.assertLessEqual(r['decisions'],cap)
                else:self.assertNotEqual(r['verdict'],'UNKNOWN')
                learning+=len(r['learned'])
            self.assertEqual(cnf,before)
        self.assertGreater(learning,10)

    def test_learning_dense_formulas_without_input_units_or_tautologies(self):
        rng=random.Random(26090604);learned=0;skips=0
        for _ in range(300):
            n=rng.randrange(4,10)
            cnf=tuple(tuple(v if rng.randrange(2) else -v
                            for v in rng.sample(range(1,n+1),rng.randrange(3,5)))
                      for _ in range(rng.randrange(2*n,5*n+1)))
            order=tuple(rng.sample(range(1,n+1),n))
            for cap in (2,5,None):
                r=self.ns['cdcl'](n,cnf,order,budget=cap,trace=True)
                audit(self,n,cnf,r)
                if cap is None:self.assertNotEqual(r['verdict'],'UNKNOWN')
                else:self.assertLessEqual(r['decisions'],cap)
                learned+=len(r['learned'])
                skips+=sum(e[0]=='backjump' and e[1]-e[2]>1 for e in r['events'])
        self.assertGreater(learned,100)
        self.assertGreater(skips,10)

    def test_budget_is_decisions_and_root_propagation_is_allowed(self):
        for cap in range(7):
            r=self.ns['cdcl'](7,self.ns['CNF'],budget=cap,trace=True)
            self.assertEqual(r['verdict'],'UNKNOWN' if cap<5 else 'SAT')
            self.assertEqual(r['decisions'],min(cap,5))
            self.assertEqual(len(r['learned']),int(cap>=3))
            audit(self,7,self.ns['CNF'],r)
        for n,cnf,expected in [(0,(),'SAT'),(0,((),),'UNSAT'),(2,((1,),),'SAT'),
                              (2,((1,),(-1,2),(-2,)),'UNSAT')]:
            r=self.ns['cdcl'](n,cnf,budget=0,trace=True)
            self.assertEqual(r['verdict'],expected);self.assertEqual(r['decisions'],0)
            audit(self,n,cnf,r)

    def test_empty_duplicate_tautological_and_unused_variables(self):
        for n,cnf in [(4,()),(3,((1,-1),(2,2))), (2,((1,1),(1,),(-1,2,2))), (1,((),(1,-1)))]:
            r=self.ns['cdcl'](n,cnf,trace=True);audit(self,n,cnf,r)
            self.assertEqual(set(models(n,cnf)),set(models(n,r['clauses'])))
        self.assertEqual(self.ns['cdcl'](4,())['model'],(False,)*4)
        self.assertEqual(self.ns['normalize'](2,((1,1),(2,-2),())),((1,),()))

    def test_unsatisfiable_blocking_family_has_checked_resolution_learning(self):
        # Every total assignment has its own falsified clause.
        cnf=tuple(tuple(-(i+1) if bit else i+1 for i,bit in enumerate(a)) for a in product((False,True),repeat=4))
        r=self.ns['cdcl'](4,cnf,trace=True)
        self.assertEqual(r['verdict'],'UNSAT')
        self.assertTrue(r['learned']);self.assertGreater(r['resolutions'],0)
        audit(self,4,cnf,r)

    def test_validation_and_bilingual_contract(self):
        f=self.ns['cdcl']
        for n,cnf in [(-1,()),(True,()),(1,{}),(1,(0,)),(1,((0,),)),(1,((2,),)),(1,((True,),)),(1,((1.0,),))]:
            with self.assertRaises(ValueError):f(n,cnf)
        for kw in [dict(order=(True,)),dict(order=()),dict(order=(2,)),dict(budget=True),dict(budget=-1),dict(trace=1)]:
            with self.assertRaises(ValueError):f(1,((1,),),**kw)
        root=Path(__file__).resolve().parents[1]/'src/content/articles'
        texts=[(root/loc/'cdcl.mdx').read_text() for loc in ('en','zh')]
        for regex in (r'```python\n([\s\S]*?)```',r'\$\$([\s\S]*?)\$\$'):
            self.assertEqual(*[re.findall(regex,t) for t in texts])
        for t in texts:self.assertEqual(re.findall(r'<h2 id="([^"]+)"',t),['intuition','theory','implementation','limitations','exercises','research'])
        self.assertEqual(texts[0].count('<strong>Answer:</strong>'),4)
        self.assertEqual(texts[1].count('<strong>答案：</strong>'),4)


if __name__=='__main__':unittest.main()
