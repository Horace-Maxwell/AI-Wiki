"""Forward Boolean transition matrices independently check goal regression."""
import contextlib, copy, io, itertools, json, random, re, unittest
from pathlib import Path
ARTICLES=Path(__file__).resolve().parents[1]/'src/content/articles'
DOCS=[(ARTICLES/lang/'strips.mdx').read_text() for lang in ('en','zh')]
CODE=re.search(r'```python\n(.*?)\n```',DOCS[0],re.S)[1]
N = {'__name__': 'checked_example'}
exec(CODE, N)


def sets(atoms):
    return [tuple(a for i,a in enumerate(atoms) if mask>>i&1) for mask in range(1<<len(atoms))]


def distances(atoms, actions):
    # Truth-vector transition, then all-pairs Floyd distances: no regression.
    states = sets(atoms); index = {s:i for i,s in enumerate(states)}; count=len(states)
    d = [[0 if i==j else float('inf') for j in range(count)] for i in range(count)]
    for i, values in enumerate(states):
        for _,pre,add,delete in actions:
            if all(a in values for a in pre):
                out=tuple(a for a in atoms if a in add or (a in values and a not in delete))
                j=index[out];d[i][j]=min(d[i][j],1)
    for k in range(count):
        for i in range(count):
            for j in range(count):d[i][j]=min(d[i][j],d[i][k]+d[k][j])
    return states,d


def verify(test, atoms, actions):
    model=N['STRIPS'](atoms,actions);states,d=distances(atoms,actions);queries=0
    for i,initial in enumerate(states):
        for goal in states:
            expected=min(d[i][j] for j,s in enumerate(states) if all(a in s for a in goal))
            answer=model.solve(initial,goal);queries+=1
            test.assertEqual(answer['status'],'no-plan' if expected==float('inf') else 'solved')
            test.assertLessEqual(answer['discovered'],1<<len(atoms))
            test.assertLessEqual(answer['expanded'],answer['discovered'])
            test.assertLessEqual(answer['action_tests'],answer['expanded']*len(actions))
            if expected==float('inf'):test.assertIsNone(answer['plan']);continue
            test.assertEqual(len(answer['plan']),expected)
            s=set(initial);lookup={a[0]:a[1:] for a in actions};history=[frozenset(s)]
            for key in answer['plan']:
                pre,add,delete=lookup[key];test.assertTrue(all(a in s for a in pre))
                s={a for a in atoms if a in add or (a in s and a not in delete)}
                history.append(frozenset(s))
            test.assertTrue(all(a in s for a in goal))
            test.assertEqual(model.replay(initial,answer['plan']),tuple(history))
    return queries


class STRIPSChecks(unittest.TestCase):
    def test_all_two_atom_two_action_domains(self):
        atoms=('p','q');sub=sets(atoms)
        triples=[(pre,add,delete) for pre in sub for add in sub for delete in sub if not set(add)&set(delete)]
        cases=0
        for a,b in itertools.product(triples,repeat=2):
            cases+=verify(self,atoms,(('a',*a),('b',*b)))
        self.assertEqual(len(triples),36);self.assertEqual(cases,20736)

    def test_all_three_atom_single_actions(self):
        atoms=('p','q','r');sub=sets(atoms);cases=0
        for pre,add,delete in itertools.product(sub,repeat=3):
            if not set(add)&set(delete):cases+=verify(self,atoms,(('a',pre,add,delete),))
        self.assertEqual(cases,13824)

    def test_seeded_four_atom_domains(self):
        rng=random.Random(68312);atoms=('p','q','r','s');sub=sets(atoms)
        for _ in range(80):
            actions=[]
            for i in range(rng.randrange(1,8)):
                roles=[rng.randrange(3) for _ in atoms]
                actions.append((str(i),rng.choice(sub),tuple(a for a,r in zip(atoms,roles) if r==1),tuple(a for a,r in zip(atoms,roles) if r==2)))
            verify(self,atoms,actions)

    def test_exhibit_full_stdout_and_order(self):
        out=io.StringIO()
        with contextlib.redirect_stdout(out):exec(CODE,{'__name__':'__main__'})
        self.assertEqual(out.getvalue(),re.search(r'```text\n(.*?)\n```',DOCS[0],re.S)[1]+'\n')
        model=N['exhibit']();a=model.solve(('raw',),('inspected','sealed'))
        self.assertEqual(a,dict(status='solved',plan=('wash','prime','paint','inspect','seal'),expanded=13,action_tests=65,discovered=17))
        self.assertEqual(model.solve(('raw',),('painted','sealed'))['status'],'no-plan')
        with self.assertRaises(ValueError):model.replay(('painted',),('seal','inspect'))
        # Removing the threat guard would regress an impossible goal to an initial one.
        faulty_regression=(set(('painted','sealed'))-{'sealed'})|{'painted'}
        self.assertTrue(faulty_regression<={'painted'})
        self.assertEqual(model.solve(('painted',),('painted','sealed'))['status'],'no-plan')

    def test_budgets_do_not_turn_unknown_into_no_plan(self):
        model=N['exhibit']();full=model.solve(('raw',),('inspected','sealed'))
        for cap in range(full['expanded']):
            a=model.solve(('raw',),('inspected','sealed'),cap)
            self.assertEqual(a['status'],'unknown');self.assertIsNone(a['plan']);self.assertEqual(a['expanded'],cap)
        self.assertEqual(model.solve(('raw',),('inspected','sealed'),13),full)
        self.assertEqual(model.solve(('sealed',),('sealed',),0)['plan'],())
        empty=N['STRIPS'](('p',),())
        self.assertEqual(empty.solve((),('p',),0)['status'],'unknown')
        self.assertEqual(empty.solve((),('p',),1)['status'],'no-plan')
        self.assertEqual(empty.solve((),(),0)['status'],'solved')

    def test_permutations_duplicate_atoms_and_input_copies(self):
        atoms=['p','q'];actions=[('b',['p'],['q'],[]),('a',[],['p'],[])]
        before=copy.deepcopy((atoms,actions));model=N['STRIPS'](atoms,actions)
        expected=model.solve((),('q',));self.assertEqual(expected['plan'],('a','b'))
        self.assertEqual((atoms,actions),before)
        actions[0][1].clear();atoms.clear()
        self.assertEqual(model.solve((),('q',)),expected)
        duplicated=N['STRIPS'](('q','p','p'),(('a',(),('p','p'),()),('b',('p','p'),('q',),())))
        self.assertEqual(duplicated.solve((),('q','q')),expected)
        # A shorter action sequence beats a lexically earlier longer route.
        direct=N['STRIPS'](('p','q'),(('a',(),('p',),()),('b',('p',),('q',),()),('z',(),('q',),())))
        self.assertEqual(direct.solve((),('q',))['plan'],('z',))

    def test_relevance_and_precondition_are_both_needed(self):
        model=N['STRIPS'](('p','q'),(('need_p',('p',),('q',),()),('noop',(),(),())))
        self.assertEqual(model.solve((),('q',))['status'],'no-plan')
        self.assertEqual(model.solve(('p',),('q',))['plan'],('need_p',))
        self.assertEqual(model.solve(('p','q'),('q',))['plan'],())
        # Positive atom lists: a spelling such as 'not-p' has no built-in negation.
        model=N['STRIPS'](('p','not-p'),(('x',(),('not-p',),()),))
        self.assertEqual(model.replay(('p',),('x',))[-1],frozenset(('p','not-p')))
        empty=N['STRIPS']((),());self.assertEqual(empty.solve((),())['plan'],())

    def test_invalid_contracts(self):
        bad=[('p',()),((True,),()),(('',),()),(('p',),'x'),(('p',),(('a',(),(),('z',)),)),
             (('p',),(('a',(),('p',),('p',)),)),(('p',),(('a',(),(),()),('a',(),(),()))),
             (('p',),(['a',(),(),()],)),(('p',),(('a','p',(),()),)),(('p',),((True,(),(),()),))]
        for a,b in bad:
            with self.assertRaises(ValueError):N['STRIPS'](a,b)
        m=N['STRIPS'](('p',),(('a',('p',),(),()),))
        for cap in (True,-1,1.5,'2',[]):
            with self.assertRaises(ValueError):m.solve((),('p',),cap)
        for initial,goal in [('p',()),((),('z',)),((True,),()),((),{ 'p' })]:
            with self.assertRaises(ValueError):m.solve(initial,goal)
        for initial,plan in [((),('a',)),((),('missing',)),((),'a'),((),(True,))]:
            with self.assertRaises(ValueError):m.replay(initial,plan)

    def test_bilingual_contract(self):
        docs=DOCS
        for text in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',text,re.S)[1],CODE.rstrip())
            self.assertEqual(re.search(r'```text\n(.*?)\n```',text,re.S)[1]+'\n',re.search(r'```text\n(.*?)\n```',DOCS[0],re.S)[1]+'\n')
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',text),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(text.count('<details>'),4)
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        self.assertEqual(json.loads(docs[0].split('---',2)[1])['review'],'checked')

if __name__=='__main__':unittest.main()
