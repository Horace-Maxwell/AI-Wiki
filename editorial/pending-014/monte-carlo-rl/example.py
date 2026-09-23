"""Original monte_carlo teaching example; synthetic episodes, not benchmark reproduction."""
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


def sample_episode(env, policy=(1,1), max_steps=10000):
    if len(policy)!=2 or any(type(a) is not int or a not in (0,1) for a in policy):
        raise ValueError('two valid deterministic actions required')
    if type(max_steps) is not int or max_steps<1:raise ValueError('positive step budget required')
    states=[env.reset()];rewards=[]
    for _ in range(max_steps):
        nxt,reward,done=env.step(policy[states[-1]])
        states.append(nxt);rewards.append(reward)
        if done:return states,rewards
    raise RuntimeError('incomplete episode: do not silently treat the cutoff as termination')


def returns(rewards,gamma=.9):
    unit(gamma,'gamma');out=[0.0]*len(rewards);g=0.0
    if any(not math.isfinite(r) for r in rewards):raise ValueError('finite rewards required')
    for t in range(len(rewards)-1,-1,-1):g=rewards[t]+gamma*g;out[t]=g
    return out


def estimate(episodes,gamma=.9,mode='first'):
    unit(gamma,'gamma')
    if mode not in ('first','every'):raise ValueError('unknown visit convention')
    v=[0.0]*3;count=[0]*3
    for states,rewards in episodes:
        sequence(states,rewards,v,True);targets=returns(rewards,gamma);seen=set()
        for s,g in zip(states[:-1],targets):
            if mode=='every' or s not in seen:
                count[s]+=1;v[s]+=(g-v[s])/count[s]
            seen.add(s)
    return dict(values=v,counts=count)


def demo():
    path=([0,1,0,2],[0.,1.6,2.]);env=Arcade(31)
    samples=[sample_episode(env) for _ in range(5000)]
    test_env=Arcade(37);test=[returns(sample_episode(test_env)[1])[0] for _ in range(2000)]
    return dict(repeated_visit_targets=returns(path[1]),first=estimate([path]),every=estimate([path],mode='every'),
                trained={mode:estimate(samples,mode=mode) for mode in ['first','every']},
                heldout_entry_mean=math.fsum(test)/len(test),model_reference=[360/79,400/79,0],
                episodes=5000,stored_transitions=sum(len(r) for s,r in samples))


if __name__=='__main__':
    print(json.dumps(demo(),indent=2,allow_nan=False))
