"""Exact small-lattice unigram segmentation and fixed-vocabulary EM."""
import json
import math
import random


def validate(prob):
    if not prob or any(not x or not math.isfinite(p) or p <= 0 for x, p in prob.items()):
        raise ValueError("Nonempty pieces need finite positive probabilities")
    if not math.isclose(sum(prob.values()), 1.0, abs_tol=1e-12):
        raise ValueError("Piece probabilities must sum to one")


def lattice(text, prob, alpha=1.0):
    validate(prob)
    if not math.isfinite(alpha) or alpha <= 0:
        raise ValueError("Need a finite positive sampling exponent")
    edges = [[] for _ in range(len(text) + 1)]
    for i in range(len(text)):
        for piece, p in prob.items():
            if text.startswith(piece, i):
                edges[i].append((i + len(piece), piece, p ** alpha))
    return edges


def forward_backward(text, prob, alpha=1.0):
    edges = lattice(text, prob, alpha)
    n = len(text)
    f, b = [0.0] * (n + 1), [0.0] * (n + 1)
    f[0], b[n] = 1.0, 1.0
    for i in range(n):
        for j, _, weight in edges[i]:
            f[j] += f[i] * weight
    for i in range(n - 1, -1, -1):
        b[i] = sum(weight * b[j] for j, _, weight in edges[i])
    if f[n] <= 0:
        raise ValueError("No path, or probability underflow: use log space for long text")
    return edges, f, b


def viterbi(text, prob):
    edges = lattice(text, prob)
    best = [(-math.inf, ()) for _ in range(len(text) + 1)]
    best[0] = (0.0, ())
    for i, row in enumerate(edges):
        for j, piece, p in row:
            score = best[i][0] + math.log(p)
            if score > best[j][0]:
                best[j] = (score, best[i][1] + (piece,))
    if not math.isfinite(best[-1][0]):
        raise ValueError("No complete segmentation")
    return best[-1]


def expected_counts(text, prob):
    edges, f, b = forward_backward(text, prob)
    counts = dict.fromkeys(prob, 0.0)
    for i, row in enumerate(edges):
        for j, piece, weight in row:
            counts[piece] += f[i] * weight * b[j] / f[-1]
    return counts, math.log(f[-1])


def em_step(corpus, prob):
    if not corpus or any(not x or not isinstance(w, int) or w <= 0 for x, w in corpus.items()):
        raise ValueError("Need nonempty strings and positive integer counts")
    total = dict.fromkeys(prob, 0.0)
    for text, freq in corpus.items():
        counts, _ = expected_counts(text, prob)
        for piece in prob:
            total[piece] += freq * counts[piece]
    # This teaching EM keeps all pieces active; unused candidates must be removed explicitly.
    if min(total.values()) <= 0:
        raise ValueError("A vocabulary piece never occurs in this corpus")
    mass = sum(total.values())
    return {piece: count / mass for piece, count in total.items()}


def sample(text, prob, rng, alpha=1.0):
    edges, _, b = forward_backward(text, prob, alpha)
    i, pieces = 0, []
    while i < len(text):
        options = [(j, piece, weight * b[j]) for j, piece, weight in edges[i] if b[j] > 0]
        threshold = rng.random() * sum(w for _, _, w in options)
        selected = options[-1]
        for choice in options:
            threshold -= choice[2]
            if threshold < 0:
                selected = choice
                break
        i, piece, _ = selected
        pieces.append(piece)
    return tuple(pieces)


def demo():
    p = {"a": .4, "b": .3, "ab": .3}
    counts, log_z = expected_counts("ab", p)
    trained = p.copy()
    corpus = {"ab": 4, "a": 2, "b": 1, "aba": 2}
    losses = []
    for step in range(21):
        losses.append(-sum(f * expected_counts(x, trained)[1] for x, f in corpus.items()))
        if step < 20:
            trained = em_step(corpus, trained)
    rng = random.Random(7)
    draws = [sample("ab", p, rng) for _ in range(2000)]
    return dict(probabilities=p, marginal=math.exp(log_z),
                best=list(viterbi("ab", p)[1]), expected=counts,
                posterior_ab=.3 / math.exp(log_z),
                sample_ab_fraction=draws.count(("ab",)) / len(draws),
                temperature_posteriors={str(a): .3 ** a / (.3 ** a + .12 ** a)
                                        for a in [.5, 1., 2.]},
                corpus=corpus, training_nll=losses, trained=trained)


if __name__ == "__main__":
    print(json.dumps(demo(), ensure_ascii=False, indent=2))
