"""Relational-algebra semantics, separate from the recursive environment evaluator."""
import contextlib
import copy
import io
import itertools
import json
from pathlib import Path
import random
import re
import unittest


def article_example():
    from test_sample_articles import example as published
    return published('first-order-logic')

def relational_oracle(domain,constants,functions,predicates,formula,environment):
    # Use a relation of all satisfying complete valuations, with quantifier projection.
    names=set()
    def collect(node):
        if type(node) is not tuple:return
        if len(node)==2 and node[0]=='v':names.add(node[1])
        if len(node)==3 and node[0] in ('forall','exists'):names.add(node[1])
        for child in node:
            if type(child) is tuple:collect(child)
    collect(formula)
    names=tuple(sorted(names));universe=set(itertools.product(domain,repeat=len(names)))
    def term_column(term):
        if term[0]=='v':return {row:row[names.index(term[1])] for row in universe}
        if term[0]=='c':return {row:constants[term[1]] for row in universe}
        columns=[term_column(child) for child in term[2]]
        table=functions[term[1]][1]
        return {row:table[tuple(column[row] for column in columns)] for row in universe}
    def relation(node):
        tag=node[0]
        if tag=='eq':
            left,right=term_column(node[1]),term_column(node[2])
            return {row for row in universe if left[row]==right[row]}
        if tag=='rel':
            cols=[term_column(t) for t in node[2]]
            return {row for row in universe if tuple(col[row] for col in cols) in predicates[node[1]][1]}
        if tag=='not':return universe-relation(node[1])
        if tag in ('and','or','implies'):
            left,right=relation(node[1]),relation(node[2])
            return left&right if tag=='and' else left|right if tag=='or' else (universe-left)|right
        position=names.index(node[1]);body=relation(node[2])
        def project(row):return row[:position]+row[position+1:]
        groups={}
        for row in body:groups[project(row)]=groups.get(project(row),0)+1
        accepted={key for key,count in groups.items() if tag=='exists' or count==len(domain)}
        return {row for row in universe if project(row) in accepted}
    row=tuple(environment.get(name,domain[0]) for name in names)
    return row in relation(formula)


def subsets(values):
    return [set(v for bit,v in zip(bits,values) if bit)
            for bits in itertools.product((False,True),repeat=len(values))]


class FirstOrderLogicChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.ns=article_example();cls.Structure=cls.ns['FiniteStructure']

    def test_example_counts_and_shadow_restore(self):
        m=self.ns['model']
        for name,expected in [('each_has_someone',(True,10,12,9)),('one_helps_everyone',(False,8,8,7)),('function_agrees',(True,4,9,3))]:
            r=m.check(self.ns[name])
            self.assertEqual(tuple(r[k] for k in ('value','formulas','terms','bindings')),expected)
            self.assertEqual(r['free'],())
        env={'x':'Chen'}
        r=m.check(self.ns['shadowing'],env)
        self.assertEqual(r,dict(value=False,free=('x',),formulas=4,terms=5,bindings=1))
        self.assertEqual(env,{'x':'Chen'})

    def test_all_three_person_relations_and_quantifier_order(self):
        domain=('Ada','Bert','Chen');rows=list(itertools.product(domain,repeat=2))
        each=one=0
        for table in subsets(rows):
            m=self.Structure(domain,{}, {}, {'Helps':(2,table)})
            a=m.check(self.ns['each_has_someone'])['value']
            b=m.check(self.ns['one_helps_everyone'])['value']
            # Row/column nonemptiness counts are independent of the formula evaluator.
            self.assertEqual(a,all(sum(x==person for x,y in table)>0 for person in domain))
            self.assertEqual(b,any(sum(y==person for x,y in table)==3 for person in domain))
            self.assertFalse(b and not a)
            each+=a;one+=b
        self.assertEqual((each,one),(343,169))

    def test_all_two_element_structures_against_relational_algebra(self):
        rng=random.Random(16093)
        domain=('a','b');x,y=('v','x'),('v','y')
        def term(depth=0):
            base=rng.choice((x,y,('c','leader')))
            return ('f','next',(base,)) if depth and rng.randrange(2) else base
        def formula(depth):
            if depth==0:
                return ('eq',term(1),term(1)) if rng.randrange(2) else ('rel','Helps',(term(1),term(1)))
            tag=rng.choice(('not','and','or','implies','forall','exists'))
            if tag=='not':return (tag,formula(depth-1))
            if tag in ('forall','exists'):return (tag,rng.choice(('x','y')),formula(depth-1))
            return (tag,formula(depth-1),formula(depth-1))
        formulas=[formula(rng.randrange(1,5)) for _ in range(80)]
        runs=0
        for output in itertools.product(domain,repeat=2):
            functions={'next':(1,dict(zip(((v,) for v in domain),output)))}
            for leader in domain:
                constants={'leader':leader}
                for table in subsets(list(itertools.product(domain,repeat=2))):
                    predicates={'Helps':(2,table)}
                    m=self.Structure(domain,constants,functions,predicates)
                    for f in formulas:
                        for values in itertools.product(domain,repeat=2):
                            env=dict(zip(('x','y'),values))
                            expected=relational_oracle(domain,constants,functions,predicates,f,env)
                            self.assertEqual(m.check(f,env)['value'],expected)
                            runs+=1
        self.assertEqual(runs,40960)

    def test_shadowing_alpha_renaming_and_capture(self):
        x,y,z=('v','x'),('v','y'),('v','z')
        domain=('a','b')
        for table in subsets(list(itertools.product(domain,repeat=2))):
            m=self.Structure(domain,{}, {}, {'H':(2,table)})
            original=('forall','x',('and',('rel','H',(x,x)),('exists','x',('rel','H',(x,y)))))
            renamed=('forall','x',('and',('rel','H',(x,x)),('exists','z',('rel','H',(z,y)))))
            for value in domain:
                env={'x':value,'y':value}
                self.assertEqual(m.check(original,env)['value'],m.check(renamed,env)['value'])
                self.assertEqual(env,{'x':value,'y':value})
            self.assertEqual(m.free_variables(original),{'y'})
        m=self.Structure(domain,{}, {}, {'H':(2,{('a','a'),('b','b')})})
        captured=('forall','y',('rel','H',(y,y)))
        safe=('forall','z',('rel','H',(y,z)))
        self.assertTrue(m.check(captured)['value'])
        self.assertFalse(m.check(safe,{'y':'a'})['value'])

    def test_finite_injective_functions_and_missing_range(self):
        x,y,z=('v','x'),('v','y'),('v','z')
        fx,fy=('f','f',(x,)),('f','f',(y,))
        injective=('forall','x',('forall','y',('implies',('eq',fx,fy),('eq',x,y))))
        missed=('exists','z',('forall','x',('not',('eq',fx,z))))
        sentence=('and',injective,missed)
        tested=0
        for size in range(1,5):
            domain=tuple(str(i) for i in range(size))
            for output in itertools.product(domain,repeat=size):
                m=self.Structure(domain,{}, {'f':(1,dict(zip(((v,) for v in domain),output)))},{})
                self.assertEqual(m.check(injective)['value'],len(set(output))==size)
                self.assertEqual(m.check(missed)['value'],len(set(output))<size)
                self.assertFalse(m.check(sentence)['value'])
                tested+=1
        self.assertEqual(tested,288)

    def test_function_totality_higher_arity_and_alias_constants(self):
        domain=('a','b');rows=list(itertools.product(domain,repeat=2))
        table={row:row[0] for row in rows}
        m=self.Structure(domain,{'first':'a','alias':'a'}, {'left':(2,table)}, {'P':(1,[])})
        self.assertTrue(m.check(('eq',('c','first'),('c','alias')))['value'])
        self.assertFalse(m.check(('rel','P',(('c','first'),)))['value'])
        x,y=('v','x'),('v','y')
        self.assertTrue(m.check(('forall','x',('forall','y',('eq',('f','left',(x,y)),x))))['value'])
        for missing in rows:
            partial={key:value for key,value in table.items() if key!=missing}
            with self.assertRaises(ValueError):self.Structure(domain,{}, {'left':(2,partial)},{})
        nested=('f','left',(('f','left',(x,y)),('f','left',(y,x))))
        self.assertTrue(m.check(('forall','x',('forall','y',('eq',nested,x))))['value'])
        self.assertEqual(m.free_variables(('exists','x',('eq',y,y))),{'y'})

    def test_invalid_input_dead_branches_and_input_preservation(self):
        domain=['a','b'];constants={'c':'a'};functions={'f':(1,{('a',):'b',('b',):'a'})};predicates={'P':(1,[('a',)])}
        before=copy.deepcopy((domain,constants,functions,predicates))
        m=self.Structure(domain,constants,functions,predicates)
        self.assertEqual((domain,constants,functions,predicates),before)
        constants['c']='b';functions['f'][1][('a',)]='a';predicates['P'][1].clear();domain[0]='changed'
        self.assertTrue(m.check(('rel','P',(('c','c'),)))['value'])
        cases=[((),{}, {},{}), (('a','a'),{}, {},{}), (('a',),{'c':'b'}, {},{}),
               (('a',),{}, {'f':(1,{})},{}), (('a',),{}, {'f':(1,{('a',):'b'})},{}),
               (('a',),{}, {'f':(True,{('a',):'a'})},{}), (('a',),{}, {},{'P':(1,{('b',)})}),
               (('a',),{'c':'a'}, {'c':(1,{('a',):'a'})},{}), (('a',),{}, {},{'P':(1,{()})})]
        for args in cases:
            with self.assertRaises(ValueError):self.Structure(*args)
        true=('eq',('c','c'),('c','c'))
        invalid=[('or',true,('rel','unknown',())),('and',('not',true),('f','f',(('c','c'),))),
                 ('eq',('f','f',()),('c','c')),('forall',[],true),['not',true]]
        for f in invalid:
            with self.assertRaises(ValueError):m.check(f)
        open_formula=('or',true,('eq',('v','x'),('v','x')))
        with self.assertRaises(ValueError):m.check(open_formula)
        self.assertTrue(m.check(open_formula,{'x':'a'})['value'])
        for env in ({'x':'outside'},{True:'a'},{'':'a'},[],{'x':True}):
            with self.assertRaises(ValueError):m.check(true,env)

    def test_bilingual_contract(self):
        paths=[Path(__file__).resolve().parents[1]/f'src/content/articles/{loc}/first-order-logic.mdx' for loc in ('en','zh')]
        texts=[p.read_text() for p in paths]
        for regex in (r'```python\n([\s\S]*?)```',r'\$\$([\s\S]*?)\$\$'):
            self.assertEqual(*[re.findall(regex,t) for t in texts])
        for t in texts:
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',t),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(json.loads(t.split('---',2)[1])['review'],'checked')
        self.assertEqual(texts[0].count('<strong>Answer:</strong>'),4)
        self.assertEqual(texts[1].count('<strong>答案：</strong>'),4)

if __name__=='__main__':unittest.main()
