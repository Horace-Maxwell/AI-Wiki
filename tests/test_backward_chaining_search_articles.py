"""Truth-functional entailment and independent proof audits for goal-directed rules."""
import contextlib
import copy
import io
from itertools import product,permutations
from pathlib import Path
import random
import re
import unittest


def code_text():
    p=Path(__file__).resolve().parents[1]/'src/content/articles/en/backward-chaining.mdx'
    return re.search(r'```python\n([\s\S]*?)```',p.read_text())[1]


def example(code=None):
    ns={}
    with contextlib.redirect_stdout(io.StringIO()):exec(code_text() if code is None else code,ns)
    return ns


def truth_models(facts,rules,query):
    atoms=sorted({query,*facts,*[p for body,h in rules for p in (*body,h)]})
    models=[]
    for bits in product((False,True),repeat=len(atoms)):
        v=dict(zip(atoms,bits))
        if all(v[p] for p in facts) and all(v[h] or not all(v[p] for p in body) for body,h in rules):models.append(v)
    return models


def check_proof(facts,rules,goal,node,ancestors=()):
    # Check the certificate against raw source rules, not the solver's index/trace.
    if type(node) is not tuple or len(node)<2 or node[1]!=goal:return False
    if goal in ancestors:return False
    if node[0]=='fact':return len(node)==2 and goal in facts
    if node[0]!='rule' or len(node)!=4:return False
    rid,children=node[2:]
    if type(rid) is not int or not 0<=rid<len(rules) or type(children) is not tuple:return False
    body,head=rules[rid]
    expected=sorted(set(body),key=body.index)
    return (head==goal and len(children)==len(expected)
            and all(check_proof(facts,rules,p,c,ancestors+(goal,)) for p,c in zip(expected,children)))


def audit(test,facts,rules,query,result,cap):
    models=truth_models(facts,rules,query);entailed=all(v[query] for v in models)
    test.assertTrue(models)  # Positive definite clauses always have the all-true model.
    if result['status']=='ENTAILED':
        test.assertTrue(entailed);test.assertEqual(result['stop'],'proof')
        test.assertTrue(check_proof(facts,rules,query,result['proof']))
    elif result['status']=='NOT_ENTAILED':
        test.assertFalse(entailed);test.assertIsNone(result['proof']);test.assertEqual(result['stop'],'exhausted')
    else:
        test.assertEqual(result['status'],'UNKNOWN');test.assertIsNone(result['proof'])
        test.assertEqual(result['stop'],'budget');test.assertIsNotNone(cap)
        test.assertEqual(result['rule_attempts'],cap)
    if cap is None:test.assertNotEqual(result['status'],'UNKNOWN')
    else:test.assertLessEqual(result['rule_attempts'],cap)
    for event,counter in [('enter','goals'),('try','rule_attempts'),('fact','fact_hits'),('cycle','cycle_cuts'),('reject','failed_rules')]:
        test.assertEqual(sum(e[0]==event for e in result['events']),result[counter])
    stack=[]
    for e in result['events']:
        tag=e[0]
        if tag=='enter':
            _,p,ancestors=e
            test.assertEqual(ancestors,tuple(f['goal'] for f in stack))
            if stack:
                parent=stack[-1];test.assertIsNotNone(parent['rule'])
                body,_=rules[parent['rule']]
                normalized=sorted(set(body),key=body.index)
                test.assertEqual(p,normalized[parent['child']]);parent['child']+=1
            stack.append(dict(goal=p,rule=None,child=0,ancestors=ancestors,tries=[],last_child=None))
        elif tag=='return':
            _,p,status=e;f=stack.pop();test.assertEqual(p,f['goal'])
            if stack:stack[-1]['last_child']=status
        else:
            f=stack[-1];test.assertEqual(e[1],f['goal'])
            if tag=='fact':test.assertIn(f['goal'],facts)
            elif tag=='cycle':test.assertIn(f['goal'],f['ancestors'])
            elif tag=='try':
                rid=e[2];test.assertEqual(rules[rid][1],f['goal'])
                available=[i for i,(_,h) in enumerate(rules) if h==f['goal']]
                test.assertEqual(rid,available[len(f['tries'])]);f['tries'].append(rid)
                f.update(rule=rid,child=0,last_child=None)
            elif tag=='reject':test.assertEqual((e[2],f['last_child']),(f['rule'],'failed'))
            elif tag=='rule':
                test.assertEqual(e[2],f['rule']);body,_=rules[e[2]]
                test.assertEqual(f['child'],len(set(body)))
            else:test.fail(tag)
    test.assertFalse(stack)


class BackwardChainingChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.ns=example()

    def test_context_sensitive_failure_and_auditable_main_proof(self):
        n=self.ns;facts,rules=n['FACTS'],n['RULES']
        r=n['backward_chain'](facts,rules,'entry',trace=True);audit(self,facts,rules,'entry',r,None)
        self.assertEqual(tuple(r[k] for k in ('goals','rule_attempts','fact_hits','cycle_cuts','failed_rules')),(9,7,2,2,3))
        self.assertEqual(n['proof_size'](r['proof']),6)
        self.assertIn(('enter','cleared',('entry','approved')),r['events'])
        self.assertIn(('enter','cleared',('entry',)),r['events'])
        self.assertIn(('return','cleared','failed'),r['events'])
        self.assertIn(('return','cleared','proved'),r['events'])
        for order in permutations(rules):
            rr=n['backward_chain'](facts,order,'entry',trace=True)
            audit(self,facts,order,'entry',rr,None)

    def test_all_two_atom_programs_and_budgets(self):
        n=self.ns;atoms=('a','b');bodies=[(),('a',),('b',),('a','b')]
        pool=tuple((body,head) for body in bodies for head in atoms);runs=0
        for mask in range(256):
            rules=tuple(r for i,r in enumerate(pool) if mask&(1<<i))
            for bits in product((False,True),repeat=2):
                facts=tuple(p for p,yes in zip(atoms,bits) if yes)
                for query in (*atoms,'unmentioned'):
                    for cap in (0,1,2,5,None):
                        r=n['backward_chain'](facts,rules,query,cap,True)
                        audit(self,facts,rules,query,r,cap);runs+=1
        self.assertEqual(runs,15360)

    def test_random_raw_programs_and_input_preservation(self):
        rng=random.Random(26090644);n=self.ns
        for _ in range(450):
            atoms=tuple('p'+str(i) for i in range(rng.randrange(1,7)))
            facts=[rng.choice(atoms) for _ in range(rng.randrange(0,5))]
            rules=[([rng.choice(atoms) for _ in range(rng.randrange(0,5))],rng.choice(atoms)) for _ in range(rng.randrange(0,13))]
            original=copy.deepcopy((facts,rules));query=rng.choice(atoms+('unmentioned',))
            for cap in (0,1,3,7,None):
                r=n['backward_chain'](facts,rules,query,cap,True);audit(self,facts,rules,query,r,cap)
            self.assertEqual((facts,rules),original)
            reverse=[(list(reversed(body)),head) for body,head in reversed(rules)]
            r=n['backward_chain'](facts,reverse,query,trace=True);audit(self,facts,reverse,query,r,None)

    def test_budget_exact_finish_facts_empty_body_and_seedless_cycles(self):
        n=self.ns
        for cap in range(9):
            r=n['backward_chain'](n['FACTS'],n['RULES'],'entry',cap,True)
            self.assertEqual(r['status'],'UNKNOWN' if cap<7 else 'ENTAILED')
            self.assertEqual(r['rule_attempts'],min(cap,7));audit(self,n['FACTS'],n['RULES'],'entry',r,cap)
        fixtures=[(('a',),(),0,'ENTAILED'),((),(),0,'NOT_ENTAILED'),((),(((), 'a'),),0,'UNKNOWN'),
                  ((),(((), 'a'),),1,'ENTAILED'),((),((('a',),'a'),),1,'NOT_ENTAILED'),
                  ((),((('b',),'a'),(('a',),'b')),2,'NOT_ENTAILED'),
                  ((),((('a',),'a'),((),'a')),1,'UNKNOWN'),((),((('a',),'a'),((),'a')),2,'ENTAILED')]
        for facts,rules,cap,expected in fixtures:
            r=n['backward_chain'](facts,rules,'a',cap,True)
            self.assertEqual(r['status'],expected);audit(self,facts,rules,'a',r,cap)

    def test_later_and_failure_backtracks_to_another_or_rule(self):
        facts=('a',);rules=((('a','missing'),'q'),(('a',),'q'))
        r=self.ns['backward_chain'](facts,rules,'q',trace=True);audit(self,facts,rules,'q',r,None)
        self.assertEqual((r['status'],r['goals'],r['rule_attempts'],r['fact_hits'],r['failed_rules']),('ENTAILED',4,2,2,1))
        repeated=((('a','a'),'q'),)
        r=self.ns['backward_chain'](facts,repeated,'q',trace=True);audit(self,facts,repeated,'q',r,None)
        self.assertEqual((r['goals'],len(r['proof'][3])),(2,1))

    def test_global_negative_cache_is_an_actual_wrong_variant(self):
        code=code_text().replace('    stats = dict(goals=0', '    failed = set()\n    stats = dict(goals=0')
        code=code.replace("        if goal in ancestors:","        if goal in failed:\n            return finish('failed')\n        if goal in ancestors:")
        code=code.replace("        return finish('failed')\n\n    status, proof", "        failed.add(goal)\n        return finish('failed')\n\n    status, proof")
        self.assertNotEqual(code,code_text());bad=example(code)
        result=bad['backward_chain'](self.ns['FACTS'],self.ns['RULES'],'entry')
        self.assertEqual(result['status'],'NOT_ENTAILED')
        self.assertTrue(all(m['entry'] for m in truth_models(self.ns['FACTS'],self.ns['RULES'],'entry')))

    def test_bad_proof_and_bad_inputs(self):
        n=self.ns
        self.assertFalse(check_proof(n['FACTS'],n['RULES'],'entry',('fact','entry')))
        self.assertFalse(check_proof(n['FACTS'],n['RULES'],'entry',('rule','entry',0,())))
        self.assertFalse(check_proof(n['FACTS'],n['RULES'],'entry',('rule','entry',True,())))
        bad=[(set(),(),'q'),((),set(),'q'),((),((('a',),'q','x'),),'q'),((),((set(),'q'),),'q'),
             (('',),(),'q'),((True,),(),'q'),((),((('a',),False),),'q'),((),(),False)]
        for facts,rules,query in bad:
            with self.assertRaises(ValueError):n['backward_chain'](facts,rules,query)
        for kwargs in [dict(max_rules=-1),dict(max_rules=True),dict(max_rules=1.5),dict(trace=1)]:
            with self.assertRaises(ValueError):n['backward_chain']((),(),'q',**kwargs)
        self.assertEqual(n['backward_chain']((),(),'q')['events'],())

    def test_bilingual_contract(self):
        paths=[Path(__file__).resolve().parents[1]/f'src/content/articles/{loc}/backward-chaining.mdx' for loc in ('en','zh')]
        texts=[x.read_text() for x in paths]
        for pattern in (r'```python\n([\s\S]*?)```',r'\$\$([\s\S]*?)\$\$'):
            self.assertEqual(*[re.findall(pattern,t) for t in texts])
        for t in texts:self.assertEqual(re.findall(r'<h2 id="([^"]+)"',t),['intuition','theory','implementation','limitations','exercises','research'])
        self.assertEqual(texts[0].count('<strong>Answer:</strong>'),4)
        self.assertEqual(texts[1].count('<strong>答案：</strong>'),4)


if __name__=='__main__':unittest.main()
