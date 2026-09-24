"""Original latent planning learner in a two-step task; NumPy, no pixel benchmark."""
import json
import math
import numpy as np

GAMMA, HIDDEN = .9, 8


def environment(state, action):
    """Real task, called only by collection and diagnostics, never by search."""
    if action not in (0,1) or not isinstance(action,(int,np.integer)):
        raise ValueError('Action must be zero or one.')
    if state == 0:
        return (0., 1, False) if action == 0 else (.1, 2, False)
    if state == 1:
        return (1. if action == 0 else -1.), 3, True
    if state == 2:
        return (-1. if action == 0 else .8), 3, True
    if state == 3:
        return 0., 3, True
    raise ValueError('Unknown observation.')


def init(seed):
    rng = np.random.default_rng(seed)
    return dict(E=rng.normal(0, .25, (4,HIDDEN)),
                G=rng.normal(0, .2, (2,HIDDEN,HIDDEN)),
                A=rng.normal(0, .2, (2,HIDDEN)), bg=np.zeros(HIDDEN),
                wr=rng.normal(0, .2, HIDDEN), br=np.zeros(1),
                Wp=rng.normal(0, .2, (HIDDEN,2)), bp=np.zeros(2),
                wv=rng.normal(0, .2, HIDDEN), bv=np.zeros(1))


def representation(w, observation):
    if not isinstance(observation,(int,np.integer)) or not 0 <= observation < 4:
        raise ValueError('Observation must be an integer from zero to three.')
    return np.tanh(w['E'][observation])


def dynamics(w, latent, action):
    if action not in (0,1) or not isinstance(action,(int,np.integer)):
        raise ValueError('Action must be zero or one.')
    next_latent = np.tanh(latent @ w['G'][action] + w['A'][action] + w['bg'])
    reward = float(next_latent @ w['wr'] + w['br'][0])
    return reward, next_latent


def prediction(w, latent):
    logits = latent @ w['Wp'] + w['bp']
    exp = np.exp(logits-max(logits))
    return exp/exp.sum(), float(latent @ w['wv'] + w['bv'][0])


def loss_grad(w, sample, decay=1e-4):
    """Joint backprop through representation, recurrent dynamics and all heads."""
    obs, actions, rewards, values, policies = sample
    kmax = len(actions)
    if kmax < 1 or len(rewards) != kmax or len(values) != kmax+1 or len(policies) != kmax+1:
        raise ValueError('Unroll and target lengths must agree.')
    if decay < 0 or not math.isfinite(decay) or not np.isfinite(rewards+values).all():
        raise ValueError('Finite targets and nonnegative finite regularization required.')
    states = [representation(w,obs)]
    predicted_rewards = []
    for action in actions:
        reward, latent = dynamics(w,states[-1],action)
        states.append(latent)
        predicted_rewards.append(reward)
    gradients = {key:np.zeros_like(v) for key,v in w.items()}
    dz = [np.zeros(HIDDEN) for _ in states]
    loss = 0.
    for k,latent in enumerate(states):
        probs, value = prediction(w,latent)
        dv = 2*(value-values[k])/(kmax+1)
        loss += (value-values[k])**2/(kmax+1)
        gradients['wv'] += latent*dv
        gradients['bv'][0] += dv
        dz[k] += w['wv']*dv
        if policies[k] is not None:  # no policy target beyond genuine termination
            target = np.asarray(policies[k])
            if target.shape != (2,) or np.any(target < 0) or not np.isclose(target.sum(),1):
                raise ValueError('Policy target must be a probability distribution.')
            dl = (probs-target)/(kmax+1)
            loss -= np.sum(target*np.log(probs))/(kmax+1)
            gradients['Wp'] += np.outer(latent,dl)
            gradients['bp'] += dl
            dz[k] += w['Wp'] @ dl
        if k:
            dr = 2*(predicted_rewards[k-1]-rewards[k-1])/kmax
            loss += (predicted_rewards[k-1]-rewards[k-1])**2/kmax
            gradients['wr'] += latent*dr
            gradients['br'][0] += dr
            dz[k] += w['wr']*dr
    for k in range(kmax,0,-1):
        dpre = dz[k]*(1-states[k]**2)
        gradients['G'][actions[k-1]] += np.outer(states[k-1],dpre)
        gradients['A'][actions[k-1]] += dpre
        gradients['bg'] += dpre
        dz[k-1] += w['G'][actions[k-1]] @ dpre
    gradients['E'][obs] += dz[0]*(1-states[0]**2)
    for key in w:
        loss += decay*np.sum(w[key]**2)
        gradients[key] += 2*decay*w[key]
    return float(loss), gradients


class Node:
    def __init__(self,w,latent):
        self.latent = latent
        self.prior, self.value = prediction(w,latent)
        self.visits = 0
        self.edges = {}  # action -> [reward, child, count, full-return sum]


def search(w, observation, budget, rng, noise=False, depth_limit=3):
    if not isinstance(budget,int) or budget < 1 or not isinstance(depth_limit,int) or depth_limit < 1:
        raise ValueError('Positive simulation and depth budgets required.')
    root = Node(w,representation(w,observation))
    if noise:
        root.prior = .75*root.prior+.25*rng.dirichlet([.3,.3])
    minimum, maximum, expansions = 0., 0., 0
    for _ in range(budget):
        node, path, depth = root, [], 0
        while depth < depth_limit:
            scores = []
            for a in (0,1):
                e = node.edges.get(a)
                count, q = (e[2],e[3]/e[2]) if e else (0,0.)
                # This teaching variant normalizes the complete edge return.
                normalized = (q-minimum)/(maximum-minimum) if maximum > minimum else 0.
                scores.append(normalized+1.5*node.prior[a]*math.sqrt(node.visits+1)/(1+count))
            best = max(scores)
            action = int(rng.choice([a for a,s in enumerate(scores) if s == best]))
            path.append((node,action))
            depth += 1
            if action not in node.edges:
                reward, latent = dynamics(w,node.latent,action)
                child = Node(w,latent)
                node.edges[action] = [reward,child,0,0.]
                expansions += 1
                node = child
                break
            node = node.edges[action][1]
        value = node.value
        for parent,action in reversed(path):
            edge = parent.edges[action]
            value = edge[0]+GAMMA*value
            edge[2] += 1
            edge[3] += value
            parent.visits += 1
            mean = edge[3]/edge[2]
            minimum,maximum = min(minimum,mean),max(maximum,mean)
    counts = np.array([root.edges[a][2] if a in root.edges else 0 for a in (0,1)])
    return counts/counts.sum(), dict(counts=counts.tolist(),root_visits=root.visits,
                                    model_expansions=expansions,simulations=budget,
                                    root_q=[root.edges[a][3]/root.edges[a][2] if a in root.edges else None for a in (0,1)])


def samples_from_episode(observations,actions,rewards,policies,rng,unroll=3):
    # Complete real episodes supply MC returns; beyond-end targets are absorbing padding.
    if (not isinstance(unroll,int) or unroll < 1 or len(observations) != len(actions)+1
            or len(rewards) != len(actions) or len(policies) != len(actions)
            or observations[-1] != 3):
        raise ValueError('A complete episode and positive integer unroll are required.')
    values = [0.]*(len(rewards)+1)
    for i in range(len(rewards)-1,-1,-1):
        values[i] = rewards[i]+GAMMA*values[i+1]
    samples = []
    for t,obs in enumerate(observations):
        aa,rr,vv,pp = [],[],[],[]
        for k in range(unroll+1):
            index = t+k
            vv.append(values[index] if index < len(values) else 0.)
            pp.append(policies[index].copy() if index < len(policies) else None)
            if k < unroll:
                aa.append(actions[index] if index < len(actions) else int(rng.integers(2)))
                rr.append(rewards[index] if index < len(rewards) else 0.)
        samples.append((obs,aa,rr,vv,pp))
    return samples


def evaluate(w, budget=16):
    rng = np.random.default_rng(9900)
    actions,policies,searches = [],[],[]
    state,total,discount = 0,0.,1.
    while state != 3:
        policy,report = search(w,state,budget,rng)
        action = int(np.argmax(policy))
        reward,state,done = environment(state,action)
        total += discount*reward;discount *= GAMMA
        actions.append(action);policies.append(policy.tolist());searches.append(report)
    root_latent = representation(w,0)
    sequences = []
    for a in (0,1):
        for b in (0,1):
            r1,z1 = dynamics(w,root_latent,a)
            r2,z2 = dynamics(w,z1,b)
            _,v2 = prediction(w,z2)
            actual1,s1,_ = environment(0,a);actual2,_,_ = environment(s1,b)
            sequences.append(dict(actions=[a,b],predicted_rewards=[r1,r2],
                                  predicted_terminal_value=v2,
                                  predicted_return=r1+GAMMA*r2+GAMMA**2*v2,
                                  real_return=actual1+GAMMA*actual2))
    return dict(real_return=total,actions=actions,policies=policies,searches=searches,sequences=sequences)


def train(seed, episodes=100, warmup=32, updates_per_episode=8, budget=16):
    if (any(not isinstance(x,int) or x < 1 for x in (episodes,updates_per_episode,budget))
            or not isinstance(warmup,int) or warmup < 0):
        raise ValueError('Positive training/search budgets and nonnegative warm-up required.')
    w = init(seed)
    data_rng = np.random.default_rng(seed+1000)
    planning_rng = np.random.default_rng(seed+2000)
    batch_rng = np.random.default_rng(seed+3000)
    replay,checkpoints = [],[]
    before = evaluate(w)
    real_moves = simulations = updates = 0
    pair_counts = [[0,0] for _ in range(3)]
    for episode in range(warmup+episodes):
        state,obs,actions,rewards,policies = 0,[0],[],[],[]
        while state != 3:
            if episode < warmup:
                policy = np.array([.5,.5])  # explicit random-data warm-up
            else:
                policy,_ = search(w,state,budget,planning_rng,noise=True)
                simulations += budget
            action = int(data_rng.choice(2,p=policy))
            pair_counts[state][action] += 1
            reward,state,done = environment(state,action)
            actions.append(action);rewards.append(reward);policies.append(policy);obs.append(state)
            real_moves += 1
        replay.extend(samples_from_episode(obs,actions,rewards,policies,data_rng))
        replay = replay[-1200:]
        for _ in range(updates_per_episode):
            batch = [replay[i] for i in batch_rng.integers(len(replay),size=8)]
            gradient = {k:np.zeros_like(v) for k,v in w.items()};loss=0.
            for sample in batch:
                part,g = loss_grad(w,sample);loss += part/len(batch)
                for k in gradient:gradient[k] += g[k]/len(batch)
            norm = math.sqrt(sum(float(np.sum(g*g)) for g in gradient.values()))
            scale = min(1.,5/max(norm,1e-12))
            for k in w:w[k] -= .05*scale*gradient[k]
            updates += 1
        if (episode+1) % 32 == 0:
            checkpoints.append(dict(episode=episode+1,last_minibatch_loss=loss,**evaluate(w)))
    return dict(seed=seed,episodes=warmup+episodes,random_warmup_episodes=warmup,
                real_moves=real_moves,training_simulations=simulations,gradient_steps=updates,
                replay_samples=len(replay),real_pair_counts=pair_counts,before=before,after=evaluate(w),checkpoints=checkpoints,
                weights={k:v.tolist() for k,v in w.items()})


if __name__ == '__main__':
    print(json.dumps(train(0),indent=2))
