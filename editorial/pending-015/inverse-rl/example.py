"""Original finite deterministic MaxEnt IRL. Enumerated paths; Python 3.11+."""
import json
import math
import random

# Each edge is (next state, three additive features). State 3 is terminal.
GRAPH = {0: [(1, (0., 0., 1.)), (2, (1., 0., 1.))],
         1: [(3, (0., 0., 1.)), (3, (0., 1., 1.))],
         2: [(3, (0., 1., 1.)), (3, (1., 0., 1.))]}
TRUE_WEIGHTS = (.7, -.5, 0.)  # used only by the demonstrator and evaluation


def dot(a, b):
    if len(a) != len(b):
        raise ValueError('Feature dimensions differ')
    return sum(x * y for x, y in zip(a, b))


def logsumexp(values):
    if not values or not all(math.isfinite(x) for x in values):
        raise ValueError('Nonempty finite scores required')
    maximum = max(values)
    return maximum + math.log(sum(math.exp(x - maximum) for x in values))


def paths(graph=GRAPH, state=0, visited=()):
    if state == 3:
        return [((), (0., 0., 0.))]
    if state in visited or state not in graph or not graph[state]:
        raise ValueError('Acyclic graph ending in terminal state 3 required')
    output = []
    for action, (next_state, features) in enumerate(graph[state]):
        if len(features) != 3 or not all(math.isfinite(x) for x in features):
            raise ValueError('Three finite edge features required')
        for actions, rest in paths(graph, next_state, visited + (state,)):
            output.append(((action,) + actions, tuple(x + y for x, y in zip(features, rest))))
    return output


def distribution(weights, features):
    scores = [dot(weights, f) for f in features]
    normalizer = logsumexp(scores)
    return [math.exp(x - normalizer) for x in scores], normalizer


def objective_gradient(weights, observed, features, l2=.01):
    if not observed or not math.isfinite(l2) or l2 < 0:
        raise ValueError('Nonempty demonstrations and nonnegative regularizer required')
    if any(not isinstance(i, int) or not 0 <= i < len(features) for i in observed):
        raise ValueError('Invalid demonstrated path')
    probabilities, normalizer = distribution(weights, features)
    empirical = [sum(features[i][k] for i in observed) / len(observed) for k in range(3)]
    expected = [sum(p * f[k] for p, f in zip(probabilities, features)) for k in range(3)]
    # The constant feature is fixed to zero, not recovered from demonstrations.
    penalty = .5 * l2 * sum(x * x for x in weights[:2])
    loss = normalizer - dot(weights, empirical) + penalty
    gradient = [expected[k] - empirical[k] + (l2 * weights[k] if k < 2 else 0.) for k in range(3)]
    return loss, gradient, empirical, expected


def fit(observed, features, steps=800, rate=.15, l2=.01):
    if not isinstance(steps, int) or steps < 1 or not math.isfinite(rate) or rate <= 0:
        raise ValueError('Positive optimization budget required')
    weights, history = [0., 0., 0.], []
    for i in range(steps):
        loss, gradient, _, _ = objective_gradient(weights, observed, features, l2)
        if i % 100 == 0:
            history.append(dict(step=i, loss=loss))
        for k in range(2):
            weights[k] -= rate * gradient[k]
    loss, gradient, empirical, expected = objective_gradient(weights, observed, features, l2)
    history.append(dict(step=steps, loss=loss))
    return dict(weights=weights, loss=loss, gradient=gradient, empirical=empirical,
                expected=expected, history=history, gradient_steps=steps)


def soft_plan(weights, graph=GRAPH):
    """Independent backward dynamic programming; deterministic DAG only."""
    paths(graph)  # validate acyclicity and edge dimensions before recursion
    values, policy = {3: 0.}, {}
    def backward(state):
        if state not in values:
            q = [dot(weights, f) + backward(nxt) for nxt, f in graph[state]]
            values[state] = logsumexp(q)
            policy[state] = [math.exp(x - values[state]) for x in q]
        return values[state]
    backward(0)
    return values, policy


def sample(probabilities, n, rng):
    if not isinstance(n, int) or n < 1 or any(x < 0 for x in probabilities) or not math.isclose(sum(probabilities), 1.):
        raise ValueError('Positive sample count and normalized probabilities required')
    return rng.choices(range(len(probabilities)), weights=probabilities, k=n)


def experiment(seed=0):
    items = paths()
    features = [f for _, f in items]
    true_p, _ = distribution(TRUE_WEIGHTS, features)
    observed = sample(true_p, 128, random.Random(seed))
    heldout = sample(true_p, 512, random.Random(seed + 1000))
    learned = fit(observed, features)
    estimated, _ = distribution(learned['weights'], features)
    _, policy = soft_plan(learned['weights'])
    changed = {s: list(edges) for s, edges in GRAPH.items()}
    changed[1][1] = (3, (3., 1., 1.))
    new_features = [f for _, f in paths(changed)]
    choice = max(range(4), key=lambda i: dot(learned['weights'], new_features[i]))
    new_rewards = [dot(TRUE_WEIGHTS, f) for f in new_features]
    return dict(seed=seed, actions=[list(a) for a, _ in items], features=features,
                demo_counts=[observed.count(i) for i in range(4)], true_probabilities=true_p,
                estimated_probabilities=estimated, root_policy=policy[0], fit=learned,
                heldout_nll=-sum(math.log(estimated[i]) for i in heldout) / len(heldout),
                uniform_nll=math.log(4), exact_kl=sum(p * math.log(p / q) for p, q in zip(true_p, estimated)),
                transfer_choice=choice, transfer_true_rewards=new_rewards,
                transfer_regret=max(new_rewards) - new_rewards[choice],
                demonstrations=128, heldout_demonstrations=512, enumerated_paths=4)


if __name__ == '__main__':
    print(json.dumps(experiment(), indent=2))
