"""Trained finite two-token conditional generator, not BART or an LLM."""
import itertools
import json
import numpy as np


def softmax(x):
    x = np.asarray(x, float)
    e = np.exp(x-x.max(axis=-1, keepdims=True))
    return e/e.sum(axis=-1, keepdims=True)


def objective(logits, prior, target):
    # logits[z, position, vocabulary]; independence across positions is deliberate.
    w = np.asarray(logits, float); r = np.asarray(prior, float); y = np.asarray(target, int)
    if w.ndim != 3 or r.shape != (w.shape[0],) or y.shape != (w.shape[1],) or not np.isfinite(w).all() or not np.isfinite(r).all() or (r <= 0).any() or not np.isclose(r.sum(), 1) or (y < 0).any() or (y >= w.shape[2]).any():
        raise ValueError('invalid finite generator inputs')
    logp = w-w.max(axis=-1, keepdims=True)
    logp -= np.log(np.exp(logp).sum(axis=-1, keepdims=True))
    joint = np.log(r)+logp[:,np.arange(len(y)),y].sum(axis=1)
    maximum = joint.max(); log_likelihood = maximum+np.log(np.exp(joint-maximum).sum())
    posterior = np.exp(joint-log_likelihood)
    gradient = softmax(w)
    gradient[:,np.arange(len(y)),y] -= 1
    gradient *= posterior[:,None,None]
    return -float(log_likelihood), gradient, posterior


def sequence_distribution(logits, prior, mode='sequence'):
    if mode not in ['sequence', 'token']:
        raise ValueError('unknown marginalization')
    p = softmax(logits); r = np.asarray(prior, float)
    if r.shape != (p.shape[0],) or not np.isfinite(r).all() or (r < 0).any() or not np.isclose(r.sum(), 1):
        raise ValueError('normalized prior required')
    result = {}
    for y in itertools.product(range(p.shape[-1]), repeat=p.shape[1]):
        selected = p[:,np.arange(len(y)),y]
        value = r@selected.prod(axis=1) if mode=='sequence' else (r@selected).prod()
        result[''.join(map(str,y))] = float(value)
    return result


def train(steps=300, rate=.8):
    if not isinstance(steps,int) or steps < 0 or not np.isfinite(rate) or rate <= 0:
        raise ValueError('invalid training controls')
    # Two authored queries: Orion -> Tuesday/noon (00), Lyra -> Friday/dusk (11).
    priors = [[.9,.1],[.1,.9]]; targets = [[0,0],[1,1]]
    w = np.zeros((2,2,2)); history = []
    for step in range(steps+1):
        rows = [objective(w,r,y) for r,y in zip(priors,targets)]
        history.append(sum(row[0] for row in rows)/2)
        if step < steps:
            w -= rate*sum(row[1] for row in rows)/2
    return w, history


def demo():
    w, history = train()
    seq = sequence_distribution(w,[.5,.5]); token = sequence_distribution(w,[.5,.5],'token')
    orion = sequence_distribution(w,[.9,.1]); swapped = sequence_distribution(w,[.1,.9])
    return dict(loss=[history[0],history[-1]], token_probabilities=softmax(w).tolist(),
                ambiguous_sequence=seq, ambiguous_token=token, orion=orion, swapped=swapped,
                generated=max(orion,key=orion.get), vocabulary=[['Tuesday','Friday'],['noon','dusk']])


if __name__ == '__main__':
    print(json.dumps(demo(), allow_nan=False))
