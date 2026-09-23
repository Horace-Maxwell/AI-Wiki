"""Original finite replay buffer: scalar teaching transitions, standard library."""
from dataclasses import dataclass
from collections import Counter
import random
import math


def integer(value, minimum=0):
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ValueError('Expected an integer within the documented range')
    return value


@dataclass(frozen=True)
class Transition:
    identity: int
    state: int
    action: int
    reward: float
    next_state: int
    terminated: bool
    truncated: bool = False

    def __post_init__(self):
        for v in [self.identity, self.state, self.action, self.next_state]:
            integer(v)
        if not math.isfinite(self.reward) or type(self.terminated) is not bool or type(self.truncated) is not bool:
            raise ValueError('Finite reward and explicit boolean flags required')


class Replay:
    def __init__(self, capacity):
        self.capacity = integer(capacity, 1)
        self.rows = [None] * self.capacity
        self.cursor, self.size = 0, 0

    def add(self, row):
        if not isinstance(row, Transition):
            raise ValueError('Use an immutable Transition')
        self.rows[self.cursor] = row
        self.cursor = (self.cursor + 1) % self.capacity
        self.size = min(self.capacity, self.size + 1)

    def chronological(self):
        start = self.cursor if self.size == self.capacity else 0
        return [self.rows[(start + i) % self.capacity] for i in range(self.size)]

    def sample(self, batch_size, rng, replace=True):
        b = integer(batch_size, 1)
        if not self.size or type(replace) is not bool or (not replace and b > self.size):
            raise ValueError('Cannot sample the requested batch from valid entries')
        indices = [rng.randrange(self.size) for _ in range(b)] if replace else rng.sample(range(self.size), b)
        return [self.rows[i] for i in indices]


def demo():
    replay = Replay(3)
    trace = []
    for i in range(5):
        replay.add(Transition(i, i, i % 2, float(i), i + 1, False, i == 4))
        trace.append(dict(inserted=i, next_write=replay.cursor, size=replay.size,
                          chronological=[r.identity for r in replay.chronological()]))
    rng = random.Random(17)
    draws = [r.identity for r in replay.sample(12000, rng)]
    counts = Counter(draws)
    batches = [[r.identity for r in replay.sample(3, rng)] for _ in range(6000)]
    duplicate_fraction = sum(len(set(b)) < len(b) for b in batches) / len(batches)
    unique = [r.identity for r in replay.sample(3, random.Random(17), replace=False)]
    return dict(capacity=3, trace=trace, counts=dict(sorted(counts.items())),
                uniform_probability=1 / 3, duplicate_probability=1 - 6 / 27,
                measured_duplicate_fraction=duplicate_fraction, without_replacement=unique,
                kept_reward_mean=sum(r.reward for r in replay.chronological()) / 3,
                all_five_reward_mean=2., last_row_truncated=replay.chronological()[-1].truncated)


if __name__ == '__main__':
    import json
    print(json.dumps(demo(), indent=2, allow_nan=False))
