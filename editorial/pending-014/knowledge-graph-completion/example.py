"""Original link-prediction protocol with a declared two-hop/count baseline.

Known positives filter evaluation only; no embedding or benchmark reproduction.
"""
import json
import math
from collections import Counter


def scores(train, head, relation, entities):
    edges = set(train)
    tails = Counter(t for _, r, t in edges if r == relation)
    forward = {}
    for h, r, t in edges:
        if r == relation:
            forward.setdefault(h, set()).add(t)
    paths = Counter(t for middle in forward.get(head, ()) for t in forward.get(middle, ()))
    return {e: paths[e] + 0.1*tails[e] for e in entities}


def rank(values, target, exclude=frozenset(), tie="realistic"):
    if target not in values or any(not math.isfinite(x) for x in values.values()):
        raise ValueError("Target and finite scores required")
    if tie not in {"optimistic", "pessimistic", "realistic"}:
        raise ValueError("Unknown tie convention")
    kept = {e: s for e, s in values.items() if e == target or e not in exclude}
    best = 1 + sum(s > kept[target] for s in kept.values())
    worst = sum(s >= kept[target] for s in kept.values())
    return best if tie == "optimistic" else worst if tie == "pessimistic" else (best+worst)/2


def evaluate(train, test, entities, known=None):
    train, test = set(train), list(test)
    if not test or set(test) & train:
        raise ValueError("Need nonempty test disjoint from training")
    if len(set(entities)) != len(entities) or any(h not in entities or t not in entities for h, _, t in train | set(test)):
        raise ValueError("Entity roster must be unique and cover all triples")
    known = set(known) if known is not None else train | set(test)
    raw, filtered = [], []
    for h, r, t in test:
        v = scores(train, h, r, entities)
        excluded = {tail for head, rel, tail in known if (head, rel) == (h, r)}
        raw.append(rank(v, t))
        filtered.append(rank(v, t, excluded))
    return dict(raw_ranks=raw, filtered_ranks=filtered,
                raw_mrr=sum(1/r for r in raw)/len(raw),
                filtered_mrr=sum(1/r for r in filtered)/len(filtered))


def corruptions(triple, entities, training):
    h, r, t = triple
    return sorted(({(e, r, t) for e in entities} | {(h, r, e) for e in entities}) - set(training) - {triple})


def demo():
    entities = list("abcdex")
    train = {("a", "r", "b"), ("b", "r", "d"), ("a", "r", "c"),
             ("c", "r", "e"), ("x", "r", "d")}
    test = [("a", "r", "e"), ("a", "r", "d")]
    out = evaluate(train, test, entities)
    out.update(scores=scores(train, "a", "r", entities),
               withheld_positive_can_be_negative=test[0] in corruptions(("a", "r", "b"), entities, train),
               all_tied_ranks={m: rank(dict.fromkeys(entities, 0), "a", tie=m)
                               for m in ["optimistic", "pessimistic", "realistic"]})
    return out


if __name__ == "__main__":
    print(json.dumps(demo(), indent=2))
