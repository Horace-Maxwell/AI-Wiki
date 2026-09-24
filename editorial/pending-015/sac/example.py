"""Original fixed-temperature SAC lesson; quadratic critics, not a deep benchmark."""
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


def softplus(x):
    return max(0.0, x) + math.log1p(math.exp(-abs(x)))


def sample(actor, x, epsilon, low=-1.0, high=1.0):
    if not low < high or not all(math.isfinite(v) for v in (*actor, x, epsilon, low, high)):
        raise ValueError('finite inputs and ordered action bounds required')
    raw_log_std = actor[2]*x + actor[3]
    log_std = clip(raw_log_std, -3.0, 1.0)
    delta = math.exp(log_std)*epsilon
    u = actor[0]*x + actor[1] + delta
    z = math.tanh(u)
    scale, center = (high-low)/2, (high+low)/2
    log_jacobian = 2*(math.log(2)-u-softplus(-2*u))
    logp = -0.5*epsilon**2 - 0.5*math.log(2*math.pi) - log_std - log_jacobian - math.log(scale)
    return center+scale*z, logp, (z, delta, scale, -3 < raw_log_std < 1)


def actor_loss_gradient(actor, q1, q2, x, epsilon, alpha=0.1):
    a, logp, (z, delta, scale, live_std) = sample(actor, x, epsilon)
    v1, v2 = value(q1, x, a), value(q2, x, a)
    # A deterministic subgradient at ties; finite-difference checks avoid ties.
    chosen = q1 if v1 <= v2 else q2
    path = action_gradient(chosen, x, a)*scale*(1-z*z)
    gm = 2*alpha*z-path
    gl = (-alpha+(2*alpha*z-path)*delta) if live_std else 0.0
    return alpha*logp-min(v1,v2), [gm*x, gm, gl*x, gl], logp


def temperature_step(log_alpha, entropy, target_entropy, learning_rate=0.01):
    # Exact gradient of exp(log_alpha)*(H-H_target), with H detached.
    if learning_rate < 0 or not all(math.isfinite(v) for v in (log_alpha, entropy, target_entropy, learning_rate)):
        raise ValueError('finite temperature arguments and nonnegative learning rate required')
    return log_alpha-learning_rate*math.exp(log_alpha)*(entropy-target_entropy)


def train(seed=0, steps=6000, alpha=0.1):
    if not math.isfinite(alpha) or alpha <= 0:
        raise ValueError('positive finite alpha required')
    explore, replay_rng = random.Random(seed), random.Random(seed+10000)
    init, target_rng, actor_rng = (random.Random(seed+k) for k in (20000, 30000, 40000))
    actor = [[0.0, 0.0, 0.0, -0.7] for _ in range(2)]
    critics = [[[init.uniform(-0.05,0.05) for _ in range(6)] for _ in range(2)] for _ in range(2)]
    targets = [[w[:] for w in q] for q in critics]
    replay, capacity, tau = [], 2000, 0.01
    initial = evaluate(actor)
    phase, x, updates = 0, explore.uniform(-1, 1), 0
    for t in range(steps):
        a = explore.uniform(-1,1) if t < 200 else sample(actor[phase],x,explore.gauss(0,1))[0]
        r, nx, terminal = transition(phase,x,a)
        item = (phase,x,a,r,nx,terminal)
        if len(replay) < capacity:
            replay.append(item)
        else:
            replay[t % capacity] = item
        phase,x = (0,explore.uniform(-1,1)) if terminal else (1,nx)
        if t < 200:
            continue
        batch = [replay_rng.choice(replay) for _ in range(32)]
        cg = [[[0.0]*6 for _ in range(2)] for _ in range(2)]
        for h,sx,act,reward,next_x,done in batch:
            future = 0.0
            if not done:
                na,lp,_ = sample(actor[1],next_x,target_rng.gauss(0,1))
                future = min(value(q[1],next_x,na) for q in targets)-alpha*lp
            y = bootstrap(reward,future,done)
            for k,q in enumerate(critics):
                error = value(q[h],sx,act)-y
                for j,f in enumerate(features(sx,act)):
                    cg[k][h][j] += 2*error*f/len(batch)
        for k,q in enumerate(critics):
            for h in (0,1):
                q[h] = [w-0.04*g for w,g in zip(q[h],cg[k][h])]
        ag = [[0.0]*4 for _ in range(2)]
        for h,sx,*_ in batch:
            _,gradient,_ = actor_loss_gradient(actor[h],critics[0][h],critics[1][h],sx,actor_rng.gauss(0,1),alpha)
            for j,g in enumerate(gradient):
                ag[h][j] += g/len(batch)
        for h in (0,1):
            actor[h] = [w-0.02*g for w,g in zip(actor[h],ag[h])]
            for qt,q in zip(targets,critics):
                qt[h] = [(1-tau)*v+tau*w for v,w in zip(qt[h],q[h])]
        updates += 1
    evaluation_rng = random.Random(seed+50000)
    rewards, soft_returns, entropies = [], [], []
    for _ in range(1000):
        sx = evaluation_rng.uniform(-1,1)
        reward_return = soft_return = 0.0
        for h in (0,1):
            act,logp,_ = sample(actor[h],sx,evaluation_rng.gauss(0,1))
            reward,sx,_ = transition(h,sx,act)
            reward_return += 0.9**h*reward
            soft_return += 0.9**h*(reward-alpha*logp)
            entropies.append(-logp)
        rewards.append(reward_return)
        soft_returns.append(soft_return)
    return {'seed':seed,'alpha':alpha,'initial':initial,'deterministic_final':evaluate(actor),
            'stochastic_reward':sum(rewards)/len(rewards),'stochastic_soft_return':sum(soft_returns)/len(soft_returns),
            'mean_entropy':sum(entropies)/len(entropies),'reward_optimum':1.9,
            'critic_updates':updates,'actor_updates':updates,'actor':actor,'critics':critics}


if __name__ == '__main__':
    print(json.dumps(train(),sort_keys=True))
