"""Independent point semantics, Boolean relation closure and bounded everyone."""
from pathlib import Path
from itertools import product
from functools import lru_cache
import contextlib,io,random,re,unittest,copy
ARTICLES=Path(__file__).resolve().parents[1]/'src/content/articles'
def example():
    from test_sample_articles import example as published
    return published('modal-epistemic-logic')

def relations(worlds):
    edges=tuple(product(worlds,repeat=2))
    return [tuple(edge for i,edge in enumerate(edges) if flags>>i&1) for flags in range(1<<len(edges))]


def reference(worlds,rels,vals,formula):
    # Point-by-point Boolean semantics; common knowledge via Floyd closure.
    index={w:i for i,w in enumerate(worlds)}
    matrices={a:[[int((u,v) in edges) for v in worlds] for u in worlds] for a,edges in rels.items()}
    @lru_cache(None)
    def closure(group):
        R=[[i==j or any(matrices[a][i][j] for a in group) for j in range(len(worlds))] for i in range(len(worlds))]
        for k in range(len(worlds)):
            for i in range(len(worlds)):
                for j in range(len(worlds)):
                    R[i][j]=R[i][j] or (R[i][k] and R[k][j])
        return R
    @lru_cache(None)
    def at(node,w):
        op=node[0]
        if op=='top':return True
        if op=='bottom':return False
        if op=='p':return w in vals[node[1]]
        if op=='not':return not at(node[1],w)
        if op=='and':return at(node[1],w) and at(node[2],w)
        if op=='k':return all(not matrices[node[1]][index[w]][j] or at(node[2],v) for j,v in enumerate(worlds))
        if op=='m':return any(matrices[node[1]][index[w]][j] and at(node[2],v) for j,v in enumerate(worlds))
        if op=='e':return all(at(('k',a,node[2]),w) for a in node[1])
        if op=='c':return all(not closure(node[1])[index[w]][j] or at(node[2],v) for j,v in enumerate(worlds))
        raise AssertionError(op)
    return frozenset(w for w in worlds if at(formula,w))


def implication(a,b):return ('not',('and',a,('not',b)))


class ModalEpistemicChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.Kripke=example()['Kripke']

    def test_three_world_example_and_epistemic_announcement(self):
        ws=('w0','w1','w2');R={'Ada':(('w0','w0'),('w0','w1'),('w1','w0'),('w1','w1'),('w2','w2')),
          'Bo':(('w0','w0'),('w1','w1'),('w1','w2'),('w2','w1'),('w2','w2'))};V={'sealed':('w0','w1')}
        M=self.Kripke(ws,R,V);p=('p','sealed');g=('Ada','Bo')
        self.assertEqual(M.truth(('e',g,p)),frozenset(('w0',)))
        self.assertEqual(M.truth(('k','Ada',('k','Bo',p))),frozenset())
        self.assertEqual(M.truth(('c',g,p)),frozenset())
        after=M.announce(p,'w0');self.assertEqual(after.worlds,('w0','w1'))
        self.assertEqual(after.truth(('c',g,p)),frozenset(after.worlds))
        self.assertEqual(sum(len(vs) for r in M.R.values() for vs in r.values()),10)
        self.assertEqual(sum(len(vs) for r in after.R.values() for vs in r.values()),6)
        for a in g:self.assertTrue(all(after.properties(a).values()))
        R={'Ada':tuple(product(('red','blue'),repeat=2))};V={'red_key':('red',)}
        M=self.Kripke(('red','blue'),R,V);q=('p','red_key');f=('and',q,('not',('k','Ada',q)))
        self.assertEqual(M.truth(f),frozenset(('red',)))
        new=M.announce(f,'red');self.assertFalse(new.holds(f,'red'));self.assertTrue(new.holds(('k','Ada',q),'red'))

    def test_frame_correspondences_all_three_world_frames(self):
        ws=('0','1','2');p=('p','p');k=lambda f:('k','A',f)
        axioms={'reflexive':implication(k(p),p),
                'transitive':implication(k(p),k(k(p))),
                'euclidean':implication(('not',k(p)),k(('not',k(p)))),
                'serial':('not',k(('bottom',)))}
        for edges in relations(ws):
            valid={key:True for key in axioms}
            for bits in range(8):
                V={'p':tuple(w for i,w in enumerate(ws) if bits>>i&1)};M=self.Kripke(ws,{'A':edges},V)
                for key,f in axioms.items():
                    truth=M.truth(f);self.assertEqual(truth,reference(ws,{'A':edges},V,f))
                    valid[key]&=truth==frozenset(ws)
            e=set(edges)
            direct={'reflexive':all((w,w) in e for w in ws),
                'serial':all(any((w,v) in e for v in ws) for w in ws),
                'symmetric':all((v,w) in e for w,v in e),
                'transitive':all((w,u) in e for w,v in e for x,u in e if v==x),
                'euclidean':all((v,u) in e for w,v in e for x,u in e if w==x)}
            self.assertEqual(M.properties('A'),direct)
            self.assertEqual(valid,{key:direct[key] for key in valid})

    def test_distribution_and_duality_all_two_world_valuations(self):
        ws=('0','1');p=('p','p');q=('p','q');K=lambda f:('k','A',f)
        f=implication(K(implication(p,q)),implication(K(p),K(q)))
        for edges in relations(ws):
            for pm,qm in product(range(4),repeat=2):
                V={atom:tuple(w for i,w in enumerate(ws) if bits>>i&1) for atom,bits in [('p',pm),('q',qm)]}
                M=self.Kripke(ws,{'A':edges},V)
                self.assertEqual(M.truth(f),frozenset(ws))
                self.assertEqual(M.truth(('m','A',p)),M.truth(('not',K(('not',p)))))
        M=self.Kripke(('s',),{'A':()}, {'p':()})
        self.assertTrue(M.holds(K(('bottom',)),'s'));self.assertFalse(M.holds(('m','A',('top',)),'s'))
        self.assertTrue(M.holds(('e',(),('bottom',)),'s'));self.assertFalse(M.holds(('c',(),('bottom',)),'s'))

    def test_all_two_agent_two_world_models_nested_groups(self):
        ws=('0','1');p=('p','p');q=('p','q');groups=((),('A',),('B',),('A','B'))
        forms=[('k','A',('k','B',p)),('k','B',('k','A',p)),('m','A',('k','B',q)),
               ('not',('and',('k','A',p),('m','B',q)))]
        forms += [(op,g,p) for op in ('e','c') for g in groups]
        forms += [('c',('A',),('k','B',p)),('k','A',('c',('A','B'),q)),('c',(),('c',('B',),p))]
        for ar,br in product(relations(ws),repeat=2):
            R={'A':ar,'B':br}
            for pm,qm in product(range(4),repeat=2):
                V={a:tuple(w for i,w in enumerate(ws) if bits>>i&1) for a,bits in [('p',pm),('q',qm)]}
                M=self.Kripke(ws,R,V)
                for f in forms:self.assertEqual(M.truth(f),reference(ws,R,V,f))

    def test_common_knowledge_bounded_everyone_and_random_nesting(self):
        rng=random.Random(431990)
        groups=((),('A',),('B',),('A','B'))
        def formula(depth):
            if depth==0:return rng.choice((('p','p'),('p','q'),('top',),('bottom',)))
            op=rng.choice(('not','and','k','m','e','c'))
            if op=='not':return (op,formula(depth-1))
            if op=='and':return (op,formula(depth-1),formula(depth-1))
            return (op,rng.choice(('A','B')) if op in ('k','m') else rng.choice(groups),formula(depth-1))
        for case in range(400):
            ws=tuple(str(i) for i in range(1+case%6))
            R={a:tuple((u,v) for u in ws for v in ws if rng.random()<.35) for a in ('A','B')}
            V={p:tuple(w for w in ws if rng.random()<.5) for p in ('p','q')};M=self.Kripke(ws,R,V)
            f=formula(3);self.assertEqual(M.truth(f),reference(ws,R,V,f))
            child=reference(ws,R,V,f)
            for g in groups:
                # Evaluate conjunction E^0 f ... E^(N-1) f by exact-step updates.
                exact=set(child);conjunction=set(child)
                for _ in range(len(ws)-1):
                    exact={u for u in ws if all(v in exact for a in g for x,v in R[a] if x==u)}
                    conjunction &= exact
                self.assertEqual(M.truth(('c',g,f)),frozenset(conjunction))
                self.assertEqual(M.truth(('c',g,f)),reference(ws,R,V,('c',g,f)))

    def test_announcements_old_truth_and_false_actual(self):
        rng=random.Random(98661);groups=((),('A',),('B',),('A','B'))
        p=('p','p');q=('p','q')
        conditions=(p,('not',p),('and',p,('not',('k','A',p))),('e',('A','B'),p),('c',('A',),q),('top',),('bottom',))
        for case in range(240):
            ws=tuple(str(i) for i in range(1+case%5));R={a:tuple((u,v) for u in ws for v in ws if rng.random()<.5) for a in ('A','B')}
            V={p:tuple(w for w in ws if rng.random()<.5) for p in ('p','q')};M=self.Kripke(ws,R,V)
            for f in conditions:
                keep=reference(ws,R,V,f)
                for actual in ws:
                    if actual not in keep:
                        with self.assertRaises(ValueError):M.announce(f,actual)
                        continue
                    new=M.announce(f,actual)
                    self.assertEqual(new.worlds,tuple(w for w in ws if w in keep))
                    reduced={a:tuple((u,v) for u,v in pairs if u in keep and v in keep) for a,pairs in R.items()}
                    for a,pairs in reduced.items():
                        self.assertEqual({(u,v) for u,vs in new.R[a].items() for v in vs},set(pairs))
                    newV={atom:tuple(w for w in vs if w in keep) for atom,vs in V.items()}
                    for op in ('e','c'):
                        for g in groups:
                            target=(op,g,('k','A',p))
                            self.assertEqual(new.truth(target),reference(new.worlds,reduced,newV,target))
                    if f==p:self.assertTrue(new.holds(('c',('A','B'),p),actual))
            self.assertEqual(M.W,frozenset(ws))
        # False at actual even though true elsewhere must reject the update.
        M=self.Kripke(('s','t'),{'A':(('s','t'),('t','t'))},{'p':('s',)})
        with self.assertRaises(ValueError):M.announce(p,'t')
        new=M.announce(p,'s');self.assertTrue(M.properties('A')['serial']);self.assertFalse(new.properties('A')['serial'])

    def test_whole_syntax_validation_cycles_and_empty_agents(self):
        M=self.Kripke(('s',),{'A':()},{'p':()});bad=[(),True,('top',1),('p','unknown'),('not',),
            ('and',('bottom',),('p','unknown')),('k','A',('p','unknown')),('e',(),('p','unknown')),
            ('c',('A','A'),('top',)),('k','Z',('top',)),('c',('Z',),('top',)),('m',False,('top',)),
            ('or',('top',),('bottom',)),('e','A',('top',))]
        cycle=['not',None];cycle[1]=cycle;bad.append(cycle)
        for f in bad:
            with self.assertRaises(ValueError):M.truth(f)
        shared=['not',['p','p']];f=['and',shared,shared]
        self.assertEqual(M.truth(f),frozenset(('s',)))
        f[1][1][1]='unknown'
        with self.assertRaises(ValueError):M.truth(f)
        empty=self.Kripke(('s',),{},{});self.assertTrue(empty.holds(('e',(),('bottom',)),'s'))
        self.assertFalse(empty.holds(('c',(),('bottom',)),'s'))
        for size in (1,7,20):
            worlds=tuple(str(i) for i in range(size));bare=self.Kripke(worlds,{},{})
            updated=bare.announce(('top',),'0')
            self.assertEqual(updated.worlds,worlds);self.assertEqual(updated.R,{})
            self.assertEqual(updated.V,{});self.assertIsNot(updated,bare)
        for call in (lambda:M.holds(('top',),'bad'),lambda:M.announce(('top',),False),lambda:M.properties('missing')):
            with self.assertRaises(ValueError):call()

    def test_model_validation_snapshot_and_renaming(self):
        bad=[((),{},{}),((True,),{},{}),(('s','s'),{},{}),(('s',),[],{}),
             (('s',),{'':()},{}),(('s',),{}, {'p':('t',)}),(('s',),{'A':(('s','t'),)},{}),
             (('s',),{'A':(('s',),)},{}),(('s',),{}, {'p':('s','s')}),(('s',),{}, {'p':set()}),
             (('s',),{False:()},{}),(('s',),{}, {False:()})]
        for args in bad:
            with self.assertRaises(ValueError):self.Kripke(*args)
        ws=['u','v'];R={'A':[['u','u'],['u','v'],['u','v'],['v','v']]};V={'p':['u']}
        M=self.Kripke(ws,R,V);before=copy.deepcopy((ws,R,V));self.assertEqual((ws,R,V),before)
        ws.clear();R['A'].clear();V['p'].clear();self.assertEqual(M.truth(('p','p')),frozenset(('u',)))
        mapped=self.Kripke(('世界乙','世界甲'),{'甲:人':(('世界甲','世界甲'),('世界甲','世界乙'),('世界乙','世界乙'))}, {'钥匙:红':('世界甲',)})
        a=('not',('k','A',('p','p')));b=('not',('k','甲:人',('p','钥匙:红')))
        rename={'u':'世界甲','v':'世界乙'}
        self.assertEqual({rename[w] for w in M.truth(a)},set(mapped.truth(b)))
        self.assertEqual(M.properties('A'),mapped.properties('甲:人'))

    def test_paired_article_program_equations_and_output(self):
        en=(ARTICLES/'en/modal-epistemic-logic.mdx').read_text();zh=(ARTICLES/'zh/modal-epistemic-logic.mdx').read_text()
        codes=[re.search(r'```python\n([\s\S]*?)```',t)[1] for t in (en,zh)]
        self.assertEqual(codes[0],codes[1])
        self.assertEqual(re.findall(r'\$\$[^\n]+\$\$',en),re.findall(r'\$\$[^\n]+\$\$',zh))
        for t in (en,zh):
            self.assertEqual(re.findall(r'<h2 id="(.*?)">',t),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertFalse(re.search(r'\$\$[^\n]+ +$',t,re.M))
        out=io.StringIO()
        with contextlib.redirect_stdout(out):exec(codes[0],{'__name__':'__main__'})
        self.assertEqual(out.getvalue().splitlines(),['everyone True','Ada knows Bo knows False','common False',
          "after sealed ('w0', 'w1') True",'epistemic before/after True False True'])


if __name__=='__main__':unittest.main()
