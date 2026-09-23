"""Original lexical expansion and a deliberately ambiguous query."""
import json
import math
import re
from collections import Counter

DOCS = ['Jaguar engine repair manual', 'Panthera onca habitat rainforest', 'Jaguar habitat rainforest conservation', 'Engine repair manual parts']


def terms(text):
    return Counter(re.findall(r'[a-z]+', text.lower()))


def cosine(a, b):
    na = math.sqrt(sum(x*x for x in a.values())); nb = math.sqrt(sum(x*x for x in b.values()))
    return sum(v*b.get(t, 0) for t, v in a.items())/(na*nb) if na*nb else 0.0


def rank(query, docs=DOCS):
    return sorted([(cosine(query, terms(d)), i) for i, d in enumerate(docs)], key=lambda x: (-x[0], x[1]))


def expand(query, added, weight):
    if not math.isfinite(weight) or weight < 0:
        raise ValueError('finite nonnegative weight')
    out = dict(query)
    for t, value in added.items():
        if not math.isfinite(value) or value < 0:
            raise ValueError('invalid term weight')
        out[t] = out.get(t, 0)+weight*value
    return out


def pseudo(query, depth=1, weight=1.0):
    if not isinstance(depth, int) or not 1 <= depth <= len(DOCS):
        raise ValueError('invalid feedback depth')
    chosen = rank(query)[:depth]; counts = Counter()
    for _, i in chosen:
        counts.update(terms(DOCS[i]))
    norm = sum(counts.values())
    return expand(query, {t: v/norm for t, v in counts.items()}, weight)


def recall(query, relevant=(1, 2), k=2):
    return len(set(i for _, i in rank(query)[:k]) & set(relevant))/len(relevant)


def demo():
    q = terms('jaguar')
    # Curated disambiguation for an animal information need, not an LLM output.
    dictionary = terms('panthera onca habitat rainforest')
    trials = [('original', q), ('curated', expand(q, dictionary, 1)), ('pseudo', pseudo(q, weight=4))]
    return dict(documents=DOCS, relevant=[1, 2], trials=[dict(name=n, weights=dict(v), ranking=rank(v), recall_at_2=recall(v)) for n, v in trials])


if __name__ == '__main__':
    print(json.dumps(demo(), allow_nan=False))
