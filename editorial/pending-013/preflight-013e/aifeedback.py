"""Authored synthetic judge: order bias, style bias and two reward routes; no AI calls."""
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


def ordered_preference(left_score, right_score, position_bias=1.2):
    return float(sigmoid(left_score-right_score+position_bias))


def symmetrized(left_score,right_score,position_bias=1.2):
    ab=ordered_preference(left_score,right_score,position_bias)
    ba=ordered_preference(right_score,left_score,position_bias)
    return (ab+1-ba)/2


def direct_reward(score_logits):
    # Teaching analogue of normalized probabilities of rating categories 1..10.
    probabilities=softmax(score_logits)
    if len(probabilities)!=10:raise ValueError("Ten rating logits are required")
    mean=float(probabilities@np.arange(1,11))
    return 2*(mean-1)/9-1


def demo():
    utility=np.array([1.,.4,-.5])
    style_bonus=np.array([0.,0.,1.5])
    judged=utility+style_bonus
    original=np.array([ordered_preference(judged[i],judged[j]) for i,j in PAIRS])
    balanced=np.array([symmetrized(judged[i],judged[j]) for i,j in PAIRS])
    reward=fit_scores(PAIRS,balanced)
    reference=np.array([.4,.4,.2])
    distilled=policy_for_reward(reference,reward,.7)
    centers=np.array([8.,6.,8.])
    direct=np.array([direct_reward(-.5*(np.arange(1,11)-c)**2) for c in centers])
    online=policy_for_reward(reference,direct,.7)
    return dict(utility=utility.tolist(), style_bonus=style_bonus.tolist(),
        unbalanced=original.tolist(), balanced=balanced.tolist(),
        # A tie is not an agreement with a strict underlying utility order.
        strict_agreements=int(np.sum(balanced>.5)), comparisons=len(PAIRS),
        learned_reward=reward.tolist(), distilled_policy=distilled.tolist(),
        direct_scores=direct.tolist(), direct_policy=online.tolist(),
        reference_utility=float(reference@utility),
        distilled_utility=float(distilled@utility), direct_utility=float(online@utility),
        note="Rewards have different scales; equal beta is not a controlled method comparison.")


if __name__ == "__main__":
    print(json.dumps(demo(), indent=2))
