"""Original finite-model semantics for inspecting NLI labels and shortcuts.

Inputs are explicit logical forms, not parsed unrestricted natural language.
The finite domain is fixed and nonempty. Dataset annotator assumptions may differ.
"""
import itertools
import json
import re


def setup(domain=('Ada','Bo'),predicates=None):
    if isinstance(domain,str):raise ValueError('Domain must be a sequence of names')
    domain=tuple(domain);predicates={'dog':1,'animal':1,'follows':2} if predicates is None else dict(predicates)
    if not 1<=len(domain)<=3 or len(set(domain))!=len(domain) or any(not isinstance(x,str) or not re.fullmatch('[A-Za-z]+',x) for x in domain):raise ValueError('Use1..3 unique named entities')
    if not 1<=len(predicates)<=4 or any(not isinstance(k,str) or not re.fullmatch('[a-z]+',k) or isinstance(v,bool) or not isinstance(v,int) or v not in (1,2) for k,v in predicates.items()):raise ValueError('Use1..4 unary/binary predicates')
    atoms=[(name,*args) for name,arity in predicates.items() for args in itertools.product(domain,repeat=arity)]
    if len(atoms)>12:raise ValueError('At most12 grounded atoms for exhaustive semantics')
    return domain,predicates,{atom:i for i,atom in enumerate(atoms)}


def validate(form,domain,predicates):
    count=0;quantifiers=0
    def visit(node,bound,depth):
        nonlocal count,quantifiers
        count+=1
        if count>128 or depth>12 or not isinstance(node,(list,tuple)) or not node:raise ValueError('Logical form is malformed or too large')
        op=node[0]
        if op=='atom':
            if len(node)<3 or not isinstance(node[1],str) or node[1] not in predicates or len(node)!=predicates[node[1]]+2:raise ValueError('Invalid atom')
            for arg in node[2:]:
                if not isinstance(arg,str) or (arg not in domain and not (arg.startswith('$') and arg[1:] in bound)):raise ValueError('Unknown entity or unbound variable')
        elif op=='not':
            if len(node)!=2:raise ValueError('not takes one formula')
            visit(node[1],bound,depth+1)
        elif op in ('and','or','implies'):
            if len(node)!=3:raise ValueError('Binary connective takes two formulas')
            visit(node[1],bound,depth+1);visit(node[2],bound,depth+1)
        elif op in ('all','exists'):
            quantifiers+=1
            if quantifiers>2 or len(node)!=3 or node[1] not in ('x','y') or node[1] in bound:raise ValueError('At most two non-shadowed x/y quantifiers')
            visit(node[2],bound|{node[1]},depth+1)
        else:raise ValueError('Unknown connective')
    visit(form,set(),0)


def evaluate(form,world,domain,indices,env=None):
    env={} if env is None else env;op=form[0]
    if op=='atom':
        args=tuple(env[x[1:]] if x.startswith('$') else x for x in form[2:])
        return bool(world & (1<<indices[(form[1],*args)]))
    if op=='not':return not evaluate(form[1],world,domain,indices,env)
    if op=='and':return evaluate(form[1],world,domain,indices,env) and evaluate(form[2],world,domain,indices,env)
    if op=='or':return evaluate(form[1],world,domain,indices,env) or evaluate(form[2],world,domain,indices,env)
    if op=='implies':return not evaluate(form[1],world,domain,indices,env) or evaluate(form[2],world,domain,indices,env)
    values=[evaluate(form[2],world,domain,indices,{**env,form[1]:x}) for x in domain]
    return all(values) if op=='all' else any(values)


def infer(premises,hypothesis,domain=('Ada','Bo'),predicates=None):
    domain,predicates,indices=setup(domain,predicates);premises=list(premises)
    if len(premises)>8:raise ValueError('At most8 premise formulas')
    for form in premises+[hypothesis]:validate(form,domain,predicates)
    supports=[];refutes=[]
    for world in range(1<<len(indices)):
        if all(evaluate(p,world,domain,indices) for p in premises):
            (supports if evaluate(hypothesis,world,domain,indices) else refutes).append(world)
    label='inconsistent' if not supports and not refutes else 'entailment' if not refutes else 'contradiction' if not supports else 'neutral'
    return dict(label=label,total_worlds=1<<len(indices),premise_worlds=len(supports)+len(refutes),
        supporting_worlds=len(supports),refuting_worlds=len(refutes),
        support_witness=supports[0] if supports else None,refutation_witness=refutes[0] if refutes else None)


def overlap_shortcut(premise,hypothesis):
    """Deliberately fallible lexical-subset rule, not an NLI semantic parser."""
    words=lambda s:set(re.findall('[a-z]+',s.lower()))
    return 'entailment' if words(hypothesis)<=words(premise) else 'neutral'


def demo():
    dog=('atom','dog','Ada');animal=('atom','animal','Ada')
    rule=('all','x',('implies',('atom','dog','$x'),('atom','animal','$x')))
    cases=[('rule_and_fact',[rule,dog],animal),('converse',[rule,animal],dog),
        ('explicit_negation',[dog],('not',dog)),('role_reversal',[('atom','follows','Ada','Bo')],('atom','follows','Bo','Ada')),
        ('no_existential_import',[rule],('exists','x',('atom','dog','$x'))),
        ('inconsistent_premise',[dog,('not',dog)],animal)]
    results={name:infer(p,h) for name,p,h in cases}
    return dict(domain=['Ada','Bo'],cases=results,
        role_reversal_text=dict(premise='Ada follows Bo',hypothesis='Bo follows Ada',shortcut=overlap_shortcut('Ada follows Bo','Bo follows Ada')),
        conditions='Explicit finite logical forms; no automatic language parsing, real corpus accuracy or universal-domain proof')


if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
