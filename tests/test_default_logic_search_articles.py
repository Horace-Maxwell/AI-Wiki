"""Independent grounded application sequences, classical worlds, and evidence."""
import contextlib, copy, io, random, re, unittest
from itertools import product
from pathlib import Path
ARTICLES=Path(__file__).resolve().parents[1]/'src/content/articles'
def example():
    from test_sample_articles import example as published
    return published('default-logic')

def assignments(n):
    return set(product((False, True), repeat=n))

def models(n, cnf):
    return {v for v in assignments(n) if all(
        any(v[abs(lit)-1] if lit > 0 else not v[-lit-1] for lit in clause)
        for clause in cnf)}

def oracle(n, background, defaults):
    """Enumerate grounded processes first; test final success and closure later.

    Never guesses a candidate conclusion subset and never evaluates Gamma(E).
    """
    base = models(n, background)
    rules = [(models(n,a), [models(n,b) for b in bs], models(n,c))
             for a,bs,c in defaults]
    found = set()
    def process(current, remaining, used):
        if not current: return
        # Successful process: each earlier reason survives in the final theory.
        success = all(all(current & b for b in rules[i][1]) for i in used)
        # Closed process: no applicable default still adds a new consequence.
        closed = all(not(current <= a and all(current & b for b in bs))
                     or current <= c for a,bs,c in rules)
        if success and closed: found.add(frozenset(current))
        for i in remaining:
            a,bs,c = rules[i]
            after = current & c
            if current <= a and after != current:
                process(after, remaining - {i}, used + (i,))
    process(base, set(range(len(rules))), ())
    return found

def decode(n, mask):
    return frozenset(tuple(bool(w & (1 << i)) for i in range(n))
                     for w in range(1 << n) if mask & (1 << w))

def formula(n, accepted):
    # Canonical CNF: one clause excludes each unwanted complete assignment.
    return tuple(tuple(-(i+1) if w & (1 << i) else i+1 for i in range(n))
                 for w in range(1 << n) if not accepted & (1 << w))

class DefaultLogicChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns=example(); cls.Theory=cls.ns['DefaultTheory']; cls.atom=staticmethod(cls.ns['atom'])

    def verify(self,n,W,D):
        theory=self.Theory(n,W,D); result=theory.extensions()
        self.assertEqual({decode(n,e['mask']) for e in result},oracle(n,W,D))
        self.assertEqual([e['mask'] for e in result], sorted(set(e['mask'] for e in result)))
        for e in result:
            final=decode(n,e['mask']); current=models(n,W)
            self.assertTrue(final); self.assertEqual(len(e['trace']),len(set(e['trace'])))
            for rid in e['trace']:
                self.assertTrue(type(rid) is int and 0<=rid<len(D))
                a,bs,c=D[rid]
                self.assertTrue(current <= models(n,a))
                self.assertTrue(all(final & models(n,b) for b in bs))
                after=current & models(n,c)
                self.assertNotEqual(after,current); current=after
            self.assertEqual(current,final)
            for a,bs,c in D:
                if final <= models(n,a) and all(final & models(n,b) for b in bs):
                    self.assertTrue(final <= models(n,c))
        return theory,result

    def test_all_two_variable_single_defaults_and_backgrounds(self):
        fs=[formula(2,m) for m in range(16)]; count=0
        for w,a,b,c in product(range(16), repeat=4):
            if w==0: continue
            self.verify(2,fs[w],((fs[a],(fs[b],),fs[c]),));count+=1
        self.assertEqual(count,61440)

    def test_one_variable_two_defaults_all_semantic_forms(self):
        fs=[formula(1,m) for m in range(4)]
        rules=[(a,(b,),c) for a,b,c in product(fs,repeat=3)]
        count=0
        for W in fs[1:]:
            for d1,d2 in product(rules,repeat=2):
                self.verify(1,W,(d1,d2));count+=1
        self.assertEqual(count,12288)

    def test_seeded_multiple_reasons_formulae_and_orders(self):
        rng=random.Random(563081);count=0
        for case in range(320):
            n=case%4; full=(1<<(1<<n))-1
            W=formula(n,rng.randrange(1,full+1))
            D=tuple((formula(n,rng.randrange(full+1)),
                     tuple(formula(n,rng.randrange(full+1)) for _ in range(rng.randrange(1,4))),
                     formula(n,rng.randrange(full+1))) for _ in range(case%6))
            self.verify(n,W,D); self.verify(n,W,tuple(reversed(D)));count+=2
        self.assertEqual(count,640)

    def test_main_numbers_queries_and_retraction(self):
        ns=self.ns;a=self.atom
        before=ns['museum'];after=ns['updated']
        self.assertEqual(before.extensions(),({'mask':136,'trace':(0,)},))
        self.assertEqual(after.extensions(),({'mask':160,'trace':()},))
        self.assertEqual(before.worlds(136),(3,7));self.assertEqual(after.worlds(160),(5,7))
        for q in (a(2),a(-2)):
            self.assertEqual(after.query(q),{'extensions':1,'brave':False,'skeptical':False})
        self.assertEqual(before.query(a(2)),{'extensions':1,'brave':True,'skeptical':True})
        self.assertEqual(ns['conflict'].query(a(1)),{'extensions':2,'brave':True,'skeptical':False})
        self.assertEqual(ns['self_defeating'].query(()),{'extensions':0,'brave':False,'skeptical':None})
        firm=self.Theory(3,ns['W']+a(3)+((-3,-2),),ns['D'])
        self.assertEqual(firm.extensions(),({'mask':32,'trace':()},))
        self.assertEqual(firm.query(a(-2)),{'extensions':1,'brave':True,'skeptical':True})
        self.assertEqual(firm.query(a(2)),{'extensions':1,'brave':False,'skeptical':False})
        # Classical excluded middle is entailed in every extension, even when p isn't.
        self.assertEqual(after.query(((2,-2),))['skeptical'],True)

    def test_failure_variants_self_support_and_reason_timing(self):
        a=self.atom;ns=self.ns
        self.assertEqual(ns['unsupported'].extensions(),({'mask':3,'trace':()},))
        # Incorrectly checking prereq only in guessed E accepts unsupported p.
        E=models(1,a(1));self.assertTrue(E <= models(1,a(1)))
        self.assertNotIn(frozenset(E),oracle(1,(),((a(1),((),),a(1)),)))
        # Greedy prefix-compatibility takes true:p/not-p then stays at not-p.
        current=models(1,());self.assertTrue(current & models(1,a(1)))
        current &= models(1,a(-1));self.assertEqual(current,models(1,a(-1)))
        self.assertEqual(ns['self_defeating'].extensions(),())
        # Checking multiple reasons jointly wrongly disables this actual extension.
        self.assertFalse(models(2,a(1)) & models(2,a(-1)))
        self.assertEqual(ns['separate_reasons'].extensions(),({'mask':12,'trace':(0,)},))
        cycle=((a(1),((),),a(2)),(a(2),((),),a(1)))
        self.assertEqual(self.Theory(2,(),cycle).extensions(),({'mask':15,'trace':()},))

    def test_empty_constants_normal_existence_duplicates_and_input_copy(self):
        a=self.atom
        self.assertEqual(self.Theory(0,(),()).extensions(),({'mask':1,'trace':()},))
        self.assertEqual(self.Theory(0,(),(((),((),),()),)).extensions(),({'mask':1,'trace':()},))
        self.assertEqual(self.Theory(0,(),(((),(((),),),((),)),)).extensions(),({'mask':1,'trace':()},))
        # All 16 pairs from four normal literal defaults have an extension.
        pool=[(pre,(con,),con) for pre in ((),a(1)) for con in (a(1),a(-1))]
        for d1,d2 in product(pool,repeat=2):self.assertTrue(self.verify(1,(),(d1,d2))[1])
        W=[[1,1],[1,-1]];D=[[[[1]],[[[2]]],[[2]]],[[[1]],[[[2]]],[[2]]]]
        original=copy.deepcopy((W,D));t=self.Theory(2,W,D)
        self.assertEqual((W,D),original);W.clear();D.clear()
        self.assertEqual(t.extensions(),({'mask':8,'trace':(0,)},))

    def test_literal_renaming_queries_and_witnesses(self):
        a=self.atom;D=(((),(a(1),),a(1)),((),(a(-1),),a(-1)),(a(1),(a(2),),a(2)))
        base=self.Theory(2,(),D)
        for mapping in ((1,2),(2,1),(-1,2),(1,-2),(-2,-1)):
            def rename(f):return tuple(tuple(mapping[abs(l)-1]*(1 if l>0 else -1) for l in c) for c in f)
            other=self.Theory(2,(),tuple((rename(p),tuple(rename(b) for b in bs),rename(c)) for p,bs,c in D))
            self.verify(2,(),other.defaults)
            for bits in range(16):
                q=formula(2,bits)
                self.assertEqual(base.query(q),other.query(rename(q)))

    def test_validation_boundary_and_paired_code(self):
        a=self.atom
        bad=[(True,(),()),(-1,(),()),(9,(),()),(1.0,(),()),(1,{},()),
             (1,[set()],()),(1,((0,),),()),(1,((True,),),()),(1,((1.0,),),()),
             (1,((2,),),()),(1,(),set()),(1,(),[((),(),())]),
             (1,(),[((),((),))]),(1,(),[((),[{}],())]),
             (1,(),[((),((),),((0,),))]),(1,((),),()),
             (1,a(1)+a(-1),()),(0,(),[((),((),),())]*13)]
        for args in bad:
            with self.assertRaises(ValueError,msg=repr(args)):self.Theory(*args)
        t=self.Theory(8,(),());self.assertEqual(t.worlds(t.full),tuple(range(256)))
        for m in (-1,True,1.0,t.full+1):
            with self.assertRaises(ValueError):t.worlds(m)
        for q in ({},((0,),),((True,),)):
            with self.assertRaises(ValueError):t.query(q)
        self.assertEqual(self.Theory(0,(),(((),((),),()),)*12).extensions(),({'mask':1,'trace':()},))
        en=(ARTICLES/'en/default-logic.mdx').read_text();zh=(ARTICLES/'zh/default-logic.mdx').read_text()
        codes=[re.search(r'```python\n([\s\S]*?)```',s)[1] for s in (en,zh)]
        self.assertEqual(codes[0],codes[1])
        for s in (en,zh):
            self.assertEqual(re.findall(r'<h2 id="(.*?)">',s),['intuition','theory','implementation','limitations','exercises','research'])

if __name__=='__main__':unittest.main()
