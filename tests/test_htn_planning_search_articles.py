"""Independent bounded decomposition forests, followed by Boolean execution."""
from pathlib import Path
from itertools import product
from functools import lru_cache
from copy import deepcopy
import contextlib,io,random,re,unittest
ARTICLES=Path(__file__).resolve().parents[1]/'src/content/articles'
DOCS=[(ARTICLES/lang/'htn-planning.mdx').read_text() for lang in ('en','zh')]
CODE=re.search(r'```python\n(.*?)\n```',DOCS[0],re.S)[1]
EXPECTED_STDOUT=re.search(r'```text\n(.*?)\n```',DOCS[0],re.S)[1]+'\n'
N={'__name__':'article_example'}
exec(CODE,N)
COUNTS={'models':0,'forests':0,'solutions':0,'certificates':0}


def oracle(atoms,actions,compounds,methods,initial,tasks,limit):
    ops={a[0]:a for a in actions};lookup={m[0]:m for m in methods}
    # Generate complete syntax trees at exact method-node counts, ignoring state.
    @lru_cache(None)
    def task_trees(task,k):
        if task in ops:return (('a',task),) if k==0 else ()
        if k==0:return ()
        return tuple(('m',m[0],children) for m in methods if m[1]==task
                     for children in forests(tuple(m[4]),k-1))
    @lru_cache(None)
    def forests(todo,k):
        if not todo:return ((),) if k==0 else ()
        return tuple((first,)+rest for used in range(k+1)
                     for first in task_trees(todo[0],used)
                     for rest in forests(todo[1:],k-used))
    def events(tree):
        if tree[0]=='a':return (('action',tree[1]),)
        return (('method',tree[1]),)+tuple(e for c in tree[2] for e in events(c))
    out=set()
    for used in range(limit+1):
        for forest in forests(tuple(tasks),used):
            COUNTS['forests']+=1
            proof=tuple(e for t in forest for e in events(t));state={a:a in initial for a in atoms};moves=[]
            for kind,identity in proof:
                row=ops[identity] if kind=='action' else lookup[identity]
                pos,neg=(row[1],row[2]) if kind=='action' else (row[2],row[3])
                if any(not state[a] for a in pos) or any(state[a] for a in neg):break
                if kind=='action':
                    state={a:(a in row[3] or (state[a] and a not in row[4])) for a in atoms};moves.append(identity)
            else:out.add((tuple(moves),tuple(a for a in atoms if state[a]),proof))
    COUNTS['models']+=1;COUNTS['solutions']+=len(out)
    return out


class HTNPlanningTests(unittest.TestCase):
    def check(self,args,q=3):
        solutions=oracle(*args,q);result=N['solve'](*args,max_methods=q)
        if solutions:
            self.assertEqual(result['status'],'found')
            self.assertIn((result['plan'],result['final'],result['proof']),solutions)
            COUNTS['certificates']+=1
        else:
            self.assertEqual(result['status'],'bounded-failure')
            self.assertIsNone(result['plan']);self.assertIsNone(result['proof']);self.assertIsNone(result['final'])
        return result

    def test_main_and_budget_contract(self):
        args=(N['ATOMS'],N['ACTIONS'],('prepare',),N['METHODS'],('powered',),('prepare',))
        result=self.check(args,1)
        self.assertEqual(result['plan'],('calibrate','label','certify'))
        self.assertEqual(tuple(result[k] for k in ('nodes','action_checks','method_checks','cutoffs')),(7,6,2,0))
        for cap in range(8):
            got=N['solve'](*args,max_methods=1,max_nodes=cap)
            self.assertEqual(got['status'],'found' if cap==7 else 'unknown')
            self.assertEqual(got['nodes'],cap)
        out=io.StringIO()
        with contextlib.redirect_stdout(out):exec(CODE,{'__name__':'__main__'})
        self.assertEqual(out.getvalue(),EXPECTED_STDOUT)

    def test_recursive_and_empty_methods(self):
        methods=(('again','C',(),(),('C',)),('stop','C',(),(),()))
        for q in range(5):self.check(((),(),('C',),methods,(),('C',)),q)
        result=N['solve']((),(),('C',),methods,(),('C',),max_methods=2)
        self.assertEqual(result['proof'],(('method','again'),('method','stop')))
        self.assertEqual((result['nodes'],result['cutoffs']),(3,1))
        self.assertEqual(N['solve']((),(),('C',),methods[:1],(),('C',),max_methods=2)['status'],'bounded-failure')
        self.assertEqual(N['solve']((),(),('C',),(),(),('C',),max_nodes=1)['status'],'bounded-failure')
        self.assertEqual(N['solve']((),(),(),(),(),(),max_methods=0,max_nodes=0)['plan'],())

    def test_all_small_two_method_grammars(self):
        atoms=('p',);actions=(('on',(),(),('p',),()),('off',(),(),(),('p',)))
        bodies=((),('on',),('off',),('C',),('D',),('C','D'),('on','C'))
        guards=(((),()),(('p',),()),((),('p',)))
        for b0,b1 in product(bodies,repeat=2):
            for (p0,n0),(p1,n1) in product(guards,repeat=2):
                methods=(('m0','C',p0,n0,b0),('m1','D',p1,n1,b1))
                for initial in ((),atoms):
                    for q in (0,1,3):self.check((atoms,actions,('C','D'),methods,initial,('C','D')),q)

    def test_seeded_alternatives_and_input_preservation(self):
        rng=random.Random(717209);atoms=('power','ready')
        field=[(tuple(a for a,x in zip(atoms,t) if x==1),tuple(a for a,x in zip(atoms,t) if x==2)) for t in product(range(3),repeat=2)]
        for _ in range(100):
            actions=tuple((f'a{i}',*rng.choice(field),*rng.choice(field)) for i in range(2))
            methods=tuple((f'm{i}',rng.choice(('C','D')),*rng.choice(field),tuple(rng.choice(('a0','a1','C','D')) for _ in range(rng.randrange(3)))) for i in range(3))
            args=(atoms,actions,('C','D'),methods,tuple(a for a in atoms if rng.randrange(2)),('C',));before=deepcopy(args)
            for q in (1,3):self.check(args,q)
            self.assertEqual(args,before)

    def test_guard_is_checked_at_method_entry(self):
        a=(('off',(),(),(),('p',)),('on',(),(),('p',),()))
        m=(('root','C',('p',),(),('off','D')),('sub','D',(),('p',),('on',)))
        r=self.check((('p',),a,('C','D'),m,('p',),('C',)),2)
        self.assertEqual(r['plan'],('off','on'))
        # Parent p need not remain true; child negative p is checked after off.
        self.assertEqual(r['final'],('p',))

    def test_failed_branch_restores_state_and_method_allowance(self):
        a=(('consume',('p',),(),(),('p',)),('need',('p',),(),('q',),()))
        m=(('bad','C',(),(),('consume','need')),('good','C',(),(),('need',)))
        r=self.check((('p','q'),a,('C',),m,('p',),('C',)),1)
        self.assertEqual(r['plan'],('need',));self.assertEqual(r['final'],('p','q'))
        # An executable primitive cannot be inserted to rescue an unsupported task.
        self.assertEqual(self.check((('p','q'),a,('C',),(),('p',),('C',)),4)['status'],'bounded-failure')

    def test_total_order_not_shortest_plan(self):
        a=(('wait',(),(),(),()),('finish',(),(),('done',),()))
        m=(('slow','C',(),(),('wait','finish')),('fast','C',(),(),('finish',)))
        r=self.check((('done',),a,('C',),m,(),('C',)),1)
        self.assertEqual(r['plan'],('wait','finish'))
        self.assertEqual(self.check((('done',),a,('C',),m[::-1],(),('C',)),1)['plan'],('finish',))

    def test_full_validation(self):
        base=(('p',),(('a',(),(),(),()),),('C',),(('m','C',(),(),('a',)),),(),())
        bad=[('p',)+base[1:],(('p','p'),)+base[1:],((True,),)+base[1:]]
        for idx,val in [(1,(('a',(),(),('p',),('p',)),)),(1,(('a',('p',),('p',),(),()),)),(2,('a',)),(2,('C','C')),(3,(('m','a',(),(),()),)),(3,(('m','C',('p',),('p',),()),)),(3,(('m','C',(),(),('missing',)),)),(3,(('m','C',(),(),()),('m','C',(),(),()))),(4,('missing',)),(5,('missing',))]:
            row=list(base);row[idx]=val;bad.append(tuple(row))
        for args in bad:
            with self.assertRaises(ValueError):N['solve'](*args,max_nodes=0)
        for field in ('max_methods','max_nodes'):
            for val in (-1,True,1.0,'2'):
                with self.assertRaises(ValueError):N['solve'](*base,**{field:val})
        # Recurring task occurrences are retained, while repeated facts are collapsed.
        duplicated=(('p',),(('a',('p','p'),(),(),()),),(),(),('p','p'),('a','a'))
        self.assertEqual(self.check(duplicated,0)['plan'],('a','a'))

    def test_bilingual_content(self):
        docs=DOCS
        for d in docs:
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',d),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(re.findall(r'```python\n(.*?)\n```',d,re.S),[CODE.strip()])
            self.assertEqual(len(re.findall(r'<strong>(?:Answer:|答案：)</strong>',d)),4)
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))


if __name__=='__main__':unittest.main()
