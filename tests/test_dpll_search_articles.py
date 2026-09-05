"""Truth-function oracles and independent trace checks for DPLL."""
import contextlib
import copy
import io
from itertools import product
from pathlib import Path
import random
import re
import unittest


def code_text():
    published=Path(__file__).resolve().parents[1]/'src/content/articles/en/dpll.mdx'
    return re.search(r'```python\n([\s\S]*?)```',published.read_text())[1]


def example(code=None):
    code=code_text() if code is None else code
    ns={}
    with contextlib.redirect_stdout(io.StringIO()): exec(code,ns)
    return ns


def truth_models(n,clauses):
    # Each integer bit vector is evaluated directly, without normalize/restrict.
    answer=[]
    for bits in range(1 << n):
        ok=True
        for clause in clauses:
            satisfied=False
            for lit in clause:
                value=(bits >> (abs(lit)-1)) & 1
                satisfied |= value == (1 if lit > 0 else 0)
            ok &= satisfied
        if ok: answer.append(tuple(bool(bits & (1 << i)) for i in range(n)))
    return answer


def residual_sets(clauses,partial):
    result=[]
    for clause in clauses:
        unique=set(clause)
        if any(-lit in unique for lit in unique): continue
        if any(abs(lit) in partial and partial[abs(lit)] == (lit > 0) for lit in unique): continue
        result.append(unique-{lit for lit in unique if abs(lit) in partial})
    return result


def audit(test,n,clauses,result):
    models=truth_models(n,clauses)
    stack=[]
    witness=None
    for kind,depth,*args in result['events']:
        if kind=='enter':
            partial=dict(args[0])
            test.assertEqual(depth,len(stack))
            expected={} if not stack else stack[-1]['local'] | {abs(stack[-1]['pending']):stack[-1]['pending']>0}
            test.assertEqual(partial,expected)
            stack.append({'entry':partial.copy(),'local':partial,'tried':[],'pending':None})
            continue
        test.assertEqual(depth,len(stack)-1)
        frame=stack[-1]
        residual=residual_sets(clauses,frame['local'])
        if kind=='unit':
            lit=args[0]
            test.assertIn({lit},residual)
            test.assertNotIn(abs(lit),frame['local'])
            frame['local'][abs(lit)]=lit>0
        elif kind=='decision':
            lit=args[0]
            test.assertTrue(residual)
            test.assertFalse(any(len(c)<=1 for c in residual))
            variable=min(abs(x) for clause in residual for x in clause)
            test.assertEqual(lit,variable if frame['tried'] else -variable)
            test.assertNotIn(variable,frame['local'])
            frame['tried'].append(lit)
            frame['pending']=lit
        elif kind=='conflict':
            test.assertIn(set(),residual)
        elif kind=='model':
            witness=args[0]
            test.assertFalse(residual)
            test.assertIn(witness,models)
            test.assertEqual(witness,tuple(frame['local'].get(i,False) for i in range(1,n+1)))
        elif kind=='return':
            verdict=args[0]
            extensions=[m for m in models if all(m[i-1]==v for i,v in frame['entry'].items())]
            if verdict=='UNSAT': test.assertFalse(extensions)
            elif verdict=='SAT': test.assertIn(witness,extensions)
            else: test.assertEqual(verdict,'UNKNOWN')
            stack.pop()
        else: test.fail(kind)
    test.assertFalse(stack)
    test.assertEqual(witness,result['model'])
    for event_name,counter in [('decision','decisions'),('unit','propagations'),('enter','nodes'),('conflict','conflicts')]:
        test.assertEqual(sum(e[0]==event_name for e in result['events']),result[counter])


class DPLLChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns=example();cls.solve=staticmethod(cls.ns['dpll'])

    def test_all_512_two_variable_formulas_and_decision_budgets(self):
        clauses=[(),(1,),(-1,),(2,),(-2,),(1,2),(1,-2),(-1,2),(-1,-2)]
        calls=0
        for mask in range(512):
            formula=tuple(c for i,c in enumerate(clauses) if mask & (1 << i))
            models=truth_models(2,formula)
            for budget in (0,1,2,3,4,None):
                r=self.solve(2,formula,budget,True)
                audit(self,2,formula,r)
                if r['verdict']=='SAT':
                    self.assertIn(r['model'],models)
                    self.assertEqual(r['model'],min(models))
                    self.assertEqual(r['stop'],'witness')
                elif r['verdict']=='UNSAT':
                    self.assertFalse(models);self.assertEqual(r['stop'],'exhausted')
                else:
                    self.assertEqual(r['stop'],'budget');self.assertEqual(r['decisions'],budget)
                if budget is None: self.assertEqual(r['verdict'],'SAT' if models else 'UNSAT')
                calls+=1
        self.assertEqual(calls,3072)

    def test_restriction_preserves_exact_conditional_models(self):
        clauses=[(),(1,),(-1,),(2,),(-2,),(1,2),(1,-2),(-1,2),(-1,-2)]
        for mask in range(512):
            raw=tuple(c for i,c in enumerate(clauses) if mask & (1 << i))
            normalized=self.ns['normalize'](2,raw)
            original=truth_models(2,raw)
            for lit in (1,-1,2,-2):
                matches=lambda model:model[abs(lit)-1]==(lit>0)
                reduced=self.ns['restrict'](normalized,lit)
                self.assertEqual([m for m in truth_models(2,reduced) if matches(m)],
                                 [m for m in original if matches(m)])

    def test_random_unsimplified_formulas_and_input_preservation(self):
        rng=random.Random(903061)
        for _ in range(240):
            n=rng.randrange(7)
            literals=tuple(range(1,n+1))+tuple(range(-n,0))
            raw=[rng.choices(literals,k=rng.randrange(8)) if literals else [] for _ in range(rng.randrange(9))]
            before=copy.deepcopy(raw)
            exact=truth_models(n,raw)
            for budget in (0,1,3,None):
                r=self.solve(n,raw,budget,True)
                audit(self,n,raw,r)
                if r['verdict']=='SAT': self.assertEqual(r['model'],min(exact))
                if r['verdict']=='UNSAT': self.assertFalse(exact)
                if budget is None: self.assertNotEqual(r['verdict'],'UNKNOWN')
            self.assertEqual(raw,before)
            reordered=self.solve(n,list(reversed(raw)))
            self.assertEqual(reordered['verdict'],'SAT' if exact else 'UNSAT')

    def test_backtracking_example_root_propagation_and_exact_cap(self):
        f=self.ns['FORMULA']
        self.assertEqual(len(truth_models(4,f)),2)
        for budget,verdict,counts in [(0,'UNKNOWN',(0,0,0)),(1,'UNKNOWN',(1,1,1)),
                                     (2,'SAT',(2,3,1)),(None,'SAT',(2,3,1))]:
            r=self.solve(4,f,budget,True)
            self.assertEqual(r['verdict'],verdict)
            self.assertEqual(tuple(r[k] for k in ('decisions','propagations','conflicts')),counts)
            audit(self,4,f,r)
        self.assertEqual(self.solve(4,f,2)['model'],(True,False,True,True))
        forced=self.solve(4,f+((-4,),),0,True)
        self.assertEqual((forced['verdict'],forced['decisions'],forced['propagations']),('UNSAT',0,4))
        audit(self,4,f+((-4,),),forced)
        hard=((1,2),(1,-2),(-1,2),(-1,-2))
        self.assertEqual(self.solve(2,hard,1)['verdict'],'UNKNOWN')
        r=self.solve(2,hard,2)
        self.assertEqual((r['verdict'],r['decisions'],r['conflicts']),('UNSAT',2,2))
        nested=((1,2,3),(1,2,-3),(1,-2,4),(-4,5))
        self.assertEqual(self.solve(5,nested,2)['verdict'],'UNKNOWN')
        r=self.solve(5,nested,3,True)
        self.assertEqual((r['verdict'],r['model']),('SAT',(False,True,False,True,True)))
        audit(self,5,nested,r)

    def test_empty_tautological_duplicate_and_unused_variables(self):
        self.assertEqual(self.solve(0,(),0)['model'],())
        self.assertEqual(self.solve(0,((),),0)['verdict'],'UNSAT')
        self.assertEqual(self.solve(5,(),0)['model'],(False,)*5)
        self.assertEqual(self.solve(3,((1,1),),0)['model'],(True,False,False))
        raw=((1,-1),(-1,),(-1,-1))
        self.assertEqual(self.solve(2,raw,0)['model'],(False,False))
        self.assertEqual(self.ns['normalize'](2,((2,1),(1,2),(1,-1),(),())),((2,1),()))
        # A pure literal is not required in every satisfying assignment.
        models=truth_models(2,((1,2),))
        self.assertEqual(len(models),3)
        self.assertEqual(sum(m[0] for m in models),2)
        self.assertEqual(self.solve(2,((1,2),))['model'],(False,True))

    def test_bad_variants_are_detected_by_real_counterexamples(self):
        bad=example(code_text().replace('for literal in (-variable, variable):','for literal in (-variable,):'))
        self.assertEqual(bad['dpll'](4,self.ns['FORMULA'])['verdict'],'UNSAT')
        self.assertTrue(truth_models(4,self.ns['FORMULA']))  # A failed first branch proves too little.
        bad=example()
        bad['restrict']=lambda clauses,lit:tuple(c for c in clauses if lit not in c and -lit not in c)
        false_sat=bad['dpll'](1,((1,),(-1,)))
        self.assertEqual(false_sat['verdict'],'SAT')
        self.assertFalse(truth_models(1,((1,),(-1,))))
        bad=example();original=bad['normalize']
        bad['normalize']=lambda n,clauses:tuple(c for c in original(n,clauses) if c)
        self.assertEqual(bad['dpll'](0,((),))['verdict'],'SAT')
        self.assertFalse(truth_models(0,((),)))

    def test_invalid_contract_and_deterministic_results(self):
        invalid=[(-1,()),(True,()),(1,iter(())),(1,(set((1,)),)),(1,((0,),)),
                 (1,((True,),)),(1,((2,),)),(1,((1.0,),)),(0,((1,),))]
        for n,clauses in invalid:
            with self.assertRaises(ValueError):self.solve(n,clauses)
        for kwargs in (dict(budget=True),dict(budget=-1),dict(budget=.5),dict(trace=1)):
            with self.assertRaises(ValueError):self.solve(1,(),**kwargs)
        self.assertEqual(self.solve(4,self.ns['FORMULA'],trace=True),self.solve(4,self.ns['FORMULA'],trace=True))
        self.assertEqual(self.solve(4,self.ns['FORMULA'])['events'],())

    def test_bilingual_code_math_anchors_and_answers(self):
        root=Path(__file__).resolve().parents[1]
        paths=[root/f'src/content/articles/{locale}/dpll.mdx' for locale in ('en','zh')]
        texts=[p.read_text() for p in paths]
        for pattern in (r'```python\n([\s\S]*?)```',r'\$\$([\s\S]*?)\$\$'):
            self.assertEqual(*[re.findall(pattern,t) for t in texts])
        for text in texts:
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',text),
                             ['intuition','theory','implementation','limitations','exercises','research'])
        self.assertEqual(texts[0].count('<strong>Answer:</strong>'),4)
        self.assertEqual(texts[1].count('<strong>答案：</strong>'),4)


if __name__=='__main__':unittest.main()
