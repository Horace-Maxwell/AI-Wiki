"""Original small self-play learner; NumPy, not a chess AlphaZero reproduction."""
import json
import math
import numpy as np

MAX_STONES, HIDDEN = 12, 16


def legal_mask(stones):
    return np.array([stones >= 1, stones >= 2])


def init(seed):
    rng = np.random.default_rng(seed)
    return dict(E=rng.normal(0, .2, (MAX_STONES+1, HIDDEN)),
                Wp=rng.normal(0, .2, (HIDDEN, 2)), bp=np.zeros(2),
                Wv=rng.normal(0, .2, HIDDEN), bv=np.zeros(1))


def predict(weights, stones):
    if not isinstance(stones,(int,np.integer)) or not 1 <= stones <= MAX_STONES:
        raise ValueError('Network inference requires a nonterminal supported state.')
    hidden = np.tanh(weights['E'][stones])
    logits = hidden @ weights['Wp'] + weights['bp']
    mask = legal_mask(stones)
    shifted = logits - max(logits[mask])
    probs = np.where(mask, np.exp(np.clip(shifted, -700, 0)), 0)
    probs /= probs.sum()
    value = np.tanh(hidden @ weights['Wv'] + weights['bv'][0])
    return probs, float(value), hidden


def loss_grad(weights, batch, decay=1e-4):
    """Mean value-MSE plus policy cross entropy and explicit L2 penalty."""
    if not batch or decay < 0 or not math.isfinite(decay):
        raise ValueError('Nonempty training batch required.')
    gradients = {k: np.zeros_like(v) for k,v in weights.items()}
    loss = 0.
    for stones, target_policy, target_value in batch:
        probs, value, hidden = predict(weights, stones)
        target_policy = np.asarray(target_policy, dtype=float)
        mask = legal_mask(stones)
        if (target_policy.shape != (2,) or np.any(target_policy < 0)
                or not np.isclose(target_policy.sum(), 1)
                or np.any(target_policy[~mask] != 0) or not -1 <= target_value <= 1):
            raise ValueError('Invalid policy/value target.')
        loss += (value-target_value)**2 - np.sum(target_policy[mask]*np.log(probs[mask]))
        dlogits = probs-target_policy
        dv = 2*(value-target_value)*(1-value*value)
        gradients['Wp'] += np.outer(hidden, dlogits)
        gradients['bp'] += dlogits
        gradients['Wv'] += hidden*dv
        gradients['bv'][0] += dv
        dh = weights['Wp'] @ dlogits + weights['Wv']*dv
        gradients['E'][stones] += dh*(1-hidden*hidden)
    loss /= len(batch)
    for key in weights:
        loss += decay*np.sum(weights[key]**2)
        gradients[key] = gradients[key]/len(batch) + 2*decay*weights[key]
    return float(loss), gradients


class Node:
    def __init__(self, stones, prior=None):
        self.stones = stones
        self.prior = prior
        self.visits = 0
        self.edges = {}  # action index -> [child, edge count, current-player sum]


def expand(weights, stones):
    if stones == 0:
        return Node(0), -1.
    prior, value, _ = predict(weights, stones)
    return Node(stones, prior), value


def search(weights, stones, budget, rng, noise=False, c=1.5):
    if (not isinstance(stones,(int,np.integer)) or not 1 <= stones <= MAX_STONES or budget < 1
            or not isinstance(budget, int) or c < 0 or not math.isfinite(c)):
        raise ValueError('Valid nonterminal state, integer budget and finite c required.')
    root, _ = expand(weights, stones)
    if noise:
        legal = np.flatnonzero(legal_mask(stones))
        root.prior[legal] = .75*root.prior[legal] + .25*rng.dirichlet(np.full(len(legal), .3))
    for _ in range(budget):
        node, path = root, []
        while node.stones:
            legal = np.flatnonzero(legal_mask(node.stones))
            scores = []
            for a in legal:
                edge = node.edges.get(int(a))
                count, mean = (edge[1], edge[2]/edge[1]) if edge else (0, 0.)
                scores.append(mean+c*node.prior[a]*math.sqrt(node.visits+1)/(1+count))
            best = max(scores)
            a = int(rng.choice([a for a,s in zip(legal,scores) if s == best]))
            path.append((node, a))
            if a not in node.edges:
                child, value = expand(weights, node.stones-a-1)
                node.edges[a] = [child, 0, 0.]
                break
            node = node.edges[a][0]
        else:
            value = -1.  # terminal player-to-move lost
        for parent, a in reversed(path):
            value = -value
            edge = parent.edges[a]
            edge[1] += 1
            edge[2] += value
            parent.visits += 1
    counts = np.array([root.edges[a][1] if a in root.edges else 0 for a in range(2)])
    return counts/counts.sum(), dict(counts=counts.tolist(), simulations=budget,
                                    root_visits=root.visits, root_prior=root.prior.tolist())


def evaluate(weights, seed=9000, budget=24):
    rng = np.random.default_rng(seed)
    raw_wrong, search_wrong, values = [], [], []
    for stones in range(1, MAX_STONES+1):
        probs, value, _ = predict(weights, stones)
        improved, _ = search(weights, stones, budget, rng)
        # Independent subtraction-game invariant is used only for evaluation.
        optimal = -1 if stones % 3 == 0 else 1
        for distribution, failures in ((probs,raw_wrong),(improved,search_wrong)):
            action = int(np.argmax(distribution))+1
            successor = stones-action
            actual = 1 if successor % 3 == 0 else -1
            if actual < optimal:
                failures.append(stones)
        values.append(value)
    return dict(raw_wrong=raw_wrong, search_wrong=search_wrong, values=values)


def train(seed, iterations=60, games_per_iteration=4, updates=8, budget=24):
    if any(not isinstance(x,int) or x < 1 for x in (iterations,games_per_iteration,updates,budget)):
        raise ValueError('Positive integer training and search budgets required.')
    weights = init(seed)
    data_rng = np.random.default_rng(seed+1000)
    search_rng = np.random.default_rng(seed+2000)
    batch_rng = np.random.default_rng(seed+3000)
    before = evaluate(weights)
    replay, checkpoints = [], []
    real_moves = searches = 0
    for iteration in range(iterations):
        for _ in range(games_per_iteration):
            stones = int(data_rng.integers(1, MAX_STONES+1))
            trajectory = []
            while stones:
                target, _ = search(weights, stones, budget, search_rng, noise=True)
                searches += 1
                action = int(data_rng.choice(2, p=target))+1
                trajectory.append((stones, target.copy()))
                stones -= action
                real_moves += 1
            # Last mover won; alternate the target for earlier player-to-move states.
            value = 1.
            for state, target in reversed(trajectory):
                replay.append((state, target, value))
                value = -value
        replay = replay[-2048:]
        for _ in range(updates):
            indices = batch_rng.integers(len(replay), size=32)
            loss, gradients = loss_grad(weights, [replay[i] for i in indices])
            for k in weights:
                weights[k] -= .08*gradients[k]
        if (iteration+1) % 20 == 0:
            checkpoints.append(dict(iteration=iteration+1, last_minibatch_loss=loss,
                                    **evaluate(weights)))
    return dict(seed=seed, games=iterations*games_per_iteration, real_moves=real_moves,
                training_searches=searches, training_simulations=searches*budget,
                gradient_steps=iterations*updates, replay_size=len(replay),
                before=before, after=evaluate(weights), checkpoints=checkpoints,
                weights={k:v.tolist() for k,v in weights.items()})


if __name__ == '__main__':
    print(json.dumps(train(0), indent=2))
