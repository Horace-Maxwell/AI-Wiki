"""Formula-model oracle for the explicitly restricted ontology rule fragment."""
from pathlib import Path
from itertools import product
import contextlib,copy,io,random,re,unittest
ARTICLES=Path(__file__).resolve().parents[1]/'src/content/articles'
DOCS=[(ARTICLES/lang/'ontologies.mdx').read_text() for lang in ('en','zh')]
CODE=re.search(r'```python\n(.*?)\n```',DOCS[0],re.S)[1]
ns={}
with contextlib.redirect_stdout(io.StringIO()):exec(CODE,ns)


def model_family(individuals,classes,properties,sc,sp,dom,ran):
    universe=[('sc',a,b) for a,b in product(classes,repeat=2)]
    universe += [('sp',a,b) for a,b in product(properties,repeat=2)]
    universe += [('ty',a,c) for a in individuals for c in classes]
    universe += [('tr',a,p,b) for a in individuals for p in properties for b in individuals]
    bit={atom:1<<i for i,atom in enumerate(universe)}
    force=sum(bit[('sc',c,c)] for c in classes)+sum(bit[('sp',p,p)] for p in properties)
    for a,b in sc:force |= bit[('sc',a,b)]
    for a,b in sp:force |= bit[('sp',a,b)]
    implications=[]
    def rule(premises,head):
        mask=0
        for a in premises:mask |= bit[a]
        implications.append((mask,bit[head]))
    for a,b,c in product(classes,repeat=3):rule([('sc',a,b),('sc',b,c)],('sc',a,c))
    for a,b,c in product(properties,repeat=3):rule([('sp',a,b),('sp',b,c)],('sp',a,c))
    for x in individuals:
        for c,d in product(classes,repeat=2):rule([('ty',x,c),('sc',c,d)],('ty',x,d))
        for y in individuals:
            for p,q in product(properties,repeat=2):rule([('tr',x,p,y),('sp',p,q)],('tr',x,q,y))
            for p,c in dom:rule([('tr',x,p,y)],('ty',x,c))
            for p,c in ran:rule([('tr',x,p,y)],('ty',y,c))
    free=[b for b in bit.values() if not force & b]
    models=[]
    for assignment in range(1<<len(free)):
        world=force
        for i,b in enumerate(free):
            if assignment>>i&1:world |= b
        if all(world & a != a or world & h for a,h in implications):models.append(world)
    assert models
    return universe,bit,models


def intersection(universe,bit,models,types,triples):
    seed=0
    for x,c in types:seed |= bit[('ty',x,c)]
    for x,p,y in triples:seed |= bit[('tr',x,p,y)]
    meet=(1<<len(universe))-1
    for world in models:
        if world & seed==seed:meet &= world
    return {a for a,b in bit.items() if meet & b}


def actual_atoms(result):
    return {('ty',*a) for a in result['types']} | {('tr',*a) for a in result['triples']} | {('sc',*a) for a in result['subclass']} | {('sp',*a) for a in result['subproperty']}


class OntologiesArticleTests(unittest.TestCase):
    def test_main_competency_questions_and_exact_work(self):
        r=ns['materialize'](ns['TYPES'],ns['TRIPLES'],**ns['SCHEMA']);D,V=ns['D'],ns['V']
        self.assertEqual((r['rounds'],r['tests']),(3,568))
        self.assertEqual(tuple(len(r[k]) for k in ('types','triples','subclass','subproperty')),(9,3,10,4))
        self.assertEqual(sorted(x for x,c in r['types'] if c==V+'Work'),[D+'work7',D+'work9'])
        self.assertEqual([(s,o) for s,p,o in r['triples'] if p==V+'createdBy'],[(D+'work7',D+'ada')])
        self.assertIn((D+'ada',V+'Person'),r['types'])
        self.assertNotIn((D+'work9',V+'Exhibition'),r['types'])

    def test_truth_models_one_individual_two_classes_two_properties(self):
        rng=random.Random(601231);C=('C','D');P=('p','q');I=('x',)
        raw_sc=[('C','D'),('D','C')];raw_sp=[('p','q'),('q','p')]
        dr=list(product(P,C));runs=0
        for _ in range(128):
            sc=tuple(a for a in raw_sc if rng.randrange(2));sp=tuple(a for a in raw_sp if rng.randrange(2))
            dom=tuple(a for a in dr if rng.randrange(2));ran=tuple(a for a in dr if rng.randrange(2))
            u,b,m=model_family(I,C,P,sc,sp,dom,ran)
            for mask in range(16):
                ty=tuple(('x',c) for i,c in enumerate(C) if mask>>i&1)
                tr=tuple(('x',p,'x') for i,p in enumerate(P,2) if mask>>i&1)
                result=ns['materialize'](ty,tr,sc+tuple((c,c) for c in C),sp+tuple((p,p) for p in P),dom,ran)
                self.assertEqual(actual_atoms(result),intersection(u,b,m,ty,tr));runs+=1
        self.assertEqual(runs,2048)

    def test_truth_models_distinguish_domain_from_range(self):
        I=('x','y');C=('C',);P=('p',);data=[('ty',x,'C') for x in I]+[('tr',x,'p',y) for x,y in product(I,repeat=2)]
        runs=0
        for domain,range_ in product((False,True),repeat=2):
            dom=(('p','C'),) if domain else ();ran=(('p','C'),) if range_ else ()
            u,b,m=model_family(I,C,P,(),(),dom,ran)
            for mask in range(64):
                selected=[a for i,a in enumerate(data) if mask>>i&1]
                ty=tuple(a[1:] for a in selected if a[0]=='ty');tr=tuple(a[1:] for a in selected if a[0]=='tr')
                got=ns['materialize'](ty,tr,(('C','C'),),(('p','p'),),dom,ran)
                self.assertEqual(actual_atoms(got),intersection(u,b,m,ty,tr));runs+=1
        self.assertEqual(runs,256)

    def test_multiple_domains_intersect_and_do_not_generate_fields(self):
        r=ns['materialize'](triples=(('x','p','y'),),domains=(('p','C'),('p','D')))
        self.assertIn(('x','C'),r['types']);self.assertIn(('x','D'),r['types']);self.assertNotIn(('y','C'),r['types'])
        empty=ns['materialize'](types=(('x','C'),),domains=(('p','C'),))
        self.assertEqual(empty['triples'],frozenset())
        reversed_=ns['materialize'](triples=(('y','p','x'),),domains=(('p','C'),),ranges=(('p','D'),))
        self.assertEqual(reversed_['types'],frozenset({('y','C'),('x','D')}))
        self.assertNotIn(('x','p','y'),reversed_['triples'])
        D,V=ns['D'],ns['V']
        self.assertIn((D+'work7',V+'Exhibition'),ns['bad']['types'])
        self.assertNotIn((D+'work7',V+'Exhibition'),ns['result']['types'])
        reduced=dict(ns['SCHEMA'],subproperty=())
        r=ns['materialize'](ns['TYPES'],ns['TRIPLES'],**reduced)
        self.assertNotIn((D+'work7',V+'createdBy',D+'ada'),r['triples'])
        self.assertIn((D+'work7',V+'Work'),r['types'])
        self.assertIn((D+'ada',V+'Person'),r['types'])

    def test_explicit_record_policy_vs_inferred_graph(self):
        D,V=ns['D'],ns['V'];r=ns['result'];focus=[D+'work7',D+'work9']
        self.assertEqual(ns['missing_explicit'](focus,V+'createdBy',ns['TRIPLES']),tuple(focus))
        self.assertEqual(ns['missing_explicit'](focus,V+'createdBy',tuple(r['triples'])),(D+'work9',))
        enriched=ns['TRIPLES']+((D+'work7',V+'createdBy',D+'ada'),)
        self.assertEqual(ns['missing_explicit'](focus,V+'createdBy',enriched),(D+'work9',))
        self.assertEqual(ns['missing_explicit']([],V+'createdBy',()),())
        for focus_ in ('work7',{'work7'},(False,)):
            with self.assertRaises(ValueError):ns['missing_explicit'](focus_,V+'createdBy',())

    def test_cycles_identity_direction_and_empty_signature(self):
        r=ns['materialize'](types=(('x','A'),),triples=(('x','p','y'),),subclass=(('A','B'),('B','A')),subproperty=(('p','q'),('q','p')))
        self.assertEqual(r['types'],frozenset({('x','A'),('x','B')}))
        self.assertEqual(r['triples'],frozenset({('x','p','y'),('x','q','y')}))
        self.assertNotIn(('y','p','x'),r['triples'])
        self.assertNotIn(('alias-x','A'),r['types'])
        self.assertEqual(len(r['subclass']),4);self.assertEqual(len(r['subproperty']),4)
        empty=ns['materialize']();self.assertEqual((empty['rounds'],empty['tests']),(1,0))
        self.assertTrue(all(not empty[k] for k in ('types','triples','subclass','subproperty')))
        self.assertNotIn(('B','A'),ns['materialize'](subclass=(('A','B'),))['subclass'])

    def test_input_validation_order_idempotence_and_monotonicity(self):
        rng=random.Random(212028);mat=ns['materialize']
        for _ in range(200):
            C=tuple('ABC');P=tuple('pq');I=tuple('xyz')
            pools={'types':list(product(I,C)),'triples':[(x,p,y) for x in I for p in P for y in I],
                   'subclass':list(product(C,repeat=2)),'subproperty':list(product(P,repeat=2)),
                   'domains':list(product(P,C)),'ranges':list(product(P,C))}
            kwargs={k:[list(rng.choice(pool)) for _ in range(rng.randrange(6))] for k,pool in pools.items()}
            original=copy.deepcopy(kwargs);r=mat(**kwargs);self.assertEqual(kwargs,original)
            reorder={k:list(reversed(v))+v[:1] for k,v in kwargs.items()};self.assertEqual(r,mat(**reorder))
            rerun={k:tuple(r[k]) for k in ('types','triples','subclass','subproperty')}
            rr=mat(**rerun,domains=kwargs['domains'],ranges=kwargs['ranges'])
            self.assertEqual(rr['rounds'],1);self.assertEqual(actual_atoms(rr),actual_atoms(r))
            added={k:v+[list(rng.choice(pools[k]))] for k,v in kwargs.items()}
            self.assertLessEqual(actual_atoms(r),actual_atoms(mat(**added)))
        for kw in [dict(types='x'),dict(types=(('x',),)),dict(triples=(('x','p',True),)),dict(domains=((None,'C'),)),dict(subclass=(('', 'C'),)),dict(ranges={('p','C')})]:
            with self.assertRaises(ValueError):mat(**kw)

    def test_bilingual_contract(self):
        docs=DOCS
        for d in docs:
            self.assertEqual(__import__('json').loads(d.split('---',2)[1])['review'],'checked')
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',d),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(d.count('<details>'),4)
            self.assertEqual(re.findall(r'```python\n(.*?)\n```',d,re.S)[0].strip(),CODE.strip())
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        self.assertEqual(re.findall(r'```[^\n]*\n(.*?)\n```',docs[0],re.S),re.findall(r'```[^\n]*\n(.*?)\n```',docs[1],re.S))

if __name__=='__main__':unittest.main()
