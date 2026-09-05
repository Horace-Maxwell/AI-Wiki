"""PDDL text variations and independent per-atom plan execution."""
from pathlib import Path
import contextlib,io,itertools,json,random,re,unittest
ARTICLES=Path(__file__).resolve().parents[1]/'src/content/articles'
DOCS=[(ARTICLES/lang/'pddl.mdx').read_text() for lang in ('en','zh')]
CODE=re.search(r'```python\n(.*?)\n```',DOCS[0],re.S)[1]
EXPECTED_STDOUT=re.search(r'```text\n(.*?)\n```',DOCS[0],re.S)[1]+'\n'
N={'__name__':'article_example'}
exec(CODE,N)



def reference(initial,goal,actions,plan,atoms):
    truth={p:p in initial for p in atoms};history=[tuple(p for p in sorted(atoms) if truth[p])]
    for k,a in enumerate(plan,1):
        pre,add,delete=actions[a];missing=tuple(sorted(p for p in pre if not truth[p]))
        if missing:return dict(status='inapplicable',step=k,missing=missing,history=tuple(history))
        truth={p:(p in add or (truth[p] and p not in delete)) for p in atoms}
        history.append(tuple(p for p in sorted(atoms) if truth[p]))
    missing=tuple(sorted(p for p in goal if not truth[p]))
    return dict(status='goal-not-met' if missing else 'valid',step=len(plan),missing=missing,history=tuple(history))


def conjunction(atoms):return '(and '+' '.join('('+p+')' for p in sorted(atoms))+')'

def domain_text(atoms,actions):
    parts=['(define (domain generated) (:predicates '+' '.join('('+p+')' for p in atoms)+')']
    for a,(pre,add,delete) in actions.items():
        effects='(and '+' '.join('('+p+')' for p in sorted(add))+' '+' '.join('(not ('+p+'))' for p in sorted(delete))+')'
        parts.append(f'(:action {a} :effect {effects} :parameters () :precondition {conjunction(pre)})')
    return ' '.join(parts)+')'

def problem_text(initial,goal):return '(define (problem sample) (:goal '+conjunction(goal)+') (:init '+' '.join('('+p+')' for p in sorted(initial))+') (:domain generated))'


class PDDLChecks(unittest.TestCase):
    def test_generated_text_and_independent_truth_execution(self):
        rng=random.Random(198);atoms=('a','b','c');count=0
        for _ in range(64):
            initial={p for p in atoms if rng.randrange(2)};goal={p for p in atoms if rng.randrange(2)}
            actions={}
            for key in ('first','second'):
                pre={p for p in atoms if rng.randrange(2)};role={p:rng.randrange(3) for p in atoms}
                actions[key]=(pre,{p for p in atoms if role[p]==1},{p for p in atoms if role[p]==2})
            model=N['load'](domain_text(atoms,actions),problem_text(initial,goal))
            self.assertEqual(model['actions'],actions)
            for length in range(4):
                for plan in itertools.product(actions,repeat=length):
                    self.assertEqual(N['validate'](model,plan),reference(initial,goal,actions,plan,atoms));count+=1
        self.assertEqual(count,960)

    def test_comments_case_order_and_duplicates(self):
        model=N['load'](N['DOMAIN'],N['PROBLEM'])
        varied=N['DOMAIN'].upper().replace('(', '; comment\n(')
        self.assertEqual(N['load'](varied,N['PROBLEM'].upper()),model)
        self.assertEqual(N['load'](N['DOMAIN'].replace('(:requirements :strips)',''),N['PROBLEM']),model)
        self.assertEqual(N['load'](N['DOMAIN'],N['PROBLEM'].replace('(:init (open))','(:init (open) (open))')),model)
        self.assertEqual(N['validate'](model,('INSPECT','SEAL')),N['validate'](model,('inspect','seal')))
        self.assertEqual(N['parse']('(a) ; trailing comment'),['a'])
        # Iterative syntax parsing handles deep lists; semantics still rejects them.
        nested=N['parse']('('*1500+'x'+')'*1500)
        for _ in range(1500):
            self.assertIsInstance(nested,list);self.assertEqual(len(nested),1);nested=nested[0]
        self.assertEqual(nested,'x')

    def test_full_example_and_empty_domain(self):
        out=io.StringIO()
        with contextlib.redirect_stdout(out):exec(CODE,{'__name__':'__main__'})
        self.assertEqual(out.getvalue(),EXPECTED_STDOUT)
        empty=N['load']('(define (domain empty))','(define (problem p) (:domain empty) (:init) (:goal (and)))')
        self.assertEqual(N['validate'](empty,()),dict(status='valid',step=0,missing=(),history=((),)))
        model=N['load'](N['DOMAIN'],N['PROBLEM'])
        self.assertEqual(N['validate'](model,('seal','inspect'))['step'],2)
        self.assertEqual(N['validate'](model,('inspect',))['missing'],('sealed',))

    def test_syntax_and_unsupported_constructs(self):
        for text in ('','(',')','() ()','a','(a))','(define)',None):
            with self.assertRaises(ValueError):N['load'](text,N['PROBLEM'])
        bad=[N['DOMAIN'].replace(':strips',':typing'),N['DOMAIN'].replace(':parameters ()',':parameters (?x)'),
             N['DOMAIN'].replace('(open) (checked)','(open ?x) (checked)'),
             N['DOMAIN'].replace(':precondition (open)',':precondition (not (open))'),
             N['DOMAIN'].replace('(checked))','(when (open) (checked)))',1),
             N['DOMAIN'].replace('(sealed) (not (open))','(sealed) (not (sealed))'),
             N['DOMAIN'].replace('(:predicates','(:functions'),
             N['DOMAIN'].replace('(open) (checked)','(open) (open) (checked)'),
             N['DOMAIN'].replace('(:action seal','(:action inspect'),
             N['DOMAIN'].replace(':effect (checked)',':effect (checked) :effect (open)'),
             N['DOMAIN'].replace(':effect (checked)',':effect (undeclared)'),
             N['DOMAIN'].replace('(open) (checked)','(and) (checked)')]
        for text in bad:
            with self.assertRaises(ValueError):N['load'](text,N['PROBLEM'])

    def test_problem_and_plan_errors_are_distinct_from_invalid_plan(self):
        bad=[N['PROBLEM'].replace(':domain parcel',':domain other'),N['PROBLEM'].replace('(:init (open))','(:init (not (open)))'),
             N['PROBLEM'].replace('(:init (open))','(:objects x)'),N['PROBLEM'].replace('(checked) (sealed)','(or (checked) (sealed))'),
             N['PROBLEM'].replace('(checked) (sealed)','(unknown)'),N['PROBLEM'].replace('(:domain parcel)','(:domain parcel) (:domain parcel)')]
        for text in bad:
            with self.assertRaises(ValueError):N['load'](N['DOMAIN'],text)
        model=N['load'](N['DOMAIN'],N['PROBLEM'])
        for plan in ('inspect',[None],['?x'],['seal','inspect','unknown']):
            with self.assertRaises(ValueError):N['validate'](model,plan)
        self.assertEqual(N['validate'](model,('seal','inspect'))['status'],'inapplicable')
        # One rejected sequence is not a proof that the problem has no plan.
        self.assertEqual(N['validate'](model,('inspect','seal'))['status'],'valid')

    def test_bilingual_contract(self):
        docs=DOCS
        for s in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',s,re.S)[1],CODE.rstrip())
            self.assertEqual(re.search(r'```text\n(.*?)\n```',s,re.S)[1]+'\n',EXPECTED_STDOUT)
            self.assertEqual(re.findall(r'<h2 id="(.*?)">',s),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(s.count('<details>'),4)
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))

if __name__=='__main__':unittest.main()
