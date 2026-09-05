from pathlib import Path
import copy,itertools,random,re,runpy,unittest
ARTICLES=Path(__file__).resolve().parents[1]/'src/content/articles'
DOCS=[(ARTICLES/lang/'planning-uncertainty.mdx').read_text() for lang in ('en','zh')]
CODE=re.search(r'```python\n(.*?)\n```',DOCS[0],re.S)[1]
EXPECTED_STDOUT=re.search(r'```text\n(.*?)\n```',DOCS[0],re.S)[1]+'\n'
N={'__name__':'article_example'}
exec(CODE,N)
COUNTS={'oracle_models':0,'witnesses':0}

def backward_distance(states,actions,initial,goals):
    # Maximal start sets for one common suffix, grown backward by universal preimages.
    n=len(states);idx={s:i for i,s in enumerate(states)}
    def mask(xs):return sum(1<<idx[s] for s in set(xs))
    transitions=[{idx[s]:mask(ts) for s,ts in rows} for _,rows in actions]
    initial,goal=mask(initial),mask(goals)
    layer={goal};seen={goal};depth=0
    while layer:
        if any(initial&target==initial for target in layer):return depth
        nxt=set()
        for target in layer:
            for table in transitions:
                pre=sum(1<<s for s,ends in table.items() if ends and ends&target==ends)
                if pre and pre not in seen:nxt.add(pre)
        seen|=nxt;layer=nxt;depth+=1
    return None


def replay_histories(states,actions,initial,goals,plan,beliefs):
    # Retain whole outcome histories; do not use the planner's belief update.
    histories=[(s,) for s in set(initial)];tables={a:dict(rows) for a,rows in actions}
    assert set(beliefs[0])==set(initial)
    for step,action in enumerate(plan):
        expanded=[]
        for history in histories:
            ends=tables[action].get(history[-1],())
            assert ends,'Action inapplicable on a possible execution'
            expanded.extend(history+(t,) for t in ends)
        histories=expanded
        assert {h[-1] for h in histories}==set(beliefs[step+1])
    assert histories and all(h[-1] in goals for h in histories)
    return histories


class UncertainPlanningTests(unittest.TestCase):
    def verify(self,args):
        expected=backward_distance(*args);actual=N['conformant_plan'](*args)
        COUNTS['oracle_models']+=1
        if expected is None:
            self.assertEqual(actual['status'],'no-conformant-plan')
            self.assertIsNone(actual['plan']);self.assertIsNone(actual['beliefs'])
        else:
            self.assertEqual(actual['status'],'found');self.assertEqual(len(actual['plan']),expected)
            replay_histories(*args,actual['plan'],actual['beliefs']);COUNTS['witnesses']+=1
        return actual

    def test_main(self):
        r=self.verify(N['kiln_example']())
        self.assertEqual(r['plan'],('cool','load','controlled_fire'))
        self.assertEqual(r['beliefs'],(('cold','warm'),('cold',),('loaded',),('ready',)))
        self.assertEqual((r['expanded'],r['discovered'],r['action_checks']),(3,5,12))
        self.assertEqual(len(replay_histories(*N['kiln_example'](),r['plan'],r['beliefs'])),2)
        self.assertEqual(self.verify(N['kiln_example'](False))['status'],'no-conformant-plan')

    def test_all_two_state_single_action_domains(self):
        states=('s','t');sets=[tuple(s for i,s in enumerate(states) if m>>i&1) for m in range(4)]
        for left,right in itertools.product(sets,repeat=2):
            action=[('a',[('s',left),('t',right)])]
            for initial in sets[1:]:
                for goal in sets:self.verify((states,action,initial,goal))

    def test_seeded_models_and_input_preservation(self):
        rng=random.Random(591234);states=('a','b','c')
        for _ in range(80):
            actions=[('act'+str(k),[(s,tuple(t for t in states if rng.randrange(2)))
                                    for s in states if rng.randrange(4)]) for k in range(2)]
            initial=tuple(s for s in states if rng.randrange(2)) or ('a',)
            args=(states,actions,initial,tuple(s for s in states if rng.randrange(2)))
            before=copy.deepcopy(args);self.verify(args);self.assertEqual(args,before)

    def test_preconditions_are_universal(self):
        args=(('s','t','g'),[('a',[('s',['g'])])],('s','t'),('g',))
        self.assertEqual(self.verify(args)['status'],'no-conformant-plan')
        # Explicit zero successors is the same inapplicability as an omitted origin.
        explicit=(args[0],[('a',[('s',['g']),('t',[])])],args[2],args[3])
        self.assertEqual(N['conformant_plan'](*args),N['conformant_plan'](*explicit))
        with self.assertRaises(AssertionError):
            replay_histories(*args,('a',),(('s','t'),('g',)))

    def test_success_must_cover_all_outcomes(self):
        args=(('s','g','bad'),[('risk',[('s',['g','bad'])])],('s',),('g',))
        self.assertEqual(self.verify(args)['status'],'no-conformant-plan')
        with self.assertRaises(AssertionError):
            replay_histories(*args,('risk',),(('s',),('g','bad')))
        # Goal is a set of acceptable worlds, not a demand for one known world.
        r=self.verify((args[0],args[1],args[2],('g','bad')))
        self.assertEqual(r['beliefs'][-1],('g','bad'))

    def test_observations_and_retry_are_not_implemented(self):
        args=(('left','right','g'),[('L',[('left',['g'])]),('R',[('right',['g'])])],
              ('left','right'),('g',))
        self.assertEqual(self.verify(args)['status'],'no-conformant-plan')
        # A hypothetical exact sensor would permit two different branch actions.
        for state,action in [('left','L'),('right','R')]:
            replay_histories(args[0],args[1],(state,),args[3],(action,),((state,),('g',)))
        retry=(('waiting','done'),[('try',[('waiting',['waiting','done']),('done',['done'])])],
               ('waiting',),('done',))
        r=self.verify(retry);self.assertEqual((r['expanded'],r['discovered']),(2,2))

    def test_budgets_and_empty_action_set(self):
        args=N['kiln_example']();full=N['conformant_plan'](*args)
        for cap in range(4):
            r=N['conformant_plan'](*args,max_expansions=cap)
            if cap<3:self.assertEqual((r['status'],r['expanded']),('unknown',cap))
            else:self.assertEqual(r,full)
        args=(('s',),[],('s',),('s',))
        self.assertEqual(N['conformant_plan'](*args,max_expansions=0)['plan'],())
        no_goal=(('s',),[],('s',),())
        self.assertEqual(N['conformant_plan'](*no_goal,max_expansions=0)['status'],'unknown')
        self.assertEqual(N['conformant_plan'](*no_goal,max_expansions=1)['status'],'no-conformant-plan')
        r=N['conformant_plan'](['s','g'],[('go',[('s',['g','g'])])],['s','s'],['g'])
        self.assertEqual(r['plan'],('go',))

    def test_invalid_inputs(self):
        good=(('s',),[],('s',),('s',))
        cases=[('s',[],('s',),()),((),[],(),()),(('s','s'),[],('s',),()),
               (('s',),[],(),()),(('s',),[],('x',),()),(('s',),[],('s',),('x',)),
               (('s',),[('a',[]),('a',[])],('s',),()),
               (('s',),[('a',[('s',[]),('s',[])])],('s',),()),
               (('s',),[('a',[('x',[])])],('s',),()),
               (('s',),[('a',[('s',['x'])])],('s',),()),
               (('s',),[('a',[('s','s')])],('s',),()),
               (('s',),[(False,[])],('s',),())]
        for args in cases:
            with self.assertRaises(ValueError):N['conformant_plan'](*args,max_expansions=0)
        for cap in (-1,True,1.5,'2'):
            with self.assertRaises(ValueError):N['conformant_plan'](*good,max_expansions=cap)

    def test_bilingual_code(self):
        docs=DOCS
        for d in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',d,re.S)[1],CODE.rstrip())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',d),['intuition','theory','implementation','limitations','exercises','research'])
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))

if __name__=='__main__':
    result=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromTestCase(UncertainPlanningTests))
    print(COUNTS)
    raise SystemExit(not result.wasSuccessful())
