"""Original n_step teaching example; synthetic episodes, not benchmark reproduction."""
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


def target(states,rewards,values,t,n,gamma=.9,terminated=True):
    unit(gamma,'gamma');sequence(states,rewards,values,terminated)
    if type(n) is not int or n<1 or type(t) is not int or not 0<=t<len(rewards):raise ValueError('valid time and positive integer n required')
    return _target(states,rewards,values,t,n,gamma,terminated)


def _target(states,rewards,values,t,n,gamma,terminated):
    h=min(t+n,len(rewards));g=math.fsum(gamma**(k-t)*rewards[k] for k in range(t,h))
    if h<len(rewards) or not terminated:g+=gamma**(h-t)*values[states[h]]
    return g


def learn_episode(states,rewards,initial,n,alpha=.5,gamma=.9,terminated=True):
    unit(alpha,'alpha');target(states,rewards,initial,0,n,gamma,terminated)
    v=list(initial);trace=[];T=len(rewards)
    def update(t,available):
        g=_target(states,rewards,v,t,n,gamma,terminated);s=states[t];v[s]+=alpha*(g-v[s])
        trace.append(dict(time=t,available=available,target=g,values=v.copy()))
    for available in range(1,T+1):
        t=available-n
        if t>=0:update(t,available)
    for t in range(max(0,T-n+1),T):update(t,T)
    return dict(values=v,trace=trace)


def demo():
    states=[0,1,0,2];rewards=[0,1.6,2];initial=[1,2,0]
    fixed={str(n):[target(states,rewards,initial,t,n) for t in range(3)] for n in [1,2,3,10]}
    learned={str(n):learn_episode(states,rewards,initial,n) for n in [1,2,3]}
    return dict(fixed_value_targets=fixed,online=learned,
                cutoff_target=target([0,1],[0],[0,4,0],0,5,terminated=False),
                terminal_target=target([0,2],[0],[0,4,0],0,5,terminated=True))


if __name__=='__main__':
    print(json.dumps(demo(),indent=2,allow_nan=False))
