"""Original td_prediction teaching example; synthetic episodes, not benchmark reproduction."""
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


class Arcade:
    def __init__(self, seed):
        self.rng = random.Random(seed)
        self.state = 2

    def reset(self):
        self.state = 0
        return self.state

    def step(self, action):
        if type(action) is not int or action not in (0, 1) or self.state == 2:
            raise ValueError('valid action and a nonterminal state required')
        if self.state == 0:
            self.state, reward = (2, 2.0) if action == 0 else (1, 0.0)
        elif action == 0:
            self.state, reward = 2, 4.0
        else:
            u = self.rng.random()
            self.state = 0 if u < .4 else 1 if u < .8 else 2
            reward = 1.6
        return self.state, reward, self.state == 2


def step(values,state,reward,next_state,terminated,alpha=.5,gamma=.9):
    unit(alpha,'alpha');unit(gamma,'gamma')
    sequence([state,next_state],[reward],values,terminated)
    target=reward+(0 if terminated else gamma*values[next_state]);delta=target-values[state]
    out=list(values);out[state]+=alpha*delta
    return out,dict(target=target,delta=delta)


def replay(states,rewards,initial,alpha=.5,gamma=.9,terminated=True):
    sequence(states,rewards,initial,terminated);v=list(initial);trace=[]
    for t,r in enumerate(rewards):
        v,record=step(v,states[t],r,states[t+1],terminated and t==len(rewards)-1,alpha,gamma)
        trace.append(dict(time=t,**record,values=v.copy()))
    return dict(values=v,trace=trace)


def train(episodes=5000,seed=31):
    if type(episodes) is not int or episodes<1:raise ValueError('positive episode count required')
    env=Arcade(seed);v=[0.0]*3;counts=[0]*3;history=[]
    for episode in range(1,episodes+1):
        s=env.reset()
        for _ in range(10000):
            nxt,r,done=env.step(1);counts[s]+=1
            v,_=step(v,s,r,nxt,done,alpha=.8/counts[s]**.6)
            s=nxt
            if done:break
        else:raise RuntimeError('episode budget exhausted')
        if episode in (1,10,100,1000,episodes):history.append(dict(episode=episode,values=v.copy()))
    return dict(values=v,counts=counts,history=history)


def demo():
    a=replay([0,1,2],[0,4],[0,0,0]);b=replay([0,1,2],[0,4],a['values'])
    _,cut=step([0,4,0],0,0,1,False);_,end=step([0,4,0],0,0,2,True)
    return dict(first_episode=a,second_episode=b,cutoff_target=cut['target'],terminal_target=end['target'],
                trained=train(),model_reference=[360/79,400/79,0])


if __name__=='__main__':
    print(json.dumps(demo(),indent=2,allow_nan=False))
