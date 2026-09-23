"""Original traces teaching example; synthetic episodes, not benchmark reproduction."""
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


def trace_step(trace,state,gamma=.9,lam=.8,mode='accumulating'):
    unit(gamma,'gamma');unit(lam,'lambda')
    if mode not in ('accumulating','replacing'):raise ValueError('unknown trace convention')
    if not trace or type(state) is not int or not 0<=state<len(trace) or any(not math.isfinite(e) or e<0 for e in trace):raise ValueError('valid nonnegative trace required')
    out=[gamma*lam*e for e in trace]
    out[state]=out[state]+1 if mode=='accumulating' else 1.0
    return out


def learn_episode(states,rewards,initial,alpha=.5,gamma=.9,lam=.8,mode='accumulating'):
    unit(alpha,'alpha');unit(gamma,'gamma');unit(lam,'lambda');sequence(states,rewards,initial,True)
    if mode not in ('accumulating','replacing'):raise ValueError('unknown trace convention')
    v=list(initial);e=[0.]*(len(v)-1);history=[]
    for t,r in enumerate(rewards):
        s=states[t];delta=r+gamma*v[states[t+1]]-v[s];e=trace_step(e,s,gamma,lam,mode)
        for i in range(len(e)):v[i]+=alpha*delta*e[i]
        history.append(dict(time=t,delta=delta,trace=e.copy(),values=v.copy()))
    return dict(values=v,history=history)


def demo():
    states=[0,1,0,2];rewards=[0,1.6,2];initial=[1,2,0]
    return dict(results={mode:learn_episode(states,rewards,initial,mode=mode) for mode in ['accumulating','replacing']},
                lambda_zero=learn_episode(states,rewards,initial,lam=0),
                next_episode=learn_episode([1,2],[4],[0,0,0]),decay=.9*.8)


if __name__=='__main__':
    print(json.dumps(demo(),indent=2,allow_nan=False))
