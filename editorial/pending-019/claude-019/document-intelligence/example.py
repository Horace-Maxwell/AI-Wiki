# Field extraction from synthetic "invoices": words with x/y positions from a fake OCR step.
# Compare a text-only extractor with one that uses layout, score fields, and route
# low-confidence fields to human review. All documents are invented.
import re
import numpy as np

rng = np.random.default_rng(2019)
FIELDS = ["invoice_no", "date", "total"]
KEYS = {"invoice_no": ["Invoice No:", "Inv #"], "date": ["Date:", "Issued:"], "total": ["Total:", "Amount Due:"]}
DISTRACT = {"po": "PO No:", "due": "Due:", "sub": "Subtotal:"}
TYPE = {"invoice_no": r"^\d{6}$", "date": r"^\d{4}-\d{2}-\d{2}$", "total": r"^\d+\.\d{2}$"}
LETTER = {"0": "O", "1": "l", "5": "S", "8": "B"}  # breaks the field's shape
DIGIT = {"3": "8", "8": "3", "1": "7", "7": "1", "5": "6", "6": "5"}  # keeps the shape


def ocr(text):
    """Fake OCR: sometimes swaps one look-alike character; confidence is noisy."""
    if rng.random() < 0.08:
        table, conf = (LETTER, rng.uniform(0.40, 0.90)) if rng.random() < 0.5 else (DIGIT, rng.uniform(0.55, 0.95))
        spots = [i for i, ch in enumerate(text) if ch in table]
        if spots:
            i = spots[rng.integers(len(spots))]
            return text[:i] + table[text[i]] + text[i + 1:], conf
    return text, rng.uniform(0.75, 1.00)


def make_invoice():
    gold = {"invoice_no": "%06d" % rng.integers(10**5, 10**6),
            "date": "2025-%02d-%02d" % (rng.integers(1, 13), rng.integers(1, 29)),
            "total": "%d.%02d" % (rng.integers(100, 5000), rng.integers(0, 100))}
    other = {"po": "%06d" % rng.integers(10**5, 10**6), "due": "2025-%02d-%02d" % (rng.integers(1, 13), rng.integers(1, 29)),
             "sub": "%d.%02d" % (rng.integers(50, 4000), rng.integers(0, 100))}
    style = rng.integers(3)  # 0: value right of key, 1: keys in a header row with values below, 2: unseen key words
    pairs = [(KEYS[f][int(rng.integers(2))], gold[f]) for f in FIELDS] + [(DISTRACT[k], other[k]) for k in other]
    if style == 2:
        pairs[0] = ("Ref:", gold["invoice_no"])
    order = rng.permutation(len(pairs))
    words = [("ACME", 40, 20, 1.0), ("Supplies", 120, 20, 1.0)]
    for slot, j in enumerate(order):
        key, val = pairs[j]
        jx, jy = rng.normal(0, 3, 2)
        t, c = ocr(val)
        if style == 1:
            x, y = 40 + 130 * (slot % 3), 80 + 70 * (slot // 3)
            words += [(key, x + jx, y + jy, 1.0), (t, x + jx, y + 25 + jy, c)]
        else:
            x, y = 40 + 260 * (slot % 2), 80 + 30 * (slot // 2)
            words += [(key, x + jx, y + jy, 1.0), (t, x + 110 + jx, y + jy, c)]
    return gold, words, style


def reading_order(words):
    return sorted(words, key=lambda w: (round(w[2] / 10), w[1]))


def text_only(words):
    seq = reading_order(words)
    out = {}
    for f in FIELDS:
        out[f] = (None, 0.0)
        for i, w in enumerate(seq[:-1]):
            if w[0] in KEYS[f]:
                out[f] = (seq[i + 1][0], seq[i + 1][3])
    return out


def with_layout(words):
    out = {}
    for f in FIELDS:
        out[f] = (None, 0.0)
        keys = [w for w in words if w[0] in KEYS[f]]
        if not keys:
            continue
        k = keys[0]
        best = []
        for w in words:
            dx, dy = w[1] - k[1], w[2] - k[2]
            right = abs(dy) < 8 and 0 < dx < 200
            below = abs(dx) < 20 and 0 < dy < 45
            if (right or below) and w[0] not in sum(KEYS.values(), []) + list(DISTRACT.values()):
                best.append((abs(dx) + abs(dy), w))
        if best:
            best.sort(key=lambda t: t[0])
            w = best[0][1]
            typed = re.match(TYPE[f], w[0]) is not None
            out[f] = (w[0], w[3] * (1.0 if typed else 0.5))  # a value of the wrong shape is suspicious
    return out


def lev(a, b):
    d = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        prev, d[0] = d[0], i
        for j, cb in enumerate(b, 1):
            prev, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, prev + (ca != cb))
    return d[len(b)]


def score(preds, golds):
    tp = fp = fn = 0
    nls, docs_ok = [], 0
    for p, g in zip(preds, golds):
        ok_all = True
        for f in FIELDS:
            v = p[f][0]
            if v == g[f]:
                tp += 1
            else:
                ok_all = False
                fn += 1
                fp += v is not None
            nls.append(0.0 if v is None else 1 - lev(v, g[f]) / max(len(v), len(g[f])))
        docs_ok += ok_all
    prec, rec = tp / (tp + fp), tp / (tp + fn)
    return prec, rec, 2 * prec * rec / (prec + rec), docs_ok / len(golds), float(np.mean(nls))


docs = [make_invoice() for _ in range(600)]
golds = [d[0] for d in docs]
styles = np.array([d[2] for d in docs])
print("600 synthetic invoices: %d key-right, %d header-row, %d unseen key words" % tuple(np.bincount(styles)))
print("                 precision  recall    F1   doc exact  mean NLS")
results = {}
for name, fn_ in (("text only", text_only), ("with layout", with_layout)):
    preds = [fn_(d[1]) for d in docs]
    results[name] = preds
    print("  %-12s     %.3f     %.3f   %.3f    %.3f     %.3f" % ((name,) + score(preds, golds)))
for s, label in ((0, "key-right"), (1, "header-row")):
    idx = np.where(styles == s)[0]
    f1s = [score([results[n][i] for i in idx], [golds[i] for i in idx])[2] for n in results]
    print("  F1 on %-10s layouts: text only %.3f, with layout %.3f" % (label, *f1s))

# Human review of low-confidence or missing fields (assume reviewers fix every field they see).
preds = results["with layout"]
print()
print("review fields with confidence < theta (missing fields always reviewed):")
print("  theta  fields reviewed  field accuracy  doc exact  wrong values accepted")
n_fields = len(docs) * len(FIELDS)
for theta in (0.0, 0.5, 0.7, 0.8, 0.9):
    reviewed = wrong_kept = 0
    docs_ok = 0
    for p, g in zip(preds, golds):
        ok_all = True
        for f in FIELDS:
            v, c = p[f]
            if v is None or c < theta:
                reviewed += 1
            elif v != g[f]:
                wrong_kept += 1
                ok_all = False
        docs_ok += ok_all
    print("  %.1f        %5.3f            %.3f        %.3f        %3d"
          % (theta, reviewed / n_fields, 1 - wrong_kept / n_fields, docs_ok / len(docs), wrong_kept))
