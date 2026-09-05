"""Explicit truth-table transition matrices and shortest path-word oracle."""
from pathlib import Path
from itertools import product, combinations
from copy import deepcopy
import contextlib,io,random,re,unittest
ARTICLES=Path(__file__).resolve().parents[1]/'src/content/articles'
DOCS=[(ARTICLES/lang/'classical-planning.mdx').read_text() for lang in ('en','zh')]
CODE=re.search(r'```python\n(.*?)\n```',DOCS[0],re.S)[1]
N={'__name__':'example'}
exec(CODE,N)


def matrix(atoms,actions):
    states=tuple(product((False,True),repeat=len(atoms)))
    index={s:i for i,s in enumerate(states)};position={a:i for i,a in enumerate(atoms)}
    edges=[];words=[[None]*len(states) for _ in states]
    for i,state in enumerate(states):
        words[i][i]=();out=[]
        for aid,pre,neg,add,delete in actions:
            if any(not state[position[a]] for a in pre) or any(state[position[a]] for a in neg):out.append(None);continue
            target=tuple(True if a in add else False if a in delete else state[j] for j,a in enumerate(atoms))
            out.append(index[target])
        edges.append(tuple(out))
        for a,j in enumerate(out):
            if j is not None:
                candidate=(a,)
                if words[i][j] is None or (len(candidate),candidate)<(len(words[i][j]),words[i][j]):words[i][j]=candidate
    # All-pairs dynamic programming over permitted intermediate states; no BFS.
    for k in range(len(states)):
        for i in range(len(states)):
            if words[i][k] is None:continue
            for j in range(len(states)):
                if words[k][j] is None:continue
                w=words[i][k]+words[k][j];old=words[i][j]
                if old is None or (len(w),w)<(len(old),old):words[i][j]=w
    return states,index,tuple(edges),words


def reference(atoms,actions,initial,positive=(),negative=(),cap=None,compiled=None):
    states,index,edges,words=compiled or matrix(atoms,actions)
    start=index[tuple(a in initial for a in atoms)]
    describe=lambda i:tuple(a for a,b in zip(atoms,states[i]) if b)
    good=lambda i:all(states[i][atoms.index(a)] for a in positive) and all(not states[i][atoms.index(a)] for a in negative)
    discovered={start};expanded=checks=0
    def answer(status,target=None):
        moves=path=None
        if status=='found':
            w=words[start][target];moves=tuple(actions[a][0] for a in w);s=start;path=[describe(s)]
            for a in w:s=edges[s][a];path.append(describe(s))
            path=tuple(path)
        return dict(status=status,plan=moves,states=path,expanded=expanded,action_checks=checks,discovered=len(discovered))
    if good(start):return answer('found',start)
    reachable=sorted((i for i in range(len(states)) if words[start][i] is not None),key=lambda i:(len(words[start][i]),words[start][i]))
    # State visit order comes from the independent all-pairs path matrix.
    for i in reachable:
        if cap is not None and expanded>=cap:return answer('unknown')
        expanded+=1
        for j in edges[i]:
            checks+=1
            if j is None or j in discovered:continue
            discovered.add(j)
            if good(j):return answer('found',j)
    return answer('no-plan')


def replay_reference(atoms,actions,initial,moves):
    positions={a:i for i,a in enumerate(atoms)}
    state=tuple(a in initial for a in atoms);path=[tuple(a for a,b in zip(atoms,state) if b)]
    lookup={a[0]:a for a in actions}
    for step,aid in enumerate(moves):
        _,pre,neg,add,delete=lookup[aid]
        if any(not state[positions[a]] for a in pre) or any(state[positions[a]] for a in neg):return False,step,tuple(path)
        state=tuple(True if a in add else False if a in delete else state[i] for i,a in enumerate(atoms))
        path.append(tuple(a for a,b in zip(atoms,state) if b))
    return True,None,tuple(path)


def fields(atoms):
    return [(tuple(a for a,f in zip(atoms,flags) if f==1),tuple(a for a,f in zip(atoms,flags) if f==2)) for flags in product(range(3),repeat=len(atoms))]


class ClassicalPlanningArticleTests(unittest.TestCase):
    def compare(self,atoms,actions,initial,pos=(),neg=(),cap=None,compiled=None):
        actual=N['plan'](atoms,actions,initial,pos,neg,cap)
        self.assertEqual(actual,reference(atoms,actions,initial,pos,neg,cap,compiled))
        if actual['plan'] is not None:
            valid,failed,path=replay_reference(atoms,actions,initial,actual['plan'])
            self.assertTrue(valid);self.assertIsNone(failed);self.assertEqual(path,actual['states'])
            self.assertEqual(N['replay'](atoms,actions,initial,pos,neg,actual['plan']),dict(valid=True,goal=True,failed_at=None,states=path))
        return actual

    def test_main_shortest_certificate_and_exact_budget(self):
        a,r,s,g=N['ATOMS'],N['ACTIONS'],N['INITIAL'],N['GOAL'];m=matrix(a,r)
        full=self.compare(a,r,s,g,compiled=m)
        self.assertEqual(full['plan'],('open','pick_A','move_A_B','drop_B','move_B_A'))
        self.assertEqual(tuple(full[k] for k in ('expanded','action_checks','discovered')),(7,45,8))
        for cap in range(9):
            got=self.compare(a,r,s,g,cap=cap,compiled=m)
            self.assertEqual(got['status'],'unknown' if cap<7 else 'found')
        start=m[1][tuple(x in s for x in a)]
        reachable=[tuple(x for x,b in zip(a,bits) if b) for i,bits in enumerate(m[0]) if m[3][start][i] is not None]
        self.assertEqual(len(reachable),8)
        for state in reachable:
            self.assertEqual(sum(x in state for x in ('at_A','at_B')),1)
            self.assertEqual(sum(x in state for x in ('box_A','box_B','holding')),1)
            self.assertEqual('hand_free' in state,'holding' not in state)
            self.assertEqual(sum(x in state for x in ('door_open','door_closed')),1)
        out=io.StringIO()
        with contextlib.redirect_stdout(out):exec(CODE,{'__name__':'__main__'})
        self.assertEqual(out.getvalue(),re.search(r'```text\n(.*?)\n```',DOCS[0],re.S)[1]+'\n')

    def test_all_one_atom_action_collections(self):
        atoms=('p',);pool=[(f'a{i}',*pre,*eff) for i,(pre,eff) in enumerate(product(fields(atoms),repeat=2))]
        count=0
        for flags in product((False,True),repeat=9):
            actions=tuple(r for r,f in zip(pool,flags) if f);m=matrix(atoms,actions)
            for initial in ((),atoms):
                for pos,neg in fields(atoms):
                    for cap in (None,0,1,2):self.compare(atoms,actions,initial,pos,neg,cap,m);count+=1
        self.assertEqual(count,12288)

    def test_all_two_atom_single_actions(self):
        atoms=('a','b');count=0
        pool=[('act',*pre,*eff) for pre,eff in product(fields(atoms),repeat=2)]
        for actions in [()]+[(r,) for r in pool]:
            m=matrix(atoms,actions)
            for bits in product((False,True),repeat=2):
                initial=tuple(a for a,b in zip(atoms,bits) if b)
                for pos,neg in fields(atoms):
                    for cap in (None,0,1):self.compare(atoms,actions,initial,pos,neg,cap,m);count+=1
        self.assertEqual(count,8856)

    def test_seeded_models_reordering_and_duplicate_fields(self):
        rng=random.Random(612509);count=0
        for _ in range(240):
            atoms=tuple(f'原子:{i}\n' for i in range(rng.randrange(5)));f=fields(atoms)
            actions=tuple((f'move:{j}',*rng.choice(f),*rng.choice(f)) for j in range(rng.randrange(9)))
            initial=tuple(a for a in atoms if rng.randrange(2));pos,neg=rng.choice(f);m=matrix(atoms,actions)
            before=deepcopy((atoms,actions,initial,pos,neg))
            for cap in (None,0,1,3):self.compare(atoms,actions,initial,pos,neg,cap,m);count+=1
            self.assertEqual((atoms,actions,initial,pos,neg),before)
            repeated=[[a]+[list(v+v) for v in row] for a,*row in actions]
            self.assertEqual(N['plan'](atoms,repeated,initial+initial,pos+pos,neg+neg),N['plan'](atoms,actions,initial,pos,neg))
            reverse=self.compare(atoms,actions[::-1],initial,pos,neg)
            normal=N['plan'](atoms,actions,initial,pos,neg)
            self.assertEqual(reverse['status'],normal['status'])
            if normal['plan'] is not None:self.assertEqual(len(reverse['plan']),len(normal['plan']))
        self.assertEqual(count,960)

    def test_empty_goal_unreachable_noop_and_exhaustion(self):
        self.assertEqual(self.compare((),(),())['plan'],())
        self.assertEqual(self.compare(('p',),(),('p',),('p',),cap=0)['plan'],())
        for cap,status in ((0,'unknown'),(1,'no-plan'),(2,'no-plan')):
            self.assertEqual(self.compare(('p',),(),(),('p',),cap=cap)['status'],status)
        noop=(('wait',(),(),(),()),)
        r=self.compare(('p',),noop,(),('p',));self.assertEqual((r['expanded'],r['discovered']),(1,1))
        a,r,s,g=N['ATOMS'],N['ACTIONS'][1:],N['INITIAL'],N['GOAL'];m=matrix(a,r)
        no=self.compare(a,r,s,g,compiled=m);self.assertEqual((no['status'],no['expanded'],no['action_checks'],no['discovered']),('no-plan',2,12,2))
        self.assertEqual(self.compare(a,r,s,g,cap=1,compiled=m)['status'],'unknown')
        self.assertEqual(self.compare(a,r,s,g,cap=2,compiled=m)['status'],'no-plan')

    def test_preconditions_effect_persistence_and_replay_failure(self):
        a=('p','q','r');r=(('change',('p',),('q',),('q',),('p',)),)
        ok=self.compare(a,r,('p','r'),('q',),('p',));self.assertEqual(ok['states'][-1],('q','r'))
        fail=N['replay'](a,r,('q',),(),(),('change',))
        self.assertEqual(fail,dict(valid=False,goal=False,failed_at=0,states=(('q',),)))
        repeated=N['replay'](a,r,('p','r'),(),(),('change','change'))
        valid,failed,states=replay_reference(a,r,('p','r'),('change','change'))
        self.assertEqual(repeated,dict(valid=valid,goal=False,failed_at=failed,states=states))
        self.assertEqual(N['replay'](a,r,('p',),('q',),(),())['goal'],False)
        # Generic validation does not establish physical location exclusivity.
        both=N['plan'](('at_A','at_B'),(),('at_A','at_B'),('at_A','at_B'))
        self.assertEqual(both['plan'],())

    def test_action_order_ties_and_duplicate_transitions(self):
        a=('p','q');r=(('Z',(),(),('p',),()),('A',(),(),('p',),()),('finish',('p',),(),('q',),()))
        first=self.compare(a,r,(),('q',));other=self.compare(a,r[::-1],(),('q',))
        self.assertEqual(first['plan'],('Z','finish'));self.assertEqual(other['plan'],('A','finish'))
        self.assertEqual(first['discovered'],3)
        direct=r+(('direct',(),(),('q',),()),)
        self.assertEqual(self.compare(a,direct,(),('q',))['plan'],('direct',))

    def test_invalid_inputs_and_full_validation(self):
        base=dict(atoms=('p',),actions=(),initial=(),goal_true=(),goal_false=())
        bad=[dict(atoms='p'),dict(atoms=('p','p')),dict(atoms=('',)),dict(atoms=(True,)),dict(initial=('x',)),dict(initial='p'),dict(goal_true=('x',)),dict(goal_false=(False,)),dict(goal_true=('p',),goal_false=('p',)),dict(actions='none'),dict(actions=(('a',(),()),)),dict(actions=(('a',(),(),('p',),('p',)),)),dict(actions=(('a',('p',),('p',),(),()),)),dict(actions=(('a',(),(),('x',),()),)),dict(actions=(('',(),(),(),()),)),dict(actions=(('a','p',(),(),()),)),dict(actions=(('a',(),(),(),()),('a',(),(),(),())))]
        bad += [dict(max_expansions=x) for x in (-1,True,1.0,'1')]
        for update in bad:
            with self.subTest(update=update),self.assertRaises(ValueError):N['plan'](**(base|update))
        for moves in ('a',('missing',),(False,),None):
            with self.assertRaises(ValueError):N['replay'](('p',),(),(),(),(),moves)
        # A satisfied goal does not excuse an invalid unused action declaration.
        with self.assertRaises(ValueError):N['plan'](('p',),(('bad',(),(),('x',),()),),('p',),('p',))
        self.assertEqual(len(bad),21)

    def test_bilingual_article(self):
        docs=DOCS
        for d in docs:
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',d),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(re.findall(r'```python\n(.*?)\n```',d,re.S),[CODE.strip()])
            self.assertEqual(len(re.findall(r'<strong>(?:Answer:|答案：)</strong>',d)),4)
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))


if __name__=='__main__':unittest.main()
