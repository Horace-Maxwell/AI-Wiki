"""Original tabular DPO with synthetic fractional labels and an exact oracle."""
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


def dpo_loss_grad(logits, reference, beta, pairs, targets):
    policy_for_reward(reference, np.zeros_like(reference), beta)
    # log-softmax normalization cancels from each pairwise log ratio.
    implicit = beta * (np.asarray(logits) - np.log(reference))
    loss, grad = pair_loss_grad(implicit, pairs, targets)
    return loss, beta * grad


def train(reference, beta, pairs, targets, steps=3000):
    logits = np.log(reference)
    trace = []
    for step in range(steps+1):
        loss, gradient = dpo_loss_grad(logits, reference, beta, pairs, targets)
        if step % 300 == 0: trace.append([step,loss])
        if step < steps: logits -= .5 * gradient
    return softmax(logits), logits, trace


def demo():
    reference = np.array([.5,.3,.2]); beta = .7
    truth = np.array([np.log(4),0.,-np.log(4)])
    target = preferences(truth, PAIRS)
    policy, logits, trace = train(reference,beta,PAIRS,target)
    oracle = policy_for_reward(reference,truth,beta)
    implicit = beta*np.log(policy/reference)
    # Unobserved response: its raw logit gets no update, its probability can move.
    ref4 = np.array([.4,.25,.15,.2])
    p4, l4, _ = train(ref4,beta,PAIRS,target)
    return dict(reference=reference.tolist(), beta=beta, targets=target.tolist(),
        policy=policy.tolist(), oracle=oracle.tolist(),
        max_error=float(np.max(abs(policy-oracle))),
        implicit_reward=implicit.tolist(),
        recovered_preferences=preferences(implicit,PAIRS).tolist(),trace=trace,
        unseen_raw_logit_change=float(l4[3]-np.log(ref4[3])),
        unseen_probability_before=float(ref4[3]),unseen_probability_after=float(p4[3]))


if __name__ == "__main__":
    print(json.dumps(demo(), indent=2))
