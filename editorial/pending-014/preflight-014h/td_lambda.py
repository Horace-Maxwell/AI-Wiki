"""Original td_lambda teaching example; synthetic episodes, not benchmark reproduction."""
import json
import math
import random


def unit(x, name):
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x) or not 0 <= x <= 1:
        raise ValueError(name+' must be finite in [0,1]')


def sequence(states, rewards, values, terminated):
    if type(terminated) is not bool or len(values)<2 or any(not math.isfinite(x) for x in values) or values[-1]!=0:
        raise ValueError('finite values with a zero terminal component required')
    if not rewards or len(states)!=len(rewards)+1 or any(not math.isfinite(r) for r in rewards):
        raise ValueError('nonempty finite rewards and one extra state required')
    terminal=len(values)-1
    if any(type(s) is not int or not 0<=s<=terminal for s in states):
        raise ValueError('state index outside table')
    if terminal in states[:-1] or (states[-1]==terminal)!=terminated:
        raise ValueError('termination flag must match the final state only')


def lambda_targets(states,rewards,values,gamma=.9,lam=.8):
    unit(gamma,'gamma');unit(lam,'lambda');sequence(states,rewards,values,True)
    out=[0.]*len(rewards);tail=0.
    for t in range(len(rewards)-1,-1,-1):
        tail=rewards[t]+gamma*((1-lam)*values[states[t+1]]+lam*tail);out[t]=tail
    return out


def forward_offline(states,rewards,initial,alpha=.5,gamma=.9,lam=.8):
    unit(alpha,'alpha');targets=lambda_targets(states,rewards,initial,gamma,lam);out=list(initial)
    for s,g in zip(states[:-1],targets):out[s]+=alpha*(g-initial[s])
    return dict(values=out,targets=targets)


def backward(states,rewards,initial,alpha=.5,gamma=.9,lam=.8,online=False):
    unit(alpha,'alpha');unit(gamma,'gamma');unit(lam,'lambda');sequence(states,rewards,initial,True)
    if type(online) is not bool:raise ValueError('online must be a bool')
    v=list(initial);change=[0.]*len(v);e=[0.]*len(v);history=[]
    for t,r in enumerate(rewards):
        s=states[t];base=v if online else initial;delta=r+gamma*base[states[t+1]]-base[s]
        e=[gamma*lam*x for x in e];e[s]+=1
        for i in range(len(v)):
            if online:v[i]+=alpha*delta*e[i]
            else:change[i]+=alpha*delta*e[i]
        history.append(dict(time=t,delta=delta,trace=e.copy(),values=v.copy()))
    if not online:v=[x+c for x,c in zip(v,change)]
    return dict(values=v,history=history)


def weights(length,lam):
    unit(lam,'lambda')
    if type(length) is not int or length<1:raise ValueError('positive remaining length required')
    return [(1-lam)*lam**k for k in range(length-1)]+[lam**(length-1)]


def demo():
    states=[0,1,0,2];rewards=[0,1.6,2];initial=[1,2,0]
    rows=[]
    for lam in [0,.5,.8,1]:
        rows.append(dict(lam=lam,weights=weights(3,lam),forward=forward_offline(states,rewards,initial,lam=lam),
                         backward=backward(states,rewards,initial,lam=lam),online=backward(states,rewards,initial,lam=lam,online=True)))
    return dict(rows=rows,alpha=.5,gamma=.9,initial=initial)


if __name__=='__main__':
    print(json.dumps(demo(),indent=2,allow_nan=False))
