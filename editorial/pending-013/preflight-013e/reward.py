"""Original finite reward fitting: synthetic labels, no human or LLM ratings."""
import json
import numpy as np


def sigmoid(x):
    x = np.asarray(x, dtype=float)
    return np.exp(-np.logaddexp(0, -x))


def softmax(x):
    x = np.asarray(x, dtype=float)
    if x.ndim != 1 or not len(x) or not np.isfinite(x).all():
        raise ValueError("Expected a nonempty finite vector")
    e = np.exp(x - x.max())
    return e / e.sum()


def preferences(scores, pairs):
    return sigmoid(scores[pairs[:, 0]] - scores[pairs[:, 1]])


def pair_loss_grad(scores, pairs, targets):
    scores = np.asarray(scores, dtype=float)
    pairs = np.asarray(pairs, dtype=int)
    targets = np.asarray(targets, dtype=float)
    if (scores.ndim != 1 or pairs.ndim != 2 or pairs.shape[1] != 2
        or len(pairs) == 0 or targets.shape != (len(pairs),)
        or not np.isfinite(scores).all() or not np.isfinite(targets).all()
        or np.any((targets < 0) | (targets > 1))
        or pairs.min() < 0 or pairs.max() >= len(scores)):
        raise ValueError("Invalid scores, pairs or soft labels")
    delta = scores[pairs[:, 0]] - scores[pairs[:, 1]]
    loss = np.mean(np.logaddexp(0, delta) - targets * delta)
    residual = (sigmoid(delta) - targets) / len(pairs)
    gradient = np.zeros_like(scores)
    np.add.at(gradient, pairs[:, 0], residual)
    np.add.at(gradient, pairs[:, 1], -residual)
    return float(loss), gradient


def fit_scores(pairs, targets, size=3, steps=2000):
    scores = np.zeros(size)
    for _ in range(steps):
        _, gradient = pair_loss_grad(scores, pairs, targets)
        scores -= 0.5 * gradient
    return scores


def policy_for_reward(reference, reward, beta):
    reference = np.asarray(reference, dtype=float)
    reward = np.asarray(reward, dtype=float)
    if (reference.ndim != 1 or reference.shape != reward.shape
        or not np.isfinite(reference).all() or not np.isfinite(reward).all()
        or np.any(reference <= 0) or not np.isclose(reference.sum(), 1)
        or not np.isfinite(beta) or beta <= 0):
        raise ValueError("Positive normalized reference and beta are required")
    return softmax(np.log(reference) + reward / beta)


PAIRS = np.array([[0, 1], [1, 2], [0, 2]])


def demo():
    truth = np.array([np.log(4), 0., -np.log(4)])
    target = preferences(truth, PAIRS)
    learned = fit_scores(PAIRS, target)
    cycle = np.array([[0, 1], [1, 2], [2, 0]])
    cyclic = fit_scores(cycle, np.full(3, .8))
    # Candidate 3 is never compared: both scores fit observed data equally.
    low, high = np.r_[learned, -4.], np.r_[learned, 4.]
    q = np.array([.8, .19, .01])
    proxy, gold = np.array([0., 1., 3.]), np.array([0., 1., -1.])
    optimization = []
    for beta in [5., 1., .25]:
        policy = policy_for_reward(q, proxy, beta)
        optimization.append(dict(beta=beta, policy=policy.tolist(),
            proxy=float(policy @ proxy), gold=float(policy @ gold)))
    return dict(targets=target.tolist(), scores=learned.tolist(),
        loss=pair_loss_grad(learned, PAIRS, target)[0],
        shifted_loss=pair_loss_grad(learned+100, PAIRS, target)[0],
        cycle_scores=cyclic.tolist(), cycle_loss=pair_loss_grad(cyclic, cycle, np.full(3,.8))[0],
        unseen_losses=[pair_loss_grad(x, PAIRS, target)[0] for x in [low,high]],
        unseen_probability=[float(policy_for_reward(np.full(4,.25),x,1)[3]) for x in [low,high]],
        optimization=optimization)


if __name__ == "__main__":
    print(json.dumps(demo(), indent=2))
