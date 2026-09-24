"""Original UCT teaching game: take 1 or 2 stones; last move wins."""
from functools import lru_cache
import json
import math
import random


def legal(stones):
    return list(range(1, min(2, stones) + 1))


def rollout(stones, rng):
    """Result from the player-to-move perspective; terminal player has lost."""
    sign = 1
    while stones:
        stones -= rng.choice(legal(stones))
        sign = -sign
    return -sign


class Node:
    def __init__(self, stones):
        self.stones = stones
        self.visits = 0
        self.children = {}  # action -> [child node, edge count, edge value sum]


def simulate(node, rng, c, counts):
    if node.stones == 0:
        return -1.0
    unseen = [a for a in legal(node.stones) if a not in node.children]
    if unseen:
        action = rng.choice(unseen)
        child = Node(node.stones - action)
        node.children[action] = [child, 0, 0.0]
        counts['expanded_nodes'] += 1
        # Count every model action in selection/expansion and rollout separately.
        counts['tree_actions'] += 1
        remaining, sign = child.stones, 1
        while remaining:
            remaining -= rng.choice(legal(remaining))
            counts['rollout_actions'] += 1
            sign = -sign
        continuation = -sign
    else:
        scores = {a: edge[2]/edge[1] + c*math.sqrt(math.log(node.visits)/edge[1])
                  for a, edge in node.children.items()}
        best = max(scores.values())
        action = rng.choice([a for a in scores if scores[a] == best])
        child = node.children[action][0]
        counts['tree_actions'] += 1
        continuation = simulate(child, rng, c, counts)
    # The next player has the opposite payoff in this zero-sum terminal game.
    value = -continuation
    edge = node.children[action]
    edge[1] += 1
    edge[2] += value
    node.visits += 1
    return value


def search(stones, simulations, seed=0, c=1.4):
    if (not isinstance(stones, int) or stones < 1
            or not isinstance(simulations, int) or simulations < 1
            or c < 0 or not math.isfinite(c)):
        raise ValueError('Positive integer stones/budget and finite nonnegative c required.')
    root = Node(stones)
    rng = random.Random(seed)
    counts = dict(expanded_nodes=1, tree_actions=0, rollout_actions=0)
    for _ in range(simulations):
        simulate(root, rng, c, counts)
    # Most visits, then mean value, then smaller action; not UCT's selection score.
    action = max(root.children, key=lambda a: (root.children[a][1],
                 root.children[a][2]/root.children[a][1], -a))
    return dict(action=action, simulations=simulations, root_visits=root.visits,
                edges=[dict(action=a, visits=e[1], mean=e[2]/e[1])
                       for a,e in sorted(root.children.items())], **counts)


@lru_cache(None)
def exact_value(stones):
    """Independent exhaustive oracle, never called inside search."""
    return -1 if stones == 0 else max(-exact_value(stones-a) for a in legal(stones))


def experiment():
    rows = []
    for budget in (8, 32, 128):
        for seed in range(8):
            cases = []
            for stones in range(1, 13):
                result = search(stones, budget, seed)
                chosen_value = -exact_value(stones-result['action'])
                cases.append(dict(stones=stones, optimal=exact_value(stones),
                                  chosen_value=chosen_value, **result))
            rows.append(dict(seed=seed, budget=budget,
                             wrong_states=[r['stones'] for r in cases
                                           if r['chosen_value'] < r['optimal']], cases=cases))
    return rows


if __name__ == '__main__':
    print(json.dumps(experiment(), indent=2))
