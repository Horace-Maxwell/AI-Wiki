"""Train DistMult and ComplEx scorers on opposite directed labels.

Full-batch regularized logistic teaching experiment, not either paper benchmark.
"""
import json
import numpy as np


def scores(E, R, triples, complex_model):
    q = np.asarray(triples, dtype=int)
    h, t = E[q[:, 0]], E[q[:, 2]]
    r = R[q[:, 1]]
    if not complex_model:
        return np.sum(h*r*t, axis=1)
    a, b = h[:, 0], h[:, 1]
    c, d = t[:, 0], t[:, 1]
    e, f = r[:, 0], r[:, 1]
    return np.sum(e*(a*c+b*d)+f*(a*d-b*c), axis=1)


def loss_grad(E, R, triples, labels, complex_model, ridge=0.01):
    q, y = np.asarray(triples, dtype=int), np.asarray(labels, dtype=float)
    if q.ndim != 2 or q.shape[1] != 3 or y.shape != (len(q),) or not len(q) or not np.isin(y, [-1, 1]).all():
        raise ValueError("Nonempty triples with signed labels required")
    if not np.isfinite(ridge) or ridge < 0 or not np.isfinite(E).all() or not np.isfinite(R).all():
        raise ValueError("Finite parameters and nonnegative ridge required")
    if (q < 0).any() or (q[:, [0, 2]] >= len(E)).any() or (q[:, 1] >= len(R)).any():
        raise ValueError("Triple index out of range")
    s = scores(E, R, q, complex_model)
    coefficient = -y*np.exp(-np.logaddexp(0, y*s))/len(y)
    dE, dR = ridge*E, ridge*R
    h, t, r = E[q[:, 0]], E[q[:, 2]], R[q[:, 1]]
    if complex_model:
        a, b = h[:, 0], h[:, 1]; c, d = t[:, 0], t[:, 1]; e, f = r[:, 0], r[:, 1]
        gh = np.stack([e*c+f*d, e*d-f*c], axis=1)
        gt = np.stack([e*a-f*b, e*b+f*a], axis=1)
        gr = np.stack([a*c+b*d, a*d-b*c], axis=1)
        coefficient = coefficient[:, None, None]
    else:
        gh, gt, gr = r*t, r*h, h*t
        coefficient = coefficient[:, None]
    np.add.at(dE, q[:, 0], coefficient*gh)
    np.add.at(dE, q[:, 2], coefficient*gt)
    np.add.at(dR, q[:, 1], coefficient*gr)
    loss = np.logaddexp(0, -y*s).mean()+ridge/2*(np.sum(E*E)+np.sum(R*R))
    return float(loss), dE, dR


def train_model(complex_model, seed=43, steps=1200, dimension=2):
    if steps < 0 or dimension < 1:
        raise ValueError("Invalid training parameters")
    triples = [(h, 0, t) for h in range(3) for t in range(3) if h != t]
    labels = np.array([1. if h < t else -1. for h, _, t in triples])
    rng = np.random.default_rng(seed)
    suffix = (2, dimension) if complex_model else (dimension,)
    E, R = rng.normal(0, .3, (3, *suffix)), rng.normal(0, .3, (1, *suffix))
    initial = loss_grad(E, R, triples, labels, complex_model)[0]
    for _ in range(steps):
        _, dE, dR = loss_grad(E, R, triples, labels, complex_model)
        E -= .4*dE; R -= .4*dR
    return E, R, triples, labels, initial


def demo():
    output = {}
    for complex_model in [False, True]:
        E, R, q, y, initial = train_model(complex_model)
        values = scores(E, R, q, complex_model)
        reverse = scores(E, R, [(t, r, h) for h, r, t in q], complex_model)
        output["complex" if complex_model else "distmult"] = dict(
            parameters=E.size+R.size, initial_loss=initial,
            final_loss=loss_grad(E, R, q, y, complex_model)[0],
            data_loss=float(np.logaddexp(0, -y*values).mean()),
            signed_accuracy=float(np.mean(y*values > 0)),
            scores=values.tolist(), maximum_direction_gap=float(np.max(np.abs(values-reverse))))
    return output


if __name__ == "__main__":
    print(json.dumps(demo(), indent=2))
