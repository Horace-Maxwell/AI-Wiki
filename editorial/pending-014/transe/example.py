"""Original NumPy TransE experiment: L2 norm, full corruption pairs, projection.

Not the paper's stochastic sampling/validation protocol. Training fit only.
"""
import json
import numpy as np


def energy(E, R, triples):
    q = np.asarray(triples, dtype=int)
    if q.ndim != 2 or q.shape[1] != 3 or len(q) == 0:
        raise ValueError("Nonempty triples required")
    if (q < 0).any() or (q[:, [0, 2]] >= len(E)).any() or (q[:, 1] >= len(R)).any():
        raise ValueError("Triple index out of range")
    return np.linalg.norm(E[q[:, 0]]+R[q[:, 1]]-E[q[:, 2]], axis=1)


def pairs_for(train, n):
    known = set(map(tuple, train))
    pairs = []
    for h, r, t in sorted(known):
        negatives = ({(e, r, t) for e in range(n)} | {(h, r, e) for e in range(n)}) - known
        pairs.extend([((h, r, t), neg) for neg in sorted(negatives)])
    if not pairs:
        raise ValueError("No corruption pairs")
    return np.asarray(pairs, dtype=int)


def loss_grad(E, R, pairs, margin=0.5):
    if not np.isfinite(margin) or margin <= 0 or len(pairs) == 0:
        raise ValueError("Positive margin and nonempty pairs required")
    positive, negative = pairs[:, 0], pairs[:, 1]
    dp, dn = energy(E, R, positive), energy(E, R, negative)
    z = margin + dp-dn
    active = z > 0
    dE, dR = np.zeros_like(E), np.zeros_like(R)
    for sign, q, distances in [(1, positive, dp), (-1, negative, dn)]:
        delta = E[q[:, 0]]+R[q[:, 1]]-E[q[:, 2]]
        unit = np.divide(delta, distances[:, None], out=np.zeros_like(delta), where=distances[:, None] > 0)
        g = sign*unit*active[:, None]/len(pairs)
        np.add.at(dE, q[:, 0], g)
        np.add.at(dR, q[:, 1], g)
        np.add.at(dE, q[:, 2], -g)
    return float(np.maximum(z, 0).mean()), dE, dR


def normalize(E):
    lengths = np.linalg.norm(E, axis=1)
    if np.any(lengths == 0) or not np.isfinite(E).all():
        raise ValueError("Cannot normalize zero or nonfinite vectors")
    return E/lengths[:, None]


def train_model(seed=41, steps=600, dimension=8, rate=0.2):
    if steps < 0 or dimension < 1 or not np.isfinite(rate) or rate <= 0:
        raise ValueError("Invalid training parameters")
    train = [(0, 0, 1), (2, 0, 3), (4, 0, 5)]
    rng = np.random.default_rng(seed)
    width = 6/np.sqrt(dimension)
    E = normalize(rng.uniform(-width, width, (6, dimension)))
    R = normalize(rng.uniform(-width, width, (1, dimension)))
    pairs = pairs_for(train, len(E))
    initial = loss_grad(E, R, pairs)[0]
    for _ in range(steps):
        _, dE, dR = loss_grad(E, R, pairs)
        E = normalize(E-rate*dE)
        R = R-rate*dR
    return E, R, train, pairs, initial


def demo():
    E, R, train, pairs, initial = train_model()
    ranks = []
    for h, r, t in train:
        values = energy(E, R, [(h, r, e) for e in range(len(E))])
        ranks.append(int(1+np.sum(values < values[t])))
    midpoint = np.array([1., 0.]); left = np.array([1., 1.]); right = np.array([1., -1.])
    return dict(initial_loss=initial, final_loss=loss_grad(E, R, pairs)[0],
                corruption_pairs=len(pairs), training_tail_ranks=ranks,
                entity_norms=np.linalg.norm(E, axis=1).tolist(), relation_norm=float(np.linalg.norm(R)),
                two_tail_gap=float(np.linalg.norm(left-right)),
                sum_translation_errors=float(np.linalg.norm(midpoint-left)+np.linalg.norm(midpoint-right)))


if __name__ == "__main__":
    print(json.dumps(demo(), indent=2))
