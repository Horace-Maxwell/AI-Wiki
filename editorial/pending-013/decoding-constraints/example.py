"""Finite phrase-constrained decoding: enumeration, state-banked beam and conditional sampling."""
import itertools,json
from functools import lru_cache
import numpy as np
TOKENS=('A','B','X')
START=np.array([.35,.05,.60])
TRANSITION=np.array([[.05,.80,.15],[.10,.10,.80],[.15,.05,.80]])


def advance(state,token):
    if state==2 or (state==1 and token==1):return 2
    return 1 if token==0 else 0


def probs(prefix):return START if not prefix else TRANSITION[prefix[-1]]


def state_of(prefix):
    state=0
    for token in prefix:state=advance(state,token)
    return state


def probability(prefix):
    score=1.;previous=[]
    for token in prefix:score*=probs(previous)[token];previous.append(token)
    return float(score)


def enumerate_valid(length):
    if type(length) is not int or not 0<=length<=8:raise ValueError('Enumeration length must be in 0..8')
    rows=[(p,probability(p)) for p in itertools.product(range(3),repeat=length) if state_of(p)==2]
    return sorted(rows,key=lambda row:(-row[1],row[0]))


@lru_cache(None)
def future_mass(state,last,remaining):
    if remaining==0:return float(state==2)
    p=START if last==-1 else TRANSITION[last]
    return float(sum(p[t]*future_mass(advance(state,t),t,remaining-1) for t in range(3)))


def next_distribution(prefix,total_length,conditional):
    remaining=total_length-len(prefix)
    if remaining<=0:raise ValueError('No positions remain')
    state=state_of(prefix);p=probs(prefix)
    future=np.array([future_mass(advance(state,t),t,remaining-1) for t in range(3)])
    weights=p*(future if conditional else (future>0))
    if weights.sum()==0:raise ValueError('Constraint has no feasible completion')
    return weights/weights.sum()


def beam(length,width=1,banked=False):
    if type(length) is not int or not 1<=length<=8 or type(width) is not int or width<1:
        raise ValueError('Length 1..8 and positive beam width required')
    current=[((),1.)];trace=[]
    for t in range(length):
        candidates=[]
        for prefix,score in current:
            for token,p in enumerate(probs(prefix)):
                nxt=prefix+(token,);s=state_of(nxt)
                if p>0 and future_mass(s,token,length-len(nxt))>0:candidates.append((nxt,score*float(p)))
        candidates.sort(key=lambda row:(-row[1],row[0]));counts={};current=[]
        for row in candidates:
            key=state_of(row[0]) if banked else 0
            if counts.get(key,0)<width:current.append(row);counts[key]=counts.get(key,0)+1
        trace.append(dict(step=t+1,kept=len(current),states=[state_of(p) for p,s in current]))
    return (sorted(current,key=lambda row:(-row[1],row[0]))[0] if current else None),trace


def demo():
    rows=enumerate_valid(3);mass=sum(s for p,s in rows);global_result,gt=beam(3);bank_result,bt=beam(3,banked=True)
    greedy=[]
    for _ in range(3):greedy.append(int(np.argmax(probs(greedy))))
    def named(row):return None if row is None else dict(tokens=[TOKENS[t] for t in row[0]],probability=row[1])
    return dict(valid_sequences=[named(r) for r in rows],valid_mass=mass,unconstrained_greedy=[TOKENS[t] for t in greedy],
                global_beam=named(global_result),banked_beam=named(bank_result),global_trace=gt,banked_trace=bt,
                local_feasible_first=next_distribution([],3,False).tolist(),
                global_conditional_first=next_distribution([],3,True).tolist(),
                scope='One phrase AB, fixed length3, no EOS; state banking is not the full GBS/DBA implementation')


if __name__=='__main__':print(json.dumps(demo()))
