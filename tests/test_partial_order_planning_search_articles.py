"""Small independent total-order semantics check partial-order certificates."""
import contextlib, copy, io, itertools, json, random, re, unittest
from pathlib import Path
ARTICLES=Path(__file__).resolve().parents[1]/'src/content/articles'
DOCS=[(ARTICLES/lang/'partial-order-planning.mdx').read_text() for lang in ('en','zh')]
CODE=re.search(r'```python\n(.*?)\n```',DOCS[0],re.S)[1]
EXPECTED_STDOUT=re.search(r'```text\n(.*?)\n```',DOCS[0],re.S)[1]+'\n'
N={'__name__':'article_example'}
exec(CODE,N)
STATS=dict(queries=0,permutations=0,linearizations=0)


def valid_words(atoms, initial, goal, rows):
    valid=set();lookup={r[0]:r for r in rows}
    for word in itertools.permutations(lookup):
        STATS['permutations']+=1
        state=tuple(a in initial for a in atoms)
        for key in word:
            _,_,pre,add,delete=lookup[key]
            if not all(state[atoms.index(a)] for a in pre):break
            state=tuple(True if a in add else False if a in delete else old
                        for a,old in zip(atoms,state))
        else:
            if all(state[atoms.index(a)] for a in goal):valid.add(word)
    return valid


def verify(case,args):
    atoms,initial,goal,rows=args
    words=valid_words(*args);got=N['partial_order_plan'](*args);STATS['queries']+=1
    case.assertEqual(got['status'],'found' if words else 'no-plan-for-occurrences')
    if not words:
        case.assertIsNone(got['order']);case.assertIsNone(got['links']);return got
    lookup={r[0]:(set(r[2]),set(r[3]),set(r[4])) for r in rows}
    lookup[N['START']]=(set(),set(initial),set())
    lookup[N['FINISH']]=(set(goal),set(),set())
    needs={(key,p) for key,(pre,_,_) in lookup.items() for p in pre}
    case.assertEqual({(v,p) for u,p,v in got['links']},needs)
    case.assertEqual(len(got['links']),len(needs))
    for u,p,v in got['links']:
        case.assertIn(p,lookup[u][1]);case.assertIn(p,lookup[v][0]);case.assertIn((u,v),got['order'])
    linear=[]
    for word in itertools.permutations(r[0] for r in rows):
        index={N['START']:-1,N['FINISH']:len(rows),**{s:i for i,s in enumerate(word)}}
        if all(index[a]<index[b] for a,b in got['order']):linear.append(word)
    case.assertTrue(linear)
    case.assertTrue(set(linear)<=words)
    STATS['linearizations']+=len(linear)
    return got


class PartialOrderChecks(unittest.TestCase):
    def test_scanner_and_all_linearizations(self):
        before=STATS['linearizations']
        result=verify(self,N['scanner_task']())
        self.assertEqual(STATS['linearizations']-before,4)
        self.assertEqual(result['checked'],7)
        real={(a,b) for a,b in result['order'] if a!=N['START'] and b!=N['FINISH']}
        self.assertEqual(real,{('reset#1','calibrate#1'),('calibrate#1','scan#1'),('reset#1','scan#1')})
        args=N['scanner_task']();words=valid_words(*args)
        self.assertEqual(len(words),8)  # Two reset placements, label anywhere.
        self.assertFalse(any('label#1' in pair for pair in real))
        out=io.StringIO()
        with contextlib.redirect_stdout(out):exec(CODE,{'__name__':'__main__'})
        self.assertEqual(out.getvalue(),EXPECTED_STDOUT)

    def test_small_exhaustive_actions(self):
        patterns=[(pre,add,delete) for pre in [(),('p',)]
                  for add,delete in [((),()),(('p',),()),((),('p',))]]
        for a,b in itertools.product(patterns,repeat=2):
            rows=(('a','action_a',*a),('b','action_b',*b))
            for initial,goal in itertools.product([(),('p',)],repeat=2):
                verify(self,(('p',),initial,goal,rows))

    def test_seeded_small_models(self):
        rng=random.Random(50917);atoms=('p','q','r')
        for _ in range(80):
            rows=[]
            for i in range(rng.randrange(6)):
                roles=[rng.randrange(3) for _ in atoms]
                pre=tuple(a for a in atoms if rng.randrange(2))
                rows.append((str(i),'action'+str(i),pre,
                             tuple(a for a,r in zip(atoms,roles) if r==1),
                             tuple(a for a,r in zip(atoms,roles) if r==2)))
            initial=tuple(a for a in atoms if rng.randrange(2))
            goal=tuple(a for a in atoms if rng.randrange(2))
            verify(self,(atoms,initial,goal,rows))

    def test_endpoints_and_threat_directions(self):
        # A consumer may delete its own precondition after checking it.
        verify(self,(('p','q'),('p',),('q',),(('use','use',('p',),('q',),('p',)),)))
        # Start cannot be preceded: its link forces promotion after the consumer.
        a=verify(self,(('p','q'),('p',),('q',),(
            ('use','use',('p',),('q',),()),('erase','erase',(),(),('p',)))))
        self.assertIn(('use','erase'),a['order'])
        # Finish cannot be followed: a goal link forces demotion before producer.
        a=verify(self,(('p',),(),('p',),(
            ('make','make',(),('p',),()),('erase','erase',(),(),('p',)))))
        self.assertIn(('erase','make'),a['order'])
        # Self-support and mutually unsupported cycles must both fail.
        verify(self,(('p',),(),(),(('self','self',('p',),('p',),()),)))
        verify(self,(('p','q'),(),('p',),(
            ('a','a',('q',),('p',),()),('b','b',('p',),('q',),()))))

    def test_occurrences_are_required_and_not_action_names(self):
        self.assertEqual(verify(self,((),(),(),()))['links'],())
        # Empty goal does not allow dropping an inapplicable selected action.
        a=verify(self,(('p',),(),(),(('unused','unused',('p',),(),()),)))
        self.assertEqual(a['status'],'no-plan-for-occurrences')
        # Reusing one action definition under two distinct instance identities.
        a=verify(self,(('p',),(),('p',),(
            ('make#1','make',(),('p',),()),('make#2','make',(),('p',),()))))
        self.assertTrue(any('make#1' in edge for edge in a['order']))
        self.assertTrue(any('make#2' in edge for edge in a['order']))
        a=verify(self,(('p',),(),(),(('noop','noop',(),(),()),)))
        self.assertIn((N['START'],'noop'),a['order'])

    def test_budgets_include_finished_partial_plans(self):
        for args in [N['scanner_task'](),((),(),(),()),
                     (('p',),(),(),(('x','x',('p',),(),()),))]:
            full=N['partial_order_plan'](*args)
            for cap in range(full['checked']):
                a=N['partial_order_plan'](*args,budget=cap)
                self.assertEqual(a,dict(status='unknown',checked=cap,order=None,links=None))
            self.assertEqual(N['partial_order_plan'](*args,budget=full['checked']),full)
        self.assertEqual(N['partial_order_plan']((),(),(),(),budget=0)['status'],'unknown')
        self.assertEqual(N['partial_order_plan']((),(),(),(),budget=1)['status'],'found')

    def test_input_copy_and_reordering(self):
        args=(['p','p'],[],['p','p'],[('two','make',[],['p','p'],[]),('one','make',[],['p'],[])])
        old=copy.deepcopy(args);a=N['partial_order_plan'](*args)
        self.assertEqual(args,old)
        b=N['partial_order_plan'](('p',),(),('p',),list(reversed(args[3])))
        self.assertEqual(a,b)

    def test_invalid_inputs(self):
        bad=[('p',(),(),()),(('p',),('q',),(),()),(('p',),(),('q',),()),
             (('p',),(),(),{}),(('p',),(),(),[['x','a',[],[],[]]]),
             (('p',),(),(),[('', 'a',(),(),())]),
             (('p',),(),(),[(N['START'],'a',(),(),())]),
             (('p',),(),(),[('x','a',(),(),()),('x','b',(),(),())]),
             (('p',),(),(),[('x','a',(),(),()),('y','a',(),('p',),())]),
             (('p',),(),(),[('x','a',(),('p',),('p',))]),
             (('p',),(),(),[('x',False,(),(),())]),
             (('p',),(),(),[('x','a',('q',),(),())])]
        for args in bad:
            with self.assertRaises(ValueError):N['partial_order_plan'](*args)
        for cap in [True,-1,1.0,'1']:
            with self.assertRaises(ValueError):N['partial_order_plan']((),(),(),(),budget=cap)

    def test_bilingual_contract(self):
        docs=DOCS
        for text in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',text,re.S)[1],CODE.rstrip())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',text),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(text.count('<details>'),4)
            self.assertEqual(json.loads(text.split('---',2)[1])['review'],'checked')
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))

if __name__=='__main__':unittest.main()
