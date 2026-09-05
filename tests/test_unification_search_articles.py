"""Finite-term congruence closure and substitution checks independent of elimination."""
import contextlib
import copy
import io
from itertools import combinations_with_replacement,product
from pathlib import Path
import random
import re
import unittest


def example():
    from test_sample_articles import example as published
    return published('unification')

def variables(term):
    if term[0]=='v':return {term}
    return set().union(*(variables(a) for a in term[2])) if term[2] else set()


def apply(term,sub):
    # Separate simultaneous-substitution interpreter; replacement terms are not revisited.
    if term in sub:return sub[term]
    if term[0]=='v':return term
    return ('f',term[1],tuple(apply(a,sub) for a in term[2]))


def congruence_oracle(equations):
    # Unify term-node equivalence classes; no variable-binding substitution is constructed.
    nodes=[];index={}
    def add(t):
        if t not in index:
            index[t]=len(nodes);nodes.append(t)
            if t[0]=='f':
                for a in t[2]:add(a)
        return index[t]
    for a,b in equations:add(a);add(b)
    parent=list(range(len(nodes)))
    def root(i):
        while parent[i]!=i:i=parent[i]
        return i
    def merge(a,b):
        x,y=root(a),root(b)
        if x==y:return False
        parent[x]=y;return True
    for a,b in equations:merge(index[a],index[b])
    while True:
        groups={}
        for i,t in enumerate(nodes):
            if t[0]=='f':groups.setdefault(root(i),[]).append(t)
        change=False
        for terms in groups.values():
            first=terms[0];sig=(first[1],len(first[2]))
            for t in terms[1:]:
                if (t[1],len(t[2]))!=sig:return False
                for a,b in zip(first[2],t[2]):change=merge(index[a],index[b]) or change
        if not change:break
    edges={root(i):set() for i in range(len(nodes))}
    for i,t in enumerate(nodes):
        if t[0]=='f':edges[root(i)].update(root(index[a]) for a in t[2])
    done=set();active=set()
    def acyclic(v):
        if v in active:return False
        if v in done:return True
        active.add(v)
        if any(not acyclic(w) for w in edges[v]):return False
        active.remove(v);done.add(v);return True
    return all(acyclic(v) for v in edges)


def factors(patterns,targets):
    # One-way structural matching: parameters in patterns may instantiate; targets stay rigid.
    pending=list(zip(patterns,targets));bindings={}
    while pending:
        p,t=pending.pop()
        if p[0]=='v':
            if p in bindings and bindings[p]!=t:return False
            bindings[p]=t
        elif t[0]!='f' or p[1]!=t[1] or len(p[2])!=len(t[2]):return False
        else:pending.extend(zip(p[2],t[2]))
    return True


def verify(test,equations,result):
    exact=congruence_oracle(equations)
    test.assertEqual(result['status']=='unified',exact)
    if not exact:
        test.assertIsNone(result['substitution']);test.assertIn(result['reason'],('occurs','clash'));return
    sigma=result['substitution'];test.assertIsNone(result['reason'])
    for a,b in equations:test.assertEqual(apply(a,sigma),apply(b,sigma))
    domain=set(sigma)
    test.assertFalse(domain.intersection(set().union(*(variables(t) for t in sigma.values())) if sigma else set()))
    for t in [q for eq in equations for q in eq]+list(sigma.values()):
        test.assertEqual(apply(apply(t,sigma),sigma),apply(t,sigma))
    allvars=set().union(*(variables(t) for e in equations for t in e)) if equations else set()
    test.assertTrue(domain<=allvars)
    test.assertLessEqual(result['bindings'],len(allvars))


class UnificationChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.ns=example()

    def test_worked_example_and_parameter_retention(self):
        n=self.ns;X,Y,Z=n['X'],n['Y'],n['Z'];a=n['a'];F=n['F']
        r=n['unify'](n['EQUATIONS'],True);verify(self,n['EQUATIONS'],r)
        self.assertEqual(r['substitution'],{X:F('wrap',a),Y:a,Z:a})
        self.assertEqual((r['steps'],r['bindings'],r['decompositions']),(5,3,2))
        r=n['unify'](((X,F('wrap',Y)),));self.assertEqual(r['substitution'],{X:F('wrap',Y)})
        self.assertNotIn(Y,r['substitution'])

    def test_exhaustive_small_equation_systems_and_ground_factorization(self):
        n=self.ns;X,Y=n['X'],n['Y'];a,b=n['a'],n['b'];F=n['F']
        terms=[X,Y,a,b]+[F('f',t) for t in (X,Y,a,b)]
        equations=list(product(terms,repeat=2));count=0;ground_solutions=0
        ground=(a,b,F('f',a),F('f',b),F('f',F('f',a)),F('f',F('f',b)))
        for eqs in [()]+[(e,) for e in equations]+list(combinations_with_replacement(equations,2)):
            r=n['unify'](eqs);verify(self,eqs,r);count+=1
            for gx,gy in product(ground,repeat=2):
                tau={X:gx,Y:gy}
                if all(apply(u,tau)==apply(v,tau) for u,v in eqs):
                    self.assertEqual(r['status'],'unified');sigma=r['substitution']
                    self.assertTrue(factors([apply(v,sigma) for v in (X,Y)],[tau[v] for v in (X,Y)]))
                    ground_solutions+=1
        self.assertEqual(count,2145);self.assertGreater(ground_solutions,1000)

    def test_seeded_random_systems_and_renaming_invariance(self):
        n=self.ns;V,F=n['V'],n['F'];rng=random.Random(26090631)
        vars=[V('A'),V('B'),V('C'),V('D')];rename={v:V('renamed'+str(i),'fresh') for i,v in enumerate(reversed(vars))}
        def term(depth):
            if depth==0 or rng.randrange(3)==0:return rng.choice(vars+[F('a'),F('b')])
            return F(rng.choice(('f','g')),*(term(depth-1) for _ in range(rng.randrange(1,3))))
        for _ in range(700):
            eqs=[(term(2),term(2)) for _ in range(rng.randrange(0,6))];before=copy.deepcopy(eqs)
            r=n['unify'](eqs,True);verify(self,eqs,r)
            renamed=[(apply(a,rename),apply(b,rename)) for a,b in eqs]
            rr=n['unify'](renamed,True);verify(self,renamed,rr)
            self.assertEqual((r['status'],r['reason'],r['steps'],r['bindings'],r['decompositions']),
                             (rr['status'],rr['reason'],rr['steps'],rr['bindings'],rr['decompositions']))
            if r['status']=='unified':self.assertEqual(rr['substitution'],{rename[v]:apply(t,rename) for v,t in r['substitution'].items()})
            shuffled=list(reversed(eqs));rs=n['unify'](shuffled);verify(self,shuffled,rs)
            if r['status']=='unified':
                self.assertTrue(factors([apply(v,r['substitution']) for v in vars],[apply(v,rs['substitution']) for v in vars]))
                self.assertTrue(factors([apply(v,rs['substitution']) for v in vars],[apply(v,r['substitution']) for v in vars]))
            self.assertEqual(eqs,before)

    def test_cycles_repeated_variables_symbol_and_arity_clashes(self):
        n=self.ns;X,Y=n['X'],n['Y'];a,b=n['a'],n['b'];F=n['F']
        for eqs,reason in [(((X,F('f',X)),),'occurs'),(((X,Y),(Y,F('f',X))),'occurs'),
                           (((F('p',X,X),F('p',a,b)),),'clash'),(((a,b),),'clash'),
                           (((F('f',a),F('g',a)),),'clash'),(((F('f',a),F('f',a,b)),),'clash')]:
            r=n['unify'](eqs);verify(self,eqs,r);self.assertEqual(r['reason'],reason)
        for eqs in [(),((X,X),),((X,Y),(Y,X)),((F('p',X,X),F('p',a,a)),)]:verify(self,eqs,n['unify'](eqs))
        self.assertEqual(n['unify'](())['substitution'],{})

    def test_simultaneous_application_composition_and_scope(self):
        n=self.ns;X,Y,Z=n['X'],n['Y'],n['Z'];a=n['a'];F=n['F'];V=n['V']
        self.assertEqual(n['substitute'](X,{X:Y,Y:a}),Y)
        self.assertEqual(n['compose']({X:Y},{Y:a}),{X:a,Y:a})
        choices=({}, {X:Y}, {Y:a}, {X:F('f',Y),Z:X}, {X:Y,Y:X}, {X:F('f',X)})
        terms=(X,Y,Z,a,F('p',X,F('f',Y)))
        for first,after in product(choices,repeat=2):
            combined=n['compose'](first,after)
            for t in terms:self.assertEqual(apply(t,combined),apply(apply(t,first),after))
        shared=((V('X','rule'),F('f',V('X','rule'))),)
        apart=((V('X','rule1'),F('f',V('X','rule2'))),)
        self.assertEqual(n['unify'](shared)['status'],'failure')
        r=n['unify'](apart);verify(self,apart,r)
        self.assertEqual(r['substitution'],{V('X','rule1'):F('f',V('X','rule2'))})
        # Simultaneous substitutions may be non-idempotent; cycles are not chased.
        self.assertEqual(n['substitute'](X,{X:F('f',X)}),F('f',X))

    def test_expansion_family_and_step_counts(self):
        n=self.ns;V,F=n['V'],n['F']
        def size(t):return 1 if t[0]=='v' else 1+sum(size(a) for a in t[2])
        for k in range(9):
            xs=[V(str(i),'chain') for i in range(k+1)]
            eqs=tuple((xs[i],F('pair',xs[i+1],xs[i+1])) for i in range(k))+((xs[k],F('a')),)
            r=n['unify'](eqs);verify(self,eqs,r)
            self.assertEqual(size(r['substitution'][xs[0]]),2**(k+1)-1)
            self.assertEqual((r['steps'],r['bindings'],r['decompositions']),(k+1,k+1,0))

    def test_display_preserves_scope_name_pairs_and_quotes_function_names(self):
        n=self.ns;V,F=n['V'],n['F']
        left,right=V('c','a:b'),V('b:c','a')
        r=n['unify'](((left,F('left')),(right,F('right'))))
        shown=n['show_substitution'](r['substitution'])
        self.assertEqual(shown,{('a:b','c'):'left',('a','b:c'):'right'})
        self.assertNotEqual(n['show'](left),n['show'](right))
        self.assertNotEqual(n['show'](F('a(b)')),n['show'](F('a',F('b'))))
        labels=('plain','a:b','b:c','a(b)',"q'quote",'two words','(x,y)')
        variables=[V(name,scope) for name in labels for scope in labels]
        self.assertEqual(len({n['show'](v) for v in variables}),len(variables))
        constants=[F(name) for name in labels]
        self.assertEqual(len({n['show'](v) for v in variables+constants}),len(variables)+len(constants))

    def test_invalid_inputs_and_trace_contract(self):
        n=self.ns;X,a=n['X'],n['a']
        for eqs in [iter(()),{},(X,),((X,),),((X,a,a),),((('v','query',''),a),),
                    ((('v',True,'X'),a),),((('f','f',[a]),a),),((('f',1,()),a),),((True,a),)]:
            with self.assertRaises(ValueError):n['unify'](eqs)
        with self.assertRaises(ValueError):n['unify']((),trace=1)
        self.assertEqual(n['unify'](((X,a),))['events'],())
        r=n['unify'](n['EQUATIONS'],True)
        self.assertEqual(sum(e[0]=='equation' for e in r['events']),r['steps'])
        self.assertEqual(sum(e[0]=='bind' for e in r['events']),r['bindings'])
        self.assertEqual(sum(e[0]=='decompose' for e in r['events']),r['decompositions'])

    def test_bilingual_contract(self):
        paths=[Path(__file__).resolve().parents[1]/f'src/content/articles/{loc}/unification.mdx' for loc in ('en','zh')]
        texts=[x.read_text() for x in paths]
        for pattern in (r'```python\n([\s\S]*?)```',r'\$\$([\s\S]*?)\$\$'):
            self.assertEqual(*[re.findall(pattern,t) for t in texts])
        for t in texts:self.assertEqual(re.findall(r'<h2 id="([^"]+)"',t),['intuition','theory','implementation','limitations','exercises','research'])
        self.assertEqual(texts[0].count('<strong>Answer:</strong>'),4)
        self.assertEqual(texts[1].count('<strong>答案：</strong>'),4)


if __name__=='__main__':unittest.main()
