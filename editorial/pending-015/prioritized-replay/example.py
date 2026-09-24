"""Original scalar sum tree and finite prioritized replay with explicit IS conventions."""
import math
import random
from collections import Counter


def integer(x, minimum=0):
    if isinstance(x, bool) or not isinstance(x, int) or x < minimum:
        raise ValueError('Integer in range required')
    return x


class SumTree:
    def __init__(self, capacity):
        self.capacity = integer(capacity, 1)
        self.base = 1 << (self.capacity - 1).bit_length()
        self.nodes = [0.] * (2 * self.base)

    def set_many(self, indices, values):
        indices, values = list(indices), list(values)
        if len(indices) != len(values):
            raise ValueError('Equal lengths required')
        replacements = {}
        for i, v in zip(indices, values):
            i = integer(i)
            if i >= self.capacity or not math.isfinite(v) or v < 0:
                raise ValueError('Valid index and nonnegative finite mass required')
            replacements[i] = float(v)  # Last occurrence wins, explicitly.
        # Validate the final affected paths before committing any mutation.
        pending = {self.base + i: v for i, v in replacements.items()}
        frontier = set(pending)
        while frontier and frontier != {1}:
            parents = {j // 2 for j in frontier if j > 1}
            for j in parents:
                value = pending.get(2 * j, self.nodes[2 * j]) + pending.get(2 * j + 1, self.nodes[2 * j + 1])
                if not math.isfinite(value):
                    raise ValueError('Finite tree sums required')
                pending[j] = value
            frontier = parents
        for j, value in pending.items():
            self.nodes[j] = value

    @property
    def total(self):
        return self.nodes[1]

    def find(self, value):
        if not math.isfinite(value) or not 0 <= value < self.total:
            raise ValueError('Query must lie in [0,total)')
        j = 1
        while j < self.base:
            left = 2 * j
            if value < self.nodes[left]:
                j = left
            else:
                value -= self.nodes[left]
                j = left + 1
        return j - self.base


class PrioritizedReplay:
    def __init__(self, capacity, alpha=1., epsilon=.1):
        if not math.isfinite(alpha) or not 0 <= alpha <= 1 or not math.isfinite(epsilon) or epsilon <= 0:
            raise ValueError('alpha in [0,1] and positive epsilon required')
        self.tree = SumTree(capacity)
        self.capacity, self.alpha, self.epsilon = capacity, alpha, epsilon
        self.rows, self.raw = [None] * capacity, [0.] * capacity
        self.size, self.cursor = 0, 0

    def add(self, record, error=None):
        priority = max(self.raw) if self.size else 1.
        if error is not None:
            if not math.isfinite(error):
                raise ValueError('Finite TD error required')
            priority = abs(error) + self.epsilon
        if not math.isfinite(priority):
            raise ValueError('Finite raw priority required')
        i = self.cursor
        self.tree.set_many([i], [priority ** self.alpha])
        self.rows[i], self.raw[i] = record, priority
        self.size = min(self.size + 1, self.capacity)
        self.cursor = (i + 1) % self.capacity

    def probabilities(self):
        if not self.size:
            raise ValueError('Empty replay')
        ps = [self.tree.nodes[self.tree.base + i] / self.tree.total for i in range(self.size)]
        if any(p <= 0 or not math.isfinite(p) for p in ps):
            raise ValueError('Probability dynamic range is not representable')
        return ps

    def weights(self, beta=1., normalize=False):
        if not math.isfinite(beta) or not 0 <= beta <= 1 or type(normalize) is not bool:
            raise ValueError('Invalid beta or normalization flag')
        ps = self.probabilities()
        try:
            raw = [(self.size * p) ** (-beta) for p in ps]
        except OverflowError as error:
            raise ValueError('Importance weights are not representable') from error
        if not all(math.isfinite(w) for w in raw):
            raise ValueError('Importance weights are not representable')
        scale = max(raw) if normalize else 1.
        return [w / scale for w in raw]

    def sample(self, batch_size, rng):
        integer(batch_size, 1)
        ps, weights = self.probabilities(), self.weights()
        ids = [self.tree.find(rng.random() * self.tree.total) for _ in range(batch_size)]
        return [(i, self.rows[i], ps[i], weights[i]) for i in ids]

    def update_errors(self, indices, errors):
        indices, errors = list(indices), list(errors)
        if len(indices) != len(errors):
            raise ValueError('Equal lengths required')
        updates = {}
        for i, error in zip(indices, errors):
            i = integer(i)
            if i >= self.size or not math.isfinite(error):
                raise ValueError('Invalid retained index or TD error')
            priority = abs(error) + self.epsilon
            if not math.isfinite(priority):
                raise ValueError('Finite raw priority required')
            updates[i] = priority
        self.tree.set_many(updates.keys(), [v ** self.alpha for v in updates.values()])
        for i, value in updates.items():
            self.raw[i] = value


def demo():
    replay = PrioritizedReplay(3)
    for i, error in enumerate([.9, 1.9, 3.9]):
        replay.add(i, error)
    p, w, normalized = replay.probabilities(), replay.weights(), replay.weights(normalize=True)
    gradient = [-2., 1., 4.]
    counts = Counter(row[0] for row in replay.sample(14000, random.Random(7)))
    old = dict(probabilities=p, raw_weights=w, normalized_weights=normalized,
               uniform_gradient=sum(gradient) / 3,
               prioritized_gradient=sum(a * b for a, b in zip(p, gradient)),
               corrected_gradient=sum(a * b * c for a, b, c in zip(p, w, gradient)),
               max_normalized_gradient=sum(a * b * c for a, b, c in zip(p, normalized, gradient)))
    replay.update_errors([1, 1], [2.9, 6.9])
    updated = replay.probabilities()
    replay.add(3)
    return dict(initial=old, counts=dict(sorted(counts.items())), after_duplicate_update=updated,
                after_overwrite_rows=replay.rows, after_overwrite_probabilities=replay.probabilities(),
                duplicate_protocol='last error wins', scope='Fixed-buffer gradient arithmetic; raw beta1 weights recover its uniform mean, global max normalization rescales it.')


if __name__ == '__main__':
    import json
    print(json.dumps(demo(), indent=2, allow_nan=False))
