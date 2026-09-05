"""Truth assignments, bit-mask closure, and a separate refutation checker."""
import contextlib
import copy
import io
from itertools import product
from pathlib import Path
import random
import re
import unittest


def example():
    from test_sample_articles import example as published
    return published('resolution')

def models(n,clauses):
    answers=[]
    for row in product((False,True),repeat=n):
        falsified=False
        for clause in clauses:
            matches=sum(row[abs(p)-1]==(p>0) for p in clause)
            if matches==0: falsified=True;break
        if not falsified: answers.append(row)
    return answers


def bitmask_closure(n,clauses):
    present=set()
    for clause in clauses:
        positive=negative=0
        for p in clause:
            if p>0: positive |= 1<<(p-1)
            else: negative |= 1<<(-p-1)
        if positive & negative == 0: present.add((positive,negative))
    while True:
        extra=set()
        # Synchronous rounds over ordered pairs; no dynamic ID traversal.
        for p,q in present:
            for r,s in present:
                for i in range(n):
                    bit=1<<i
                    if p&bit and s&bit:
                        a,b=(p&~bit)|r,q|(s&~bit)
                        if a&b==0: extra.add((a,b))
        grown=present|extra
        if grown==present: break
        present=grown
    return {frozenset([i+1 for i in range(n) if p>>i&1]
                      +[-i-1 for i in range(n) if q>>i&1]) for p,q in present}


def verify_certificate(n,original,records,empty):
    """Strict independent output-format checker; True means a refutation."""
    checked=[]
    for cid,record in enumerate(records):
        if type(record) is not tuple or len(record)!=2: raise ValueError('record')
        clause,reason=record
        if (type(clause) is not tuple or any(type(p) is not int or not 1<=abs(p)<=n for p in clause)
                or tuple(sorted(set(clause)))!=clause): raise ValueError('clause')
        if any(-p in clause for p in clause): raise ValueError('tautological record')
        if type(reason) is not tuple or not reason: raise ValueError('reason')
        if reason[0]=='input':
            if len(reason)!=2 or type(reason[1]) is not int or not 0<=reason[1]<len(original):
                raise ValueError('input ID')
            expected=tuple(sorted(set(original[reason[1]])))
        elif reason[0]=='resolve':
            if len(reason)!=4: raise ValueError('resolution reason')
            _,left,right,pivot=reason
            if (any(type(i) is not int or not 0<=i<cid for i in (left,right))
                    or left>=right or type(pivot) is not int or pivot==0): raise ValueError('parents')
            a,b=list(checked[left]),list(checked[right])
            if pivot not in a or -pivot not in b: raise ValueError('pivot')
            a.remove(pivot);b.remove(-pivot)
            expected=tuple(sorted(dict.fromkeys(a+b)))
        else: raise ValueError('rule')
        if clause!=expected: raise ValueError('wrong conclusion')
        checked.append(clause)
    if empty is None: return False
    if type(empty) is not int or empty!=len(checked)-1 or empty<0: raise ValueError('empty ID')
    return checked[empty]==()


class ResolutionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns=example();cls.solve=staticmethod(cls.ns['resolution'])

    def audit(self,n,cnf,out):
        truth=models(n,cnf)
        self.assertEqual(verify_certificate(n,cnf,out['records'],out['empty']),out['verdict']=='UNSAT')
        for clause,_ in out['records']:
            for row in truth:
                self.assertTrue(any(row[abs(p)-1]==(p>0) for p in clause))
        if out['verdict']=='UNSAT': self.assertFalse(truth)
        elif out['verdict']=='SAT':
            self.assertTrue(truth);self.assertEqual(out['stop'],'saturated')
            self.assertEqual({frozenset(c) for c,_ in out['records']},bitmask_closure(n,cnf))
        else: self.assertEqual(out['stop'],'budget')
        k=len(out['records'])
        self.assertLessEqual(k,3**n)
        self.assertLessEqual(out['pairs'],k*(k-1)//2)
        self.assertLessEqual(out['attempts'],n*out['pairs'])
        inputs=sum(why[0]=='input' for _,why in out['records'])
        self.assertEqual(out['attempts'],k-inputs+out['tautologies']+out['duplicates'])

    def test_all_two_variable_cnfs_and_budgets(self):
        pool=[tuple(s*(i+1) for i,s in enumerate(signs) if s) for signs in product((-1,0,1),repeat=2)]
        for mask in range(1<<len(pool)):
            cnf=tuple(c for i,c in enumerate(pool) if mask>>i&1)
            full=self.solve(2,cnf);self.audit(2,cnf,full)
            for cap in (0,1,2,5,15):
                out=self.solve(2,cnf,budget=cap);self.audit(2,cnf,out)
                self.assertLessEqual(out['attempts'],cap)
                if out['verdict']=='UNKNOWN':self.assertEqual(out['attempts'],cap)

    def test_random_raw_models_and_complete_closures(self):
        rng=random.Random(56118)
        for i in range(260):
            n=i%5
            cnf=tuple(tuple(rng.choice((-1,1))*rng.randint(1,n) for _ in range(rng.randrange(1,5)))
                      for _ in range(rng.randrange(8))) if n else ((),) if i%3 else ()
            mutable=[list(c) for c in cnf];before=copy.deepcopy(mutable)
            for cap in (0,3,None):self.audit(n,cnf,self.solve(n,mutable,cap))
            self.assertEqual(mutable,before)
            a=self.solve(n,cnf);b=self.solve(n,tuple(reversed(cnf)))
            self.assertEqual(a['verdict'],b['verdict'])
            if a['verdict']=='SAT':
                self.assertEqual({frozenset(c) for c,_ in a['records']},
                                 {frozenset(c) for c,_ in b['records']})

    def test_every_single_pivot_preserves_consequence(self):
        pool=[frozenset(s*(i+1) for i,s in enumerate(signs) if s)
              for signs in product((-1,0,1),repeat=3)]
        checks=0
        for a,b in product(pool,repeat=2):
            for pivot in a:
                if -pivot in b:
                    r=self.ns['resolve_pair'](a,b,pivot)
                    for row in models(3,(a,b)):
                        self.assertTrue(any(row[abs(p)-1]==(p>0) for p in r))
                    checks+=1
        self.assertEqual(checks,486)

    def test_main_trace_and_budget_boundaries(self):
        cnf=self.ns['CNF'];a=self.solve(3,cnf)
        self.assertEqual((a['verdict'],a['empty'],a['attempts'],a['pairs'],a['duplicates']),('UNSAT',11,13,32,5))
        self.assertEqual(a['records'][8],((3,),('resolve',2,4,-2)))
        self.assertEqual(a['records'][11],((),('resolve',3,8,-3)))
        for cap in (0,3,6,12):self.assertEqual(self.solve(3,cnf,cap)['verdict'],'UNKNOWN')
        self.assertEqual(self.solve(3,cnf,13)['verdict'],'UNSAT')
        a=self.solve(3,cnf[:-1]);self.audit(3,cnf[:-1],a)
        self.assertEqual((a['attempts'],a['pairs'],len(a['records'])),(4,15,6))
        self.assertEqual(len(models(3,cnf[:-1])),3)
        self.assertEqual(self.solve(3,cnf[:-1],4)['verdict'],'SAT')
        learned=self.solve(2,((-1,2),(-1,-2)))
        self.assertIn(((-1,),('resolve',0,1,2)),learned['records'])
        self.assertEqual(len(models(2,((-1,2),(-1,-2)))),2)

    def test_empty_tautology_duplicates_and_ids(self):
        for n in (0,3):
            self.assertEqual(self.solve(n,(),0)['verdict'],'SAT')
            self.assertEqual(self.solve(n,((),),0)['verdict'],'UNSAT')
        cnf=((1,-1),(1,1),(1,),(-1,))
        out=self.solve(2,cnf)
        self.assertEqual(out['records'],(((1,),('input',1)),((-1,),('input',3)),((),('resolve',0,1,1))))
        self.audit(2,cnf,out)
        two=((1,2),(-1,-2))
        a=self.solve(2,two)
        self.assertEqual((a['verdict'],a['attempts'],a['tautologies'],len(a['records'])),('SAT',2,2,2))
        self.assertEqual(self.solve(2,two,1)['verdict'],'UNKNOWN')
        self.assertEqual(self.solve(2,two,2)['verdict'],'SAT')

    def test_reject_corrupted_certificates_and_bad_pivots(self):
        cnf=self.ns['CNF'];out=self.solve(3,cnf);records=out['records']
        for index,record in ((4,((2,3),('resolve',0,1,2))),
                             (4,((3,),('resolve',0,1,1))),
                             (4,((2,3),('resolve',4,1,1))),
                             (0,((1,2),('input',True))),
                             (11,((),('resolve',3,8,3)))):
            altered=records[:index]+(record,)+records[index+1:]
            with self.assertRaises(ValueError):verify_certificate(3,cnf,altered,11)
        with self.assertRaises(ValueError):verify_certificate(3,cnf,records,False)
        for pivot in (0,True,3,-1):
            with self.assertRaises(ValueError):self.ns['resolve_pair'](frozenset((1,2)),frozenset((-1,3)),pivot)
        # Executed wrong variant: cancel every complementary pair at once.
        a,b=frozenset((1,2)),frozenset((-1,-2))
        wrong=(a|b)-{p for p in a|b if -p in a|b}
        self.assertEqual(wrong,frozenset());self.assertEqual(len(models(2,(a,b))),2)
        for pivot in a:self.assertTrue(self.ns['resolve_pair'](a,b,pivot))
        # Keeping only a valid resolvent loses original requirements.
        self.assertEqual(len(models(3,((1,2),(-1,3)))),4)
        self.assertEqual(len(models(3,((2,3),))),6)

    def test_input_contract_and_determinism(self):
        for n,cnf in ((True,()),(-1,()),(0,None),(1,(None,)),(1,((0,),)),(1,((True,),)),(1,((1.0,),)),(1,((2,),))):
            with self.assertRaises(ValueError):self.solve(n,cnf)
        for cap in (-1,True,1.5):
            with self.assertRaises(ValueError):self.solve(0,(),cap)
        # Validate later input even if an earlier empty clause could settle it.
        with self.assertRaises(ValueError):self.solve(1,((),(2,)))
        self.assertEqual(self.solve(3,self.ns['CNF']),self.solve(3,self.ns['CNF']))

    def test_bilingual_structure_and_exact_code(self):
        paths=[Path(__file__).resolve().parents[1]/f'src/content/articles/{loc}/resolution.mdx' for loc in ('en','zh')]
        texts=[p.read_text() for p in paths]
        self.assertEqual(*[re.findall(r'```python\n([\s\S]*?)```',t) for t in texts])
        self.assertEqual(*[re.findall(r'\$\$([\s\S]*?)\$\$',t) for t in texts])
        for t in texts:
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',t),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(len(re.findall(r'<strong>(?:Answer:|答案：)</strong>',t)),4)


if __name__=='__main__':unittest.main()
