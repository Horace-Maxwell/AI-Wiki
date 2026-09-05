"""Independent linear-extension frame semantics and complete-word script semantics."""
from pathlib import Path
from itertools import permutations,product
import contextlib,io,copy,random,re,unittest


def code_text():
    p=Path(__file__).resolve().parents[1]/'src/content/articles/en/frames-scripts.mdx'
    return re.search(r'```python\n([\s\S]*?)```',p.read_text())[1]


def example():
    ns={'__name__':'check'}
    with contextlib.redirect_stdout(io.StringIO()):exec(code_text(),ns)
    return ns


def all_orders(frames,target):
    # Enumerate ancestor-before-descendant linear extensions; no recursive ancestry or winner filter.
    names=list(frames);index={v:i for i,v in enumerate(names)}
    reachable=[[False]*len(names) for _ in names]
    for child,(parents,_) in frames.items():
        for parent in parents:reachable[index[child]][index[parent]]=True
    for k in range(len(names)):
        for i in range(len(names)):
            for j in range(len(names)):
                reachable[i][j] |= reachable[i][k] and reachable[k][j]
    assert not any(reachable[i][i] for i in range(len(names)))
    lineage=[v for v in names if v==target or reachable[index[target]][index[v]]]
    return [order for order in permutations(lineage)
            if all(order.index(parent)<order.index(child)
                   for child in lineage for parent in frames[child][0])]


def frame_reference(frames,target,slots,observed,orders=None):
    orders=all_orders(frames,target) if orders is None else orders
    result={}
    for slot in slots:
        final=set()
        for order in orders:
            defined=[name for name in order if slot in frames[name][1]]
            if defined:final.add(defined[-1])
        candidates=tuple(sorted((name,frames[name][1][slot]) for name in final))
        values={v for _,v in candidates}
        if slot in observed:status,value='observed',observed[slot]
        elif len(values)==1:status,value='default',next(iter(values))
        else:status,value=('conflict' if values else 'missing'),None
        result[slot]=dict(status=status,value=value,candidates=candidates)
    return result


def language(steps,bindings):
    words={()}
    for name,role,optional in steps:
        extended={word+((name,bindings[role]),) for word in words}
        words=(words|extended) if optional else extended
    return words


def script_reference(steps,bindings,events,closed):
    words=language(steps,bindings);events=tuple(events)
    prefix=lambda seq:any(word[:len(seq)]==seq for word in words if len(word)>=len(seq))
    invalid=next((i for i in range(len(events)) if not prefix(events[:i+1])),None)
    consumed=len(events) if invalid is None else invalid
    accepted=events[:consumed];labels=tuple(e[0] for e in accepted)
    indexes={name:i for i,(name,_,_) in enumerate(steps)}
    cursor=0 if not accepted else indexes[accepted[-1][0]]+1
    skipped=tuple(name for i,(name,_,optional) in enumerate(steps) if i<cursor and name not in labels)
    next_ids={word[len(accepted)][0] for word in words if len(word)>len(accepted) and word[:len(accepted)]==accepted}
    upcoming=tuple(sorted(next_ids,key=indexes.get))
    remaining=tuple(name for name,_,optional in steps if not optional and name not in labels)
    if invalid is not None:
        name,actor=events[invalid]
        if name not in indexes:reason='unknown-event'
        elif indexes[name]<cursor:reason='out-of-order'
        elif any(not optional and cursor<=i<indexes[name] for i,(_,_,optional) in enumerate(steps)):reason='missing-required'
        else:reason='role-mismatch'
        status,at,checked='anomaly',invalid,invalid+1
    elif events in words:status,reason,at,checked='complete','accepted',None,len(events)
    else:status,reason,at,checked=('incomplete' if closed else 'prefix'),'unfinished',len(events),len(events)
    return dict(status=status,reason=reason,at=at,consumed=consumed,checked=checked,
                matched=labels,skipped=skipped,next=upcoming,remaining=remaining)


class FramesScriptsChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.ns=example()

    def test_all_four_frame_dags_against_linear_extensions(self):
        names=('a','b','c','d');edges=[(i,j) for i in range(4) for j in range(i)]
        runs=0
        for mask in range(64):
            graph={name:(tuple(names[j] for bit,(i,j) in enumerate(edges) if i==k and mask>>bit&1),{}) for k,name in enumerate(names)}
            orders={target:all_orders(graph,target) for target in names}
            for values in product((None,'red','blue'),repeat=4):
                frames={name:(graph[name][0],{} if value is None else {'color':value}) for name,value in zip(names,values)}
                for target in names:
                    for observed in ({},{'color':'green'}):
                        expected=frame_reference(frames,target,('color',),observed,orders[target])
                        self.assertEqual(self.ns['instantiate'](frames,target,('color',),observed),expected);runs+=1
        self.assertEqual(runs,41472)

    def test_main_observation_conflicts_and_non_shortest_specificity(self):
        n=self.ns;f=n['FRAMES'];slots=n['SLOTS']
        before=copy.deepcopy(f);a=n['instantiate'](f,'CameraLoan',slots,{'borrower':'Lin'})
        self.assertEqual(a,frame_reference(f,'CameraLoan',slots,{'borrower':'Lin'}))
        self.assertEqual(a['pickup'],dict(status='conflict',value=None,candidates=(('Indoor','desk'),('Mobile','cart'))))
        self.assertEqual(a['duration']['candidates'],(('Mobile','two-hours'),))
        b=n['instantiate'](f,'CameraLoan',slots,{'borrower':'Lin','pickup':'locker'})
        self.assertEqual(b['pickup']['status'],'observed');self.assertEqual(b['pickup']['value'],'locker')
        self.assertEqual(b['pickup']['candidates'],a['pickup']['candidates']);self.assertEqual(f,before)
        b['case']['value']='changed locally';self.assertEqual(a['case']['value'],'hard-shell')
        distant={'General':((),{'x':'blue'}),'Specific':(('General',),{'x':'red'}),
                 'Bridge':(('Specific',),{}),'Target':(('General','Bridge'),{})}
        self.assertEqual(n['instantiate'](distant,'Target',('x',),{})['x']['candidates'],(('Specific','red'),))
        agreement={'a':((),{'x':'same'}),'b':((),{'x':'same'}),'c':(('a','b'),{})}
        self.assertEqual(n['instantiate'](agreement,'c',('x',),{})['x'],dict(status='default',value='same',candidates=(('a','same'),('b','same'))))

    def test_frame_order_renaming_missing_and_validation(self):
        n=self.ns;f=n['FRAMES'];a=n['instantiate'](f,'CameraLoan',n['SLOTS'],{})
        reverse={name:(tuple(reversed(parents)),dict(reversed(list(defaults.items())))) for name,(parents,defaults) in reversed(list(f.items()))}
        self.assertEqual(n['instantiate'](reverse,'CameraLoan',n['SLOTS'],{}),a)
        self.assertEqual(a['borrower']['status'],'missing')
        rename={'Loan':'祖先', 'Indoor':'z:indoor', 'Mobile':'a:mobile', 'CameraLoan':'target'}
        renamed={rename[name]:(tuple(rename[p] for p in parents),dict(defaults)) for name,(parents,defaults) in f.items()}
        got=n['instantiate'](renamed,rename['CameraLoan'],n['SLOTS'],{})
        for slot,entry in a.items():
            expected=dict(entry,candidates=tuple(sorted((rename[name],value) for name,value in entry['candidates'])))
            self.assertEqual(got[slot],expected)
        self.assertEqual(n['instantiate']({'a':((),{})},'a',(),{}),{})
        bad=[({},'x',(),{}),({'a':(('missing',),{})},'a',(),{}),
             ({'a':(('b',),{}),'b':(('a',),{})},'a',(),{}),
             ({'a':((),{}),'unused':(('unused',),{})},'a',('x',),{'x':'v'}),
             ({'a':(('b','b'),{}),'b':((),{})},'a',(),{}),
             ({'a':((),{'x':'v'})},'a',(),{}),({'a':((),{})},'a',(),{'x':'v'}),
             ({'a':((),{'x':False})},'a',('x',),{}),({'a':((),{})},'a',('x',),{'x':None}),
             ({True:((),{})},True,(),{}),({'a':((),{})},'a',('x','x'),{}),
             ({'a':(set(),{})},'a',(),{}),({'a':((),[])},'a',(),{})]
        for args in bad:
            with self.assertRaises(ValueError):n['instantiate'](*args)

    def test_all_short_scripts_against_enumerated_words(self):
        n=self.ns;runs=0;bindings={'a':'Ada','b':'Bo'}
        for size in range(4):
            for optional in product((False,True),repeat=size):
                steps=tuple((str(i),'a' if i%2==0 else 'b',optional[i]) for i in range(size))
                alphabet=[(str(i),actor) for i in range(size) for actor in ('Ada','Bo')]+[('unknown','Ada')]
                for length in range(size+2):
                    for events in product(alphabet,repeat=length):
                        for closed in (False,True):
                            self.assertEqual(n['check_script'](steps,bindings,events,closed),script_reference(steps,bindings,events,closed));runs+=1
        self.assertEqual(runs,46120)

    def test_main_prefix_complete_optional_and_anomalies(self):
        n=self.ns;steps,bindings,events=n['STEPS'],n['BINDINGS'],n['EVENTS']
        r=n['check_script'](steps,bindings,events,True)
        self.assertEqual((r['status'],r['consumed'],r['checked'],r['skipped']),('complete',5,5,('demo',)))
        r=n['check_script'](steps,bindings,events[:2]);self.assertEqual(r['next'],('demo','use'))
        self.assertEqual(r['remaining'],('use','return','inspect'));self.assertEqual(r['status'],'prefix')
        self.assertEqual(n['check_script'](steps,bindings,events[:2],True)['status'],'incomplete')
        wrong=events[:2]+(('return','Lin'),);r=n['check_script'](steps,bindings,wrong)
        self.assertEqual((r['reason'],r['at'],r['consumed'],r['checked']),('missing-required',2,2,3))
        examples=[(events[:1]+(('handover','Lin'),),'role-mismatch'),
                  (events+(('demo','Noor'),),'out-of-order'),(events[:2]+(('damage','Lin'),),'unknown-event')]
        for log,reason in examples:self.assertEqual(n['check_script'](steps,bindings,log)['reason'],reason)
        all_steps=events[:2]+(('demo','Noor'),)+events[2:]
        self.assertEqual(n['check_script'](steps,bindings,all_steps)['skipped'],())
        # Accepted is a language property: trailing optional events may still follow.
        tail=(('required','a',False),('photo','a',True))
        r=n['check_script'](tail,{'a':'Ada'},(('required','Ada'),))
        self.assertEqual((r['status'],r['next']),('complete',('photo',)))

    def test_random_scripts_actor_identity_and_input_preservation(self):
        rng=random.Random(190674);n=self.ns
        for _ in range(250):
            size=rng.randrange(7);bindings={'a':'Ada','b':rng.choice(('Ada','Bo'))}
            steps=[(str(i),rng.choice(('a','b')),bool(rng.randrange(2))) for i in range(size)]
            alphabet=[(str(i),actor) for i in range(size) for actor in ('Ada','Bo')]+[('other','Ada')]
            events=[rng.choice(alphabet) for _ in range(rng.randrange(9))];before=copy.deepcopy((steps,bindings,events))
            for closed in (False,True):
                self.assertEqual(n['check_script'](steps,bindings,events,closed),script_reference(steps,bindings,events,closed))
            self.assertEqual((steps,bindings,events),before)

    def test_script_validation_even_after_earlier_anomaly(self):
        n=self.ns
        bad=[((),{},(),1),((('x','a',1),),{'a':'Ada'},(),False),
             ((('x','a',False),('x','a',True)),{'a':'Ada'},(),False),
             ((('x','a',False),),{},(),False),((),{},(('x',True),),False),
             ((),{},(('unexpected','Ada'),('later',)),False),(set(),{},(),False),
             ((),{'a':''},(),False),((),{},(('','Ada'),),False)]
        for args in bad:
            with self.assertRaises(ValueError):n['check_script'](*args)

    def test_bilingual_contract(self):
        paths=[Path(__file__).resolve().parents[1]/f'src/content/articles/{loc}/frames-scripts.mdx' for loc in ('en','zh')]
        texts=[x.read_text() for x in paths]
        for pattern in (r'```python\n([\s\S]*?)```',r'\$\$([\s\S]*?)\$\$'):
            self.assertEqual(*[re.findall(pattern,t) for t in texts])
        for text in texts:
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',text),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(len(re.findall(r'<strong>(?:Answer:|答案：)</strong>',text)),4)


if __name__=='__main__':unittest.main()
