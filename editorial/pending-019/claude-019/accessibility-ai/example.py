# Toy: word error rate for typical and atypical speech, and what a few
# enrolment utterances per speaker can change. All speakers, phrases and
# "recognisers" are synthetic; nothing here is a real ASR system.
import numpy as np

rng = np.random.default_rng(2107)

WORDS = ("turn on off the kitchen bedroom lights fan music volume up down "
         "please call my sister open door close blinds set alarm for seven "
         "nine am pm water plants read message").split()
TEMPLATES = [
    ["turn", "on", "the", "R", "D"], ["turn", "off", "the", "R", "D"],
    ["volume", "U"], ["please", "call", "my", "sister"],
    ["open", "the", "door"], ["close", "the", "blinds"],
    ["set", "alarm", "for", "T", "M"], ["water", "the", "plants"],
    ["read", "my", "message"], ["play", "music"],
]
FILL = {"R": ["kitchen", "bedroom"], "D": ["lights", "fan"], "U": ["up", "down"],
        "T": ["seven", "nine"], "M": ["am", "pm"]}


def phrase():
    t = TEMPLATES[rng.integers(len(TEMPLATES))]
    return [FILL[w][rng.integers(2)] if w in FILL else w for w in t]


def align(ref, hyp):
    """Levenshtein alignment; returns (S, D, I, pairs of (ref, hyp) substitutions)."""
    n, m = len(ref), len(hyp)
    C = np.zeros((n + 1, m + 1), dtype=int)
    C[:, 0], C[0, :] = np.arange(n + 1), np.arange(m + 1)
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            C[i, j] = min(C[i - 1, j - 1] + (ref[i - 1] != hyp[j - 1]),
                          C[i - 1, j] + 1, C[i, j - 1] + 1)
    i, j, S, D, I, subs = n, m, 0, 0, 0, []
    while i > 0 or j > 0:
        if i > 0 and j > 0 and C[i, j] == C[i - 1, j - 1] + (ref[i - 1] != hyp[j - 1]):
            if ref[i - 1] != hyp[j - 1]:
                S += 1
                subs.append((ref[i - 1], hyp[j - 1]))
            i, j = i - 1, j - 1
        elif i > 0 and C[i, j] == C[i - 1, j] + 1:
            D, i = D + 1, i - 1
        else:
            I, j = I + 1, j - 1
    return S, D, I, subs


def wer(pairs):
    errs = sum(sum(align(r, h)[:3]) for r, h in pairs)
    return errs / sum(len(r) for r, _ in pairs)


def make_speaker(atypical):
    # A speaker's errors = a fixed, speaker-specific confusion table (systematic part)
    # plus random substitutions, deletions and insertions (unsystematic part).
    sev = rng.uniform(0.15, 0.6) if atypical else rng.uniform(0.0, 0.04)
    n_conf = rng.integers(6, 12) if atypical else 1
    victims = rng.choice(WORDS + ["play"], size=n_conf, replace=False)
    confusion = {w: "x" + w[::-1] for w in victims}  # a word the base model hears instead
    return {"sev": sev, "conf": confusion, "rand": 0.03 + (0.12 * sev if atypical else 0.0)}


def recognise(spk, ref):
    hyp = []
    for w in ref:
        u = rng.random()
        if w in spk["conf"] and rng.random() < 0.5 + spk["sev"]:
            hyp.append(spk["conf"][w])
        elif u < spk["rand"] * 0.5:
            hyp.append(WORDS[rng.integers(len(WORDS))])
        elif u < spk["rand"] * 0.8:
            continue
        else:
            hyp.append(w)
        if rng.random() < spk["rand"] * 0.2:
            hyp.append("uh")
    return hyp


def adapt(spk, k):
    """Learn a per-speaker correction table from k enrolment utterances (toy 'personalisation')."""
    counts = {}
    for _ in range(k):
        ref = phrase()
        for r, h in align(ref, recognise(spk, ref))[3]:
            counts[(h, r)] = counts.get((h, r), 0) + 1
    table = {}
    for (h, r), c in counts.items():
        if c >= 2 and c == max(v for (h2, _), v in counts.items() if h2 == h):
            table[h] = r
    return table


def raw_test(spk, n=40):
    refs = [phrase() for _ in range(n)]
    return [(r, recognise(spk, r)) for r in refs]


def corrected(raw, table):
    return [(r, [table.get(w, w) for w in h]) for r, h in raw]


ref = "turn on the kitchen lights".split()
hyp = "turn the kitchen lice uh".split()
S, D, I, _ = align(ref, hyp)
print("hand check: ref=%r hyp=%r" % (" ".join(ref), " ".join(hyp)))
print("  S=%d D=%d I=%d N=%d  WER=%.2f" % (S, D, I, len(ref), (S + D + I) / len(ref)))

typical = [make_speaker(False) for _ in range(20)]
atypical = [make_speaker(True) for _ in range(20)]
ks = [0, 5, 10, 25, 50]
res = {}
for name, group in (("typical", typical), ("atypical", atypical)):
    res[name] = {k: [] for k in ks}
    for spk in group:
        raw = raw_test(spk)  # the same 40 test phrases are reused for every k
        for k in ks:
            res[name][k].append(corrected(raw, adapt(spk, k) if k else {}))

print()
print("base recogniser, no adaptation (20 speakers per group, 40 test phrases each):")
for name in ("typical", "atypical"):
    per = np.array([wer(p) for p in res[name][0]])
    pooled = wer([x for p in res[name][0] for x in p])
    print("  %-8s pooled WER %.3f  median per-speaker %.3f  worst %.3f  speakers >10%%: %d/20"
          % (name, pooled, np.median(per), per.max(), int(np.sum(per > 0.10))))
both = wer([x for g in ("typical", "atypical") for p in res[g][0] for x in p])
print("  all 40 speakers pooled WER %.3f (one number hides the gap)" % both)

print()
print("toy per-speaker adaptation: k enrolment phrases -> correction table")
print("   k   typical median  atypical median  atypical worst  atypical >10%")
for k in ks:
    t = np.array([wer(p) for p in res["typical"][k]])
    a = np.array([wer(p) for p in res["atypical"][k]])
    print("  %2d   %.3f           %.3f            %.3f           %2d/20"
          % (k, np.median(t), np.median(a), a.max(), int(np.sum(a > 0.10))))
a0 = np.median([wer(p) for p in res["atypical"][0]])
a50 = np.median([wer(p) for p in res["atypical"][50]])
a5 = np.median([wer(p) for p in res["atypical"][5]])
print("  atypical median: relative reduction %.0f%% at k=50; k=5 gives %.0f%% of that reduction"
      % (100 * (a0 - a50) / a0, 100 * (a0 - a5) / (a0 - a50)))
