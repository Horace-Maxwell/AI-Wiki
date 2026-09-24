"""Original two-step control lesson; quadratic critics, not deep RL benchmark."""
import json
import math
import random


def clip(x, low=-1.0, high=1.0):
    return min(high, max(low, x))


def features(x, a):
    return [1.0, x, a, x*x, x*a, a*a]


def value(w, x, a):
    return sum(u*v for u, v in zip(w, features(x, a)))


def action_gradient(w, x, a):
    return w[2] + w[4]*x + 2*w[5]*a


def policy(w, x):
    return math.tanh(w[0]*x + w[1])


def transition(phase, x, a):
    if phase not in (0, 1) or not -1 <= a <= 1:
        raise ValueError('phase must be 0/1 and action in [-1,1]')
    return 1.0-(a-0.5*x)**2, 0.5*(x+a), phase == 1


def bootstrap(reward, future, terminated, truncated=False, gamma=0.9):
    # External collection limits do not erase the continuation value.
    # A real terminal state takes precedence even if both flags are true.
    return reward if terminated else reward + gamma*future


def evaluate(actor):
    returns = []
    for i in range(101):
        x = -1.0 + 2.0*i/100
        total = 0.0
        for h in (0, 1):
            a = policy(actor[h], x)
            r, x, _ = transition(h, x, a)
            total += (0.9**h)*r
        returns.append(total)
    return sum(returns)/len(returns)


def train(seed=0, steps=6000):
    explore, replay_rng = random.Random(seed), random.Random(seed+10000)
    init = random.Random(seed+20000)
    actor = [[0.0, 0.0] for _ in range(2)]
    critic = [[init.uniform(-0.05, 0.05) for _ in range(6)] for _ in range(2)]
    target_actor = [w[:] for w in actor]
    target_critic = [w[:] for w in critic]
    replay, capacity, tau = [], 2000, 0.01
    initial = evaluate(actor)
    phase, x, updates = 0, explore.uniform(-1, 1), 0
    for t in range(steps):
        a = explore.uniform(-1, 1) if t < 200 else clip(policy(actor[phase], x)+explore.gauss(0, 0.3))
        r, nx, terminal = transition(phase, x, a)
        item = (phase, x, a, r, nx, terminal)
        if len(replay) < capacity:
            replay.append(item)
        else:
            replay[t % capacity] = item
        phase, x = (0, explore.uniform(-1, 1)) if terminal else (1, nx)
        if t < 200:
            continue
        batch = [replay_rng.choice(replay) for _ in range(32)]
        cg = [[0.0]*6 for _ in range(2)]
        for h, sx, act, reward, next_x, done in batch:
            future = 0.0 if done else value(target_critic[1], next_x, policy(target_actor[1], next_x))
            y = bootstrap(reward, future, done)
            error = value(critic[h], sx, act) - y
            for j, f in enumerate(features(sx, act)):
                cg[h][j] += 2*error*f/len(batch)
        for h in (0, 1):
            critic[h] = [w-0.04*g for w, g in zip(critic[h], cg[h])]
        ag = [[0.0]*2 for _ in range(2)]
        for h, sx, *_ in batch:
            act = policy(actor[h], sx)
            dz = action_gradient(critic[h], sx, act)*(1-act*act)
            ag[h][0] += dz*sx/len(batch)
            ag[h][1] += dz/len(batch)
        for h in (0, 1):
            actor[h] = [w+0.02*g for w, g in zip(actor[h], ag[h])]
            target_actor[h] = [(1-tau)*v+tau*w for v, w in zip(target_actor[h], actor[h])]
            target_critic[h] = [(1-tau)*v+tau*w for v, w in zip(target_critic[h], critic[h])]
        updates += 1
    return {'seed':seed, 'initial':initial, 'final':evaluate(actor), 'optimum':1.9,
            'critic_updates':updates, 'actor_updates':updates,
            'actor':actor, 'critic':critic, 'target_actor':target_actor}


if __name__ == '__main__':
    print(json.dumps(train(), sort_keys=True))
