"""Independent finite simple paths and SCCs for infinite CTL paths."""
import contextlib,copy,io,random,re,unittest
from itertools import product
from pathlib import Path
ARTICLES=Path(__file__).resolve().parents[1]/'src/content/articles'
def example():
    from test_sample_articles import example as published
    return published('temporal-logic')

def exists_until(graph,left,right):
    answer=set()
    for start in graph:
        stack=[(start,frozenset([start]))]
        while stack:
            s,seen=stack.pop()
            if s in right:answer.add(start);break
            if s not in left:continue
            for t in graph[s]:
                if t not in seen:stack.append((t,seen|{t}))
    return frozenset(answer)

def all_until(graph,left,right):
    answer=set()
    for start in graph:
        stack=[(start,frozenset())];bad=False
        while stack:
            s,seen=stack.pop()
            if s in right:continue
            if s not in left or s in seen:bad=True;break
            stack.extend((t,seen|{s}) for t in graph[s])
        if not bad:answer.add(start)
    return frozenset(answer)

def exists_globally(graph,allowed):
    # Tarjan SCCs, then finite paths to a cyclic component, inside allowed.
    index={};low={};active=[];onstack=set();cyclic=set()
    def visit(s):
        index[s]=low[s]=len(index);active.append(s);onstack.add(s)
        for t in graph[s]:
            if t not in allowed:continue
            if t not in index:visit(t);low[s]=min(low[s],low[t])
            elif t in onstack:low[s]=min(low[s],index[t])
        if low[s]==index[s]:
            component=[]
            while True:
                t=active.pop();onstack.remove(t);component.append(t)
                if t==s:break
            if len(component)>1 or s in graph[s]:cyclic.update(component)
    for s in allowed:
        if s not in index:visit(s)
    return exists_until(graph,allowed,frozenset(cyclic))

def reference(graph,labels,f):
    S=frozenset(graph);tag=f[0]
    if tag=='true':return S
    if tag=='p':return frozenset(s for s in graph if f[1] in labels[s])
    a=reference(graph,labels,f[1])
    if tag=='not':return S-a
    if tag=='and':return a & reference(graph,labels,f[2])
    if tag=='ex':return frozenset(s for s in graph if any(t in a for t in graph[s]))
    if tag=='eu':return exists_until(graph,a,reference(graph,labels,f[2]))
    if tag=='eg':return exists_globally(graph,a)
    raise AssertionError(tag)

class TemporalLogicChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.ns=example();cls.CTL=cls.ns['CTL']

    def check(self,G,L,f):
        t=self.CTL(G,L);result=t.check(f)
        self.assertEqual(result['states'],reference(G,L,f))
        for i,op,sizes in result['iterations']:
            self.assertLessEqual(len(sizes),len(G)+2)
            self.assertEqual(sizes[-1],sizes[-2])
            self.assertTrue(all(a<b for a,b in zip(sizes[:-2],sizes[1:-1])) if op=='eu'
                            else all(a>b for a,b in zip(sizes[:-2],sizes[1:-1])))
        self.assertEqual(result['edge_tests'],sum(len(set(v)) for v in G.values())*result['predecessor_calls'])
        return result

    def test_every_small_total_graph_and_two_atom_labeling(self):
        ns=self.ns;P=ns['P'];p,q=P('p'),P('q')
        formulas=[p,q,ns['Not'](p),ns['And'](p,ns['Not'](q)),ns['EX'](p),
                  ns['EX'](ns['EG'](q)),ns['EU'](p,q),ns['EU'](q,p),
                  ns['EG'](p),ns['EG'](q),ns['EF'](q),ns['AF'](q),ns['AG'](p),
                  ns['AX'](p),ns['AU'](p,q),ns['AG'](ns['EF'](q)),ns['EF'](ns['AG'](q)),
                  ns['EU'](ns['EX'](p),ns['EG'](q))]
        graphs=models=queries=0
        for n in (1,2,3):
            states=tuple(str(i) for i in range(n))
            successors=[tuple(s for i,s in enumerate(states) if mask>>i&1) for mask in range(1,1<<n)]
            for rows in product(successors,repeat=n):
                G=dict(zip(states,rows));graphs+=1
                for assignment in range(1<<(2*n)):
                    L={s:tuple(a for j,a in enumerate(('p','q')) if assignment>>(2*i+j)&1) for i,s in enumerate(states)}
                    for f in formulas:self.check(G,L,f);queries+=1
                    # Universal-until reference enumerates finite violating
                    # prefixes and repeated vertices, not a CTL duality.
                    left=frozenset(s for s in G if 'p' in L[s]);right=frozenset(s for s in G if 'q' in L[s])
                    t=self.CTL(G,L)
                    self.assertEqual(t.check(ns['AU'](p,q))['states'],all_until(G,left,right))
                    self.assertEqual(t.check(ns['AF'](q))['states'],all_until(G,frozenset(G),right))
                    self.assertEqual(t.check(ns['AX'](p))['states'],frozenset(s for s in G if all(u in left for u in G[s])))
                    models+=1
        self.assertEqual((graphs,models,queries),(353,22100,397800))

    def test_main_states_and_observed_iteration_sizes(self):
        ns=self.ns;t=ns['model'];P=ns['P'];eu=t.check(ns['EU'](P('safe'),P('done')))
        self.assertEqual(eu['states'],frozenset(('done','running','queued')))
        self.assertEqual(eu['iterations'],((2,'eu',(0,1,2,3,3)),))
        self.assertEqual(eu['edge_tests'],28)
        eg=t.check(ns['EG'](ns['Not'](P('done'))))
        self.assertEqual(eg['states'],frozenset(('queued','running','retry','isolated')))
        self.assertEqual(eg['iterations'],((2,'eg',(5,4,4)),))
        self.assertEqual(eg['edge_tests'],14)
        self.assertEqual(t.check(ns['AF'](P('done')))['states'],frozenset(['done']))
        for _,f in ns['QUERIES']:self.check(ns['GRAPH'],ns['LABELS'],f)

    def test_quantifier_order_counterexamples_and_fairness(self):
        ns=self.ns;p=ns['P']('p')
        for model,start,want in [(ns['cycle'],'a',(True,False)),(ns['fork'],'s',(False,True))]:
            self.assertEqual(tuple(start in model.check(f)['states'] for f in [ns['AG'](ns['EF'](p)),ns['EF'](ns['AG'](p))]),want)
        # No presumed scheduler fairness: a self-loop and the retry cycle both count.
        g=copy.deepcopy(ns['GRAPH']);l=ns['LABELS'];done=ns['P']('done')
        g['queued']=('running',)
        self.assertNotIn('queued',self.CTL(g,l).check(ns['AF'](done))['states'])
        g['running']=('done',)
        self.assertIn('queued',self.CTL(g,l).check(ns['AF'](done))['states'])
        self.assertNotIn('isolated',self.CTL(g,l).check(ns['AF'](done))['states'])

    def test_zero_step_until_strong_until_and_wrong_fixpoints(self):
        ns=self.ns;p=ns['P']('p');q=ns['P']('q');g={'s':('s',)};l={'s':('p',)}
        t=self.CTL(g,l)
        self.assertEqual(t.check(ns['EU'](ns['Not'](ns['TRUE']),p))['states'],frozenset(['s']))
        self.assertEqual(t.check(ns['EU'](p,q))['states'],frozenset())
        self.assertEqual(t.check(ns['EG'](p))['states'],frozenset(['s']))
        # Wrong initial lattice endpoints exchange least/greatest answers.
        code=re.search(r'```python\n(.*?)\n```',(ARTICLES/'en/temporal-logic.mdx').read_text(),re.S)[1]
        mutant=code.replace("out = frozenset() if tag == 'eu' else self.states",
                            "out = self.states if tag == 'eu' else frozenset()")
        bad={}
        with contextlib.redirect_stdout(io.StringIO()):exec(mutant,bad)
        bt=bad['CTL'](g,l)
        self.assertEqual(bt.check(ns['EU'](p,q))['states'],frozenset(['s']))
        self.assertEqual(bt.check(ns['EG'](p))['states'],frozenset())
        # AU needs the no-q-forever exclusion, not only a finite bad-prefix test.
        incomplete=ns['Not'](ns['EU'](ns['Not'](q),ns['And'](ns['Not'](p),ns['Not'](q))))
        self.assertEqual(t.check(incomplete)['states'],frozenset(['s']))
        self.assertEqual(t.check(ns['AU'](p,q))['states'],frozenset())

    def test_seeded_nested_formulae_reordering_and_names(self):
        ns=self.ns;rng=random.Random(563109)
        def formula(depth):
            if depth==0:return ns['P'](rng.choice(('p','q','never')))
            tag=rng.choice(('not','and','ex','eu','eg'))
            return (tag,formula(depth-1),formula(depth-1)) if tag in ('and','eu') else (tag,formula(depth-1))
        for k in range(240):
            states=tuple(f'状态\n{i}' for i in range(1+k%7))
            G={s:tuple(t for t in states if rng.randrange(3)==0) or (rng.choice(states),) for s in states}
            L={s:tuple(p for p in ('p','q') if rng.randrange(2)) for s in states}
            f=formula(k%5);before=copy.deepcopy((G,L))
            result=self.check(G,L,f);self.assertEqual((G,L),before)
            altered={s:tuple(reversed(G[s]+G[s])) for s in reversed(states)}
            self.assertEqual(self.CTL(altered,L).check(f),result)

    def test_formula_tree_expansion_deep_nesting_and_empty_truth_sets(self):
        ns=self.ns;t=self.CTL({'s':('s',)},{'s':()});f=ns['P']('absent')
        self.assertEqual(t.check(f)['states'],frozenset())
        for _ in range(1501):f=ns['Not'](f)
        r=t.check(f);self.assertEqual(r['states'],frozenset(['s']));self.assertEqual(r['nodes'],1502)
        f=ns['P']('absent')
        for k in range(9):
            self.assertEqual(t.check(f)['nodes'],2**(k+1)-1)
            f=ns['And'](f,f)
        self.assertEqual(t.check(ns['TRUE'])['states'],frozenset(['s']))
        self.assertEqual(t.check(ns['EG'](ns['Not'](ns['TRUE'])))['states'],frozenset())

    def test_invalid_models_no_implicit_deadlock_completion(self):
        bad=[({},{}),([],{}),({'s':()}, {'s':()}),({'s':('missing',)}, {'s':()}),
             ({1:('s',)},{}),({'':('',)}, {'':()}),({'s':'s'},{'s':()}),
             ({'s':('s',)},{}),({'s':('s',)},{'s':(),'extra':()}),
             ({'s':('s',)},{'s':'p'}),({'s':('s',)},{'s':('',)}),
             ({'s':('s',)}, {'s':(True,)}),({'s':('s',)},[])]
        for g,l in bad:
            with self.assertRaises(ValueError):self.CTL(g,l)
        g={'s':['s']};l={'s':['p']};t=self.CTL(g,l);g.clear();l.clear()
        self.assertEqual(t.check(self.ns['P']('p'))['states'],frozenset(['s']))
        self.assertEqual(t.check(self.ns['EX'](self.ns['TRUE']))['states'],frozenset(['s']))

    def test_invalid_formulae_and_bilingual_contract(self):
        t=self.CTL({'s':('s',)},{'s':()})
        bad=[None,True,(),[],['p','p'],('p',),('p',True),('p',''),('p','p',1),
             ('true',False),('not',),('not',('p','p'),('p','q')),('ex',[]),
             ('and',('true',)),('eu',('true',)),('eg',('p',0)),
             ('AX',('true',)),('af',('true',)),(False,),('?',)]
        for f in bad:
            with self.assertRaises(ValueError):t.check(f)
        texts=[(ARTICLES/lang/'temporal-logic.mdx').read_text() for lang in ('en','zh')]
        codes=[re.search(r'```python\n(.*?)\n```',s,re.S)[1] for s in texts]
        self.assertEqual(codes[0],codes[1])
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',texts[0],re.S),re.findall(r'\$\$(.*?)\$\$',texts[1],re.S))
        for s in texts:self.assertEqual(re.findall(r'<h2 id="(.*?)">',s),['intuition','theory','implementation','limitations','exercises','research'])

if __name__=='__main__':unittest.main()
