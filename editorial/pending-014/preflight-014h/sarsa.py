"""Original sarsa teaching example; synthetic episodes, not benchmark reproduction."""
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


def table(q):
    if len(q)!=3 or any(len(row)!=2 or any(not math.isfinite(x) for x in row) for row in q) or q[2]!=[0,0]:
        raise ValueError('finite 3 by 2 table with zero terminal row required')


def choose(q,state,epsilon,rng):
    table(q);unit(epsilon,'epsilon')
    if type(state) is not int or state not in (0,1):raise ValueError('nonterminal state required')
    if rng.random()<epsilon:return rng.randrange(2)
    best=max(q[state]);ties=[a for a in range(2) if q[state][a]==best]
    return rng.choice(ties)


def step(q,state,action,reward,next_state,next_action,terminated,alpha=.5,gamma=.9):
    table(q);unit(alpha,'alpha');unit(gamma,'gamma')
    sequence([state,next_state],[reward],[0,0,0],terminated)
    if type(action) is not int or action not in (0,1):raise ValueError('valid action required')
    if (terminated and next_action is not None) or (not terminated and (type(next_action) is not int or next_action not in (0,1))):
        raise ValueError('sampled next action required exactly when nonterminal')
    target=reward+(0 if terminated else gamma*q[next_state][next_action]);delta=target-q[state][action]
    out=[row.copy() for row in q];out[state][action]+=alpha*delta
    return out,dict(target=target,delta=delta)


def train(episodes=20000,epsilon=.2,seed=41,max_steps=1000):
    unit(epsilon,'epsilon')
    if type(episodes) is not int or episodes<1 or type(max_steps) is not int or max_steps<1:raise ValueError('positive budgets required')
    env=Arcade(seed);rng=random.Random(seed+1);q=[[0.0,0.0] for _ in range(3)];counts=[[0,0] for _ in range(3)];cutoffs=0
    for _ in range(episodes):
        s=env.reset();a=choose(q,s,epsilon,rng)
        for k in range(max_steps):
            nxt,r,done=env.step(a);nxt_a=None if done else choose(q,nxt,epsilon,rng)
            counts[s][a]+=1;alpha=.8/counts[s][a]**.6
            q,_=step(q,s,a,r,nxt,nxt_a,done,alpha)
            if done:break
            s,a=nxt,nxt_a
        if not done:cutoffs+=1
    return dict(q=q,counts=counts,greedy=[max(range(2),key=lambda a:q[s][a]) for s in (0,1)],cutoffs=cutoffs)


def demo():
    q=[[2.,5.],[4.,1.],[0.,0.]];updated,row=step(q,0,1,0,1,1,False)
    # A fixed epsilon policy around [advance,spin], not an input to training.
    p=.2/2;g=.9;v1=(4*p+1.6*(1-p)+g*.4*(1-p)*2*p)/(1-g*.4*(1-p)-g*g*.4*(1-p)**2)
    return dict(sampled_update=dict(**row,q=updated),max_action_target=.9*4,trained=train(),
                epsilon=.2,fixed_behavior_reference=[2*p+g*(1-p)*v1,v1,0],optimal_reference=[360/79,400/79,0])


if __name__=='__main__':
    print(json.dumps(demo(),indent=2,allow_nan=False))
