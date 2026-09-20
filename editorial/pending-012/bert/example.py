"""Original corruption and NSP arithmetic; no pretrained BERT execution."""
import json
import math
import numpy as np


def corrupt(tokens, eligible, rng, rate=.15, vocabulary=10):
    tokens = np.asarray(tokens)
    eligible = np.asarray(eligible)
    if tokens.ndim != 1 or tokens.dtype.kind not in 'iu' or eligible.dtype != bool or eligible.shape != tokens.shape:
        raise ValueError('Integer token vector and matching boolean eligibility required')
    if vocabulary < 2 or not 0 <= rate <= 1 or ((tokens < 0) | (tokens >= vocabulary)).any():
        raise ValueError('Invalid vocabulary, rate or token')
    # Bernoulli selection is an explicit toy convention, not BERT generator rounding.
    selected = eligible & (rng.random(len(tokens)) < rate)
    draw = rng.random(len(tokens))
    masked = selected & (draw < .8)
    random = selected & (draw >= .8) & (draw < .9)
    result = tokens.copy()
    result[masked] = vocabulary  # separate MASK ID, never an ordinary replacement
    result[random] = rng.integers(vocabulary, size=int(random.sum()))
    labels = np.where(selected, tokens, -1)
    return result, labels, selected


def selected_loss(logits, labels):
    z, y = np.asarray(logits, float), np.asarray(labels)
    if z.ndim != 2 or y.shape != (len(z),) or y.dtype.kind not in 'iu' or not np.isfinite(z).all():
        raise ValueError('Finite logits and integer labels required')
    keep = y != -1
    if not keep.any() or (y[keep] < 0).any() or (y[keep] >= z.shape[1]).any():
        raise ValueError('At least one valid selected target required')
    v = z[keep];v = v-v.max(axis=1, keepdims=True)
    return float(np.mean(np.log(np.exp(v).sum(axis=1))-v[np.arange(len(v)), y[keep]]))


def nsp_distribution():
    # Uniform binary topics. Positive pairs match; random negatives can match too.
    joint = np.zeros((2, 2, 2))  # A, B, IsNext
    for a in range(2):
        joint[a, a, 1] += .25
        for b in range(2):
            joint[a, b, 0] += .125
    observed = joint.sum(axis=2)
    posterior = joint[:, :, 1]/observed
    accuracy = joint.max(axis=2).sum()
    loss = 0.
    for a, b, label in np.ndindex(joint.shape):
        if joint[a,b,label]:
            p = posterior[a,b] if label else 1-posterior[a,b]
            loss -= joint[a,b,label]*math.log(p)
    return joint, posterior, float(accuracy), loss


def demo():
    original=np.arange(20)%10
    eligible=np.ones(20,dtype=bool);eligible[[0,19]]=False
    values, labels, selected=corrupt(original,eligible,np.random.default_rng(23))
    _, posterior, accuracy, loss=nsp_distribution()
    return dict(original=original.tolist(), corrupted=values.tolist(), labels=labels.tolist(),
                selected=int(selected.sum()), selected_unchanged_probability=.1+.1/10,
                population_selected_rate=.15, population_mask_rate=.15*.8,
                nsp_posterior=posterior.tolist(), nsp_bayes_accuracy=accuracy,
                nsp_minimum_loss=loss, nsp_random_negative_same_topic=.5,
                scope='Bernoulli toy corruption; two-topic Bayes calculation, no natural-language inference')


if __name__=='__main__':
    print(json.dumps(demo(),indent=2))
