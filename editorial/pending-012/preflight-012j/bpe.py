"""Original character-BPE teaching model; no byte tokenizer or upstream code."""
from collections import Counter
import json

END = "</w>"


def symbols(word):
    if not word or any(c.isspace() for c in word) or END in word:
        raise ValueError("Supply one nonempty word without the reserved marker")
    return tuple(word) + (END,)


def merge(seq, pair):
    out, i = [], 0
    while i < len(seq):
        if tuple(seq[i:i + 2]) == pair:
            out.append("".join(pair))
            i += 2
        else:
            out.append(seq[i])
            i += 1
    return tuple(out)


def train(counts, steps):
    if not counts or not isinstance(steps, int) or steps < 0:
        raise ValueError("Need a corpus and a nonnegative merge budget")
    if any(not isinstance(v, int) or v <= 0 for v in counts.values()):
        raise ValueError("Word counts must be positive integers")
    corpus = {symbols(w): f for w, f in counts.items()}
    alphabet = set("".join(counts))
    rules, trace = [], []
    for _ in range(steps):
        pairs = Counter()
        before = sum(len(s) * f for s, f in corpus.items())
        for seq, freq in corpus.items():
            for pair in zip(seq, seq[1:]):
                pairs[pair] += freq
        if not pairs:
            break
        # Lexicographic tie-breaking is our explicit teaching convention.
        pair = min(pairs, key=lambda p: (-pairs[p], p))
        changed = Counter()
        for seq, freq in corpus.items():
            changed[merge(seq, pair)] += freq
        corpus = dict(changed)
        after = sum(len(s) * f for s, f in corpus.items())
        rules.append(pair)
        trace.append(dict(pair=list(pair), frequency=pairs[pair], before=before,
                          after=after, reduction=before - after))
    return rules, alphabet, trace


def encode(word, rules, alphabet):
    seq = symbols(word)
    if set(word) - alphabet:
        raise ValueError("Unseen character: this model has no byte fallback")
    ranks = {p: i for i, p in reversed(list(enumerate(rules)))}
    while True:
        candidates = [p for p in zip(seq, seq[1:]) if p in ranks]
        if not candidates:
            return seq
        seq = merge(seq, min(candidates, key=ranks.get))


def decode(pieces):
    joined = "".join(pieces)
    if not joined.endswith(END) or joined.count(END) != 1:
        raise ValueError("Need exactly one final word marker")
    return joined[:-len(END)]


def demo():
    counts = {"low": 5, "lower": 2, "newest": 6, "widest": 3}
    rules, alphabet, trace = train(counts, 8)
    _, _, overlap = train({"aaa": 1}, 1)
    return dict(corpus=counts, trace=trace,
                heldout={w: list(encode(w, rules, alphabet))
                         for w in ["lowest", "newer", "wider"]},
                overlap=overlap[0], initial_symbols=trace[0]["before"],
                final_symbols=trace[-1]["after"])


if __name__ == "__main__":
    print(json.dumps(demo(), ensure_ascii=False, indent=2))
