"""Original three-response preference-to-policy loop; exact expectations, not PPO."""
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


def objective_grad(logits, reference, reward, beta):
    # Validation and oracle share the same domain, not the optimizer.
    policy_for_reward(reference, reward, beta)
    p = softmax(logits)
    logp = logits - np.logaddexp.reduce(logits)
    advantage = reward - beta * (logp - np.log(reference))
    value = p @ advantage
    return float(value), p * (advantage - value)


def train_policy(reference, reward, beta, steps=3000):
    logits = np.log(reference)
    trace = []
    for step in range(steps+1):
        value, gradient = objective_grad(logits, reference, reward, beta)
        if step % 300 == 0: trace.append([step, value])
        if step < steps: logits += .3 * gradient
    return softmax(logits), trace


def demo():
    reference = np.array([.6, .3, .1])
    # Authored fractional preference frequencies, not collected human labels.
    targets = np.array([.8, .8, 16/17])
    reward = fit_scores(PAIRS, targets)
    results = []
    for beta in [2., 1., .5]:
        policy, trace = train_policy(reference, reward, beta)
        oracle = policy_for_reward(reference, reward, beta)
        results.append(dict(beta=beta, policy=policy.tolist(), oracle=oracle.tolist(),
            max_error=float(np.max(abs(policy-oracle))),
            expected_reward=float(policy@reward),
            kl=float(policy@np.log(policy/reference)), trace=trace))
    return dict(reference=reference.tolist(), targets=targets.tolist(),
        learned_reward=reward.tolist(), results=results)


if __name__ == "__main__":
    print(json.dumps(demo(), indent=2))
