"""Original bounded grammar, typed executor and denotation-supervised parser.

English toy queries use a supplied lexicon. No neural encoder, SQL service or
reproduction of DCS/SEQ2TREE. Optional constant programs expose spurious fits.
"""
import json
import re
import numpy as np

FIELDS=('color','shape','size','weight')
LEXICON={'red':[('color','red')],'blue':[('color','blue')],'pale':[('color','pale')],
         'light':[('weight','light'),('color','pale')],'heavy':[('weight','heavy')],
         'round':[('shape','circle')],'square':[('shape','square')],
         'small':[('size','small')],'large':[('size','large')]}
FEATURES=('color:pale','weight:light','literal','other','and','or','not')


def programs(query,constants=False):
    if not isinstance(query,str) or len(query)>500 or not re.fullmatch(r'[A-Za-z ()]+\??',query):raise ValueError('Use the declared English query grammar')
    words=re.findall(r'[a-z]+|[()]',query.lower())
    if len(words)>40:raise ValueError('Query token cap exceeded')
    if words[:2]==['how','many']:kind='count';words=words[2:]
    elif words[:1]==['which']:kind='select';words=words[1:]
    elif words[:2]==['are','any']:kind='exists';words=words[2:]
    else:raise ValueError('Unknown question form')
    if not words or words[-1]!='objects':raise ValueError('Queries must end in objects')
    words=words[:-1];position=0
    def combine(op,left,right):
        result=[(op,a,b) for a in left for b in right]
        if len(result)>64:raise ValueError('Ambiguity cap exceeded')
        return result
    def atom(depth):
        nonlocal position
        if depth>12 or position>=len(words):raise ValueError('Incomplete or excessively nested expression')
        word=words[position];position+=1
        if word=='not':return [('not',x) for x in atom(depth+1)]
        if word=='(':
            result=expression(depth+1)
            if position>=len(words) or words[position]!=')':raise ValueError('Unclosed parenthesis')
            position+=1;return result
        if word not in LEXICON:raise ValueError('Unknown adjective')
        return [('eq',field,value) for field,value in LEXICON[word]]
    def term(depth):
        nonlocal position
        left=atom(depth)
        while position<len(words) and words[position]=='and':
            position+=1;left=combine('and',left,atom(depth))
        return left
    def expression(depth):
        nonlocal position
        left=term(depth)
        while position<len(words) and words[position]=='or':
            position+=1;left=combine('or',left,term(depth))
        return left
    forms=expression(0)
    if position!=len(words):raise ValueError('Unexpected trailing tokens')
    result=[(kind,p) for p in forms]
    if constants:
        if kind!='count':raise ValueError('Spurious integer constants are only defined for count questions')
        result.append(('literal',2))
    return result


def world(rows):
    rows=[dict(r) for r in rows]
    if not 1<=len(rows)<=32:raise ValueError('Use 1..32 invented objects')
    if any(set(r)!=set(FIELDS)|{'id'} or any(not isinstance(v,str) or not v or len(v)>40 for v in r.values()) for r in rows):raise ValueError('Complete short string-valued records required')
    if len({r['id'] for r in rows})!=len(rows):raise ValueError('Object IDs must be unique')
    return rows


def result_type(p,depth=0):
    if not isinstance(p,tuple) or not p or depth>20:raise ValueError('Invalid bounded logical form')
    op=p[0]
    if op=='eq' and len(p)==3 and p[1] in FIELDS and isinstance(p[2],str):return 'set'
    if op=='literal' and len(p)==2 and type(p[1]) is int and 0<=p[1]<=32:return 'int'
    if op in ('not','select','count','exists') and len(p)==2 and result_type(p[1],depth+1)=='set':
        return {'not':'set','select':'set','count':'int','exists':'bool'}[op]
    if op in ('and','or') and len(p)==3 and result_type(p[1],depth+1)==result_type(p[2],depth+1)=='set':return 'set'
    raise ValueError('Ill-typed or unsupported logical form')


def execute(p,rows):
    rows=world(rows);result_type(p);universe=frozenset(r['id'] for r in rows)
    def visit(p):
        op=p[0]
        if op=='eq':return frozenset(r['id'] for r in rows if r[p[1]]==p[2])
        if op=='literal':return p[1]
        if op=='not':return universe-visit(p[1])
        if op=='and':return visit(p[1])&visit(p[2])
        if op=='or':return visit(p[1])|visit(p[2])
        if op=='select':return visit(p[1])
        if op=='count':return len(visit(p[1]))
        return bool(visit(p[1]))
    return visit(p)


def features(forms):
    def visit(p,x):
        if p[0]=='eq':key=p[1]+':'+p[2];x[FEATURES.index(key) if key in FEATURES else 3]+=1
        elif p[0]=='literal':x[2]+=1
        else:
            if p[0] in FEATURES:x[FEATURES.index(p[0])]+=1
            for child in p[1:]:visit(child,x)
    rows=[]
    for p in forms:
        result_type(p);x=np.zeros(len(FEATURES));visit(p,x);rows.append(x)
    if not 1<=len(rows)<=65:raise ValueError('Use a bounded nonempty candidate list')
    return np.array(rows)


def distribution(theta,forms):
    theta=np.asarray(theta,float)
    if theta.shape!=(len(FEATURES),) or not np.isfinite(theta).all() or (np.abs(theta)>100).any():raise ValueError('Bounded feature weights required')
    x=features(forms);scores=x@theta;shift=scores.max();weights=np.exp(scores-shift);z=weights.sum()
    return dict(features=x,probabilities=weights/z,log_partition=float(shift+np.log(z)),scores=scores)


def equal(a,b):return type(a) is type(b) and a==b


def loss_grad(theta,forms,rows,answer):
    d=distribution(theta,forms);mask=np.array([equal(execute(p,rows),answer) for p in forms])
    if not mask.any():raise ValueError('The candidate set contains no correct typed denotation')
    selected=d['scores'][mask];maximum=selected.max();w=np.exp(selected-maximum);posterior=w/w.sum()
    gradient=d['probabilities']@d['features']-posterior@d['features'][mask]
    return dict(loss=float(d['log_partition']-maximum-np.log(w.sum())),gradient=gradient,correct_candidates=np.flatnonzero(mask).tolist())


def predict(theta,forms,rows):
    d=distribution(theta,forms);index=int(np.argmax(d['scores']));groups={}
    for p,prob in zip(forms,d['probabilities']):
        value=execute(p,rows);key=(type(value).__name__,tuple(sorted(value)) if isinstance(value,frozenset) else value)
        groups[key]=groups.get(key,0.)+float(prob)
    answers=[dict(type=key[0],answer=list(key[1]) if key[0]=='frozenset' else key[1],probability=value) for key,value in groups.items()]
    best=max(answers,key=lambda x:x['probability'])
    value=execute(forms[index],rows)
    return dict(best_program=forms[index],program_answer=sorted(value) if isinstance(value,frozenset) else value,
                marginal_answer=best['answer'],answer_distribution=answers,probabilities=d['probabilities'].tolist())


def demo():
    a=world([dict(id='a',color='pale',shape='circle',size='small',weight='light'),
             dict(id='b',color='pale',shape='square',size='large',weight='light'),
             dict(id='c',color='red',shape='circle',size='large',weight='heavy')])
    b=[dict(x) for x in a];b[1]['weight']='heavy'
    forms=programs('how many light objects?',constants=True);initial=np.array([1.,0.,2.,0.,0.,0.,0.])
    before=loss_grad(initial,forms,a,2);theta=initial.copy();curve=[]
    for step in range(101):
        first=loss_grad(theta,forms,a,2);second=loss_grad(theta,forms,b,1)
        curve.append((first['loss']+second['loss'])/2)
        if step<100:theta-=.4*(first['gradient']+second['gradient'])/2
    marginal=np.zeros(7);marginal[1]=np.log(1.5)
    return dict(query='how many light objects?',forms=forms,world_a=a,world_b=b,
                initial_weights=initial.tolist(),initial_training_loss=before['loss'],initial_training_gradient=before['gradient'].tolist(),
                initial_on_a=predict(initial,forms,a),initial_on_b=predict(initial,forms,b),
                training_loss=curve,trained_weights=theta.tolist(),trained_on_b=predict(theta,forms,b),
                marginal_vs_program=predict(marginal,forms,b),
                conditions='Handwritten lexical candidates; an optional constant2 is deliberately spurious. World B becomes training data in the second experiment, not a held-out generalization claim.')


if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
