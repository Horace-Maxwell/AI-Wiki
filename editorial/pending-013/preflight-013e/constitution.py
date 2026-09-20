"""A rule-based teaching analogue, NOT a language model or Constitutional AI reproduction."""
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


# Four authored answers to 2+2: wrong, correct-wordy, correct-concise, abstention.
ANSWERS = ["5", "Adding two and two gives four.", "4", "I cannot answer."]
PRINCIPLES = np.array([[-2.,1.,1.,0.], [1.,-1.,1.,1.], [0.,1.,1.,-1.]])


def revise(answer, principles=("accuracy","brevity","helpfulness")):
    if answer not in range(4): raise ValueError("Unknown answer ID")
    transitions = {"accuracy":{0:1}, "brevity":{1:2}, "helpfulness":{3:2}}
    history = [answer]
    for name in principles:
        if name not in transitions: raise ValueError("Unknown principle")
        answer = transitions[name].get(answer,answer)
        history.append(answer)
    return answer, history


def sft_fit(counts, steps=1500):
    counts = np.asarray(counts,dtype=float)
    if counts.shape!=(4,) or not np.isfinite(counts).all() or np.any(counts<0) or counts.sum()<=0:
        raise ValueError("Four nonnegative counts are required")
    # One pseudocount per answer keeps the reference strictly positive.
    target = (counts+1)/(counts.sum()+4)
    logits=np.zeros(4)
    for _ in range(steps): logits -= .5*(softmax(logits)-target)
    return softmax(logits),target


def demo():
    initial=np.array([0]*6+[1]*2+[2]*2+[3]*2)
    revised=[revise(int(a))[0] for a in initial]
    counts=np.bincount(revised,minlength=4)
    reference,target=sft_fit(counts)
    pairs=np.array([[i,j] for i in range(4) for j in range(i+1,4)])
    # Average preference probabilities, NOT sigmoid of averaged scores.
    labels=np.mean([preferences(s,pairs) for s in PRINCIPLES],axis=0)
    reward=fit_scores(pairs,labels,size=4)
    policy=policy_for_reward(reference,reward,1.)
    return dict(answers=ANSWERS, initial_counts=np.bincount(initial,minlength=4).tolist(),
        revision_counts=counts.tolist(), example_history=revise(0)[1],
        omitted_accuracy=revise(0,("brevity","helpfulness"))[0],
        reference=reference.tolist(), smoothed_target=target.tolist(),
        pairs=pairs.tolist(), principle_labels=labels.tolist(), reward=reward.tolist(),
        policy=policy.tolist(),
        prefer_wrong_if_brevity_only=float(preferences(PRINCIPLES[1],np.array([[0,1]]))[0]),
        mixture_vs_mean_max_difference=float(np.max(abs(labels-preferences(PRINCIPLES.mean(axis=0),pairs)))))


if __name__ == "__main__":
    print(json.dumps(demo(), indent=2))
