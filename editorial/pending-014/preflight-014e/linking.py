"""Authored alias/TF-IDF linking baseline, not BLINK or a NIL classifier.

Mention spans are given. Threshold abstention does not prove out-of-KB status.
"""
import json
import math
import re
from collections import Counter


def tokens(text):
    return re.findall(r"[a-z]+", text.casefold())


def fit(descriptions):
    if not descriptions:
        raise ValueError("Need entity descriptions")
    counts = {e: Counter(tokens(text)) for e, text in descriptions.items()}
    df = Counter(w for c in counts.values() for w in c)
    idf = {w: math.log((1 + len(counts)) / (1 + d)) + 1 for w, d in df.items()}

    def vector(text_counts):
        v = {w: c * idf[w] for w, c in text_counts.items() if w in idf}
        norm = math.sqrt(sum(x*x for x in v.values()))
        return {w: x/norm for w, x in v.items()} if norm else {}
    return idf, {e: vector(c) for e, c in counts.items()}


def rank(mention, context, aliases, model, prior_weight=0.15):
    if not math.isfinite(prior_weight) or not 0 <= prior_weight <= 1:
        raise ValueError("Prior weight must lie in [0,1]")
    idf, entities = model
    candidates = aliases.get(mention.casefold(), {})
    if not candidates:
        return []
    if any(e not in entities or not math.isfinite(c) or c <= 0 for e, c in candidates.items()):
        raise ValueError("Positive alias counts and known entity descriptions required")
    counts = Counter(tokens(context))
    v = {w: c*idf[w] for w, c in counts.items() if w in idf}
    norm = math.sqrt(sum(x*x for x in v.values()))
    v = {w: x/norm for w, x in v.items()} if norm else {}
    total = sum(candidates.values())
    scores = [(e, (1-prior_weight)*sum(x*entities[e].get(w, 0) for w, x in v.items())
               + prior_weight*c/total) for e, c in candidates.items()]
    return sorted(scores, key=lambda row: (-row[1], row[0]))


def decide(scores, threshold=0.35, margin=0.08):
    if not math.isfinite(threshold) or not math.isfinite(margin) or margin < 0:
        raise ValueError("Finite threshold and nonnegative margin required")
    if not scores:
        return None, "no-candidate"
    ordered = sorted(scores, key=lambda row: (-row[1], row[0]))
    if any(not math.isfinite(s) for _, s in ordered):
        raise ValueError("Scores must be finite")
    gap = ordered[0][1]-ordered[1][1] if len(ordered) > 1 else math.inf
    if ordered[0][1] < threshold or gap < margin:
        return None, "abstain"
    return ordered[0][0], "linked"


def demo():
    descriptions = {"planet": "planet orbit sun space", "metal": "metal liquid element toxic",
                    "messenger": "roman god winged messenger"}
    aliases = {"mercury": {"planet": 60, "metal": 30, "messenger": 10}, "水星": {"planet": 5}}
    model = fit(descriptions)
    contexts = ["orbit planet sun", "toxic liquid metal", "winged roman god", "unknown news"]
    results = []
    for context in contexts:
        scores = rank("Mercury", context, aliases, model)
        entity, reason = decide(scores)
        results.append(dict(context=context, scores=scores, entity=entity, reason=reason))
    truncated = {"mercury": {"planet": 60, "messenger": 10}}
    return dict(results=results, missing_alias=decide(rank("Vulcan", "planet", aliases, model)),
                removed_gold=decide(rank("Mercury", "toxic liquid metal", truncated, model)),
                scope="Synthetic descriptions and counts; thresholds not calibrated probabilities")


if __name__ == "__main__":
    print(json.dumps(demo(), indent=2))
