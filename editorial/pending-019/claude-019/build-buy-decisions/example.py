# Build, fine-tune or buy: total cost of ownership, evaluating vendors on your
# own data, and an unannounced API change. All prices, vendors and data are
# invented for illustration.
import math
import numpy as np

# ---------- Part 1: total cost of ownership (TCO) ----------
# volume V is in thousands of requests per month
OPTIONS = {
    #             price per 1k, server cap (k/month), server cost, fixed/month, setup, error rate
    "api":        dict(per_k=2.00, cap=None, server=0, fixed=1500, setup=10000, err=0.08),
    "self-host":  dict(per_k=0.00, cap=3000, server=2500, fixed=12000, setup=40000, err=0.11),
    "fine-tuned": dict(per_k=0.00, cap=6000, server=2000, fixed=14000, setup=90000, err=0.05),
}
COST_PER_ERROR = 0.05   # downstream cost of one wrong answer


def monthly(name, V, errors=False, price_factor=1.0):
    o = OPTIONS[name]
    cost = o["fixed"] + o["per_k"] * price_factor * V
    if o["cap"]:
        cost += o["server"] * math.ceil(V / o["cap"])
    if errors:
        cost += V * 1000 * o["err"] * COST_PER_ERROR
    return cost


def break_even(name, errors=False, price_factor=1.0):
    for V in range(1, 200001):
        if monthly(name, V, errors, price_factor) < monthly("api", V, errors, price_factor):
            return V
    return "never"


print("Part 1: monthly cost by volume (thousand requests per month)")
vols = [100, 1000, 5000, 10000, 30000]
print("%-12s" % "volume" + "".join("%10d" % v for v in vols))
for errors in [False, True]:
    tag = "incl. errors" if errors else "running only"
    print("  [%s]" % tag)
    for name in OPTIONS:
        print("  %-10s" % name + "".join("%10.0f" % monthly(name, v, errors) for v in vols))


def fmt(v):
    return v if v == "never" else "%d k/month" % v


for errors in [False, True]:
    tag = "incl. errors" if errors else "running only"
    print("break-even vs api (%s): self-host %s, fine-tuned %s"
          % (tag, fmt(break_even("self-host", errors)), fmt(break_even("fine-tuned", errors))))
print("break-even vs api after a 50%% api price rise (running only): self-host %s"
      % fmt(break_even("self-host", False, 1.5)))

V = 5000
print("\nTCO at %d k requests/month (incl. errors), by horizon" % V)
print("  %-10s %10s %10s %10s   payback vs api" % ("option", "12 months", "24 months", "36 months"))
for name, o in OPTIONS.items():
    totals = "".join("%11.0f" % (o["setup"] + T * monthly(name, V, True)) for T in [12, 24, 36])
    gap = monthly("api", V, True) - monthly(name, V, True)
    payback = "%.1f months" % ((o["setup"] - OPTIONS["api"]["setup"]) / gap) if gap > 0 else "-"
    print("  %-10s%s   %s" % (name, totals, payback))

# ---------- Part 2: a public benchmark versus your own data ----------
rng = np.random.default_rng(19)
vendors = ["A", "B", "C", "D"]
subtasks = ["short forms", "long docs", "tables", "handwriting", "other languages"]
acc = np.array([            # true accuracy of each vendor on each subtask (invented)
    [0.98, 0.94, 0.90, 0.55, 0.58],
    [0.92, 0.88, 0.85, 0.72, 0.72],
    [0.86, 0.82, 0.80, 0.83, 0.82],
    [0.91, 0.86, 0.82, 0.74, 0.70],
])
w_public = np.array([0.35, 0.25, 0.20, 0.10, 0.10])
w_house = np.array([0.05, 0.15, 0.20, 0.30, 0.30])


def sample_eval(weights, n):
    task = rng.choice(len(subtasks), size=n, p=weights)
    correct = rng.random((len(vendors), n)) < acc[:, task]
    return correct


print("\nPart 2: true accuracy (known only inside this simulation)")
for label, w in [("public mix", w_public), ("in-house mix", w_house)]:
    t = acc @ w
    print("  %-13s " % label + "  ".join("%s %.3f" % (v, a) for v, a in zip(vendors, t)) +
          "   ranking " + "".join(vendors[i] for i in np.argsort(-t, kind="stable")))
print("measured accuracy with 95% intervals")
for label, w, n in [("public benchmark", w_public, 10000), ("in-house sample", w_house, 400)]:
    c = sample_eval(w, n)
    m = c.mean(axis=1)
    half = 1.96 * np.sqrt(m * (1 - m) / n)
    order = "".join(vendors[i] for i in np.argsort(-m, kind="stable"))
    print("  %-16s n=%5d  " % (label, n) +
          "  ".join("%s %.3f+-%.3f" % (v, a, h) for v, a, h in zip(vendors, m, half)) +
          "   ranking " + order)
    if label == "in-house sample":
        boot = rng.integers(0, n, size=(2000, n))
        means = c[:, boot].mean(axis=2)
        leaders = means == means.max(axis=0)                 # ties share the win
        wins = (leaders / leaders.sum(axis=0)).sum(axis=1)
        print("  share of 2000 bootstrap resamples where each vendor ranks first (ties split): " +
              "  ".join("%s %.3f" % (v, x / 2000) for v, x in zip(vendors, wins)))

# ---------- Part 3: the same API name, a changed model behind it ----------
n = 500
v1_ok = rng.random(n) < 0.80
stay = rng.random(n)
v2_ok = np.where(v1_ok, stay < 0.93, stay < 0.45)       # some answers fixed, some broken
wrapped = rng.random(n) < 0.35                           # v2 adds a wrapper around answers
both_wrong_differ = (~v1_ok) & (~v2_ok) & (rng.random(n) < 0.6)
strict_v2 = v2_ok & ~wrapped
broken = int(np.sum(v1_ok & ~v2_ok))
fixed = int(np.sum(~v1_ok & v2_ok))
mismatch = (v1_ok != v2_ok) | both_wrong_differ
print("\nPart 3: fixed test set of %d items, before and after a silent update" % n)
print("  v1 accuracy (strict parser):        %.3f" % v1_ok.mean())
print("  v2 accuracy (strict parser):        %.3f" % strict_v2.mean())
print("  v2 accuracy (wrapper stripped):     %.3f" % v2_ok.mean())
print("  items broken %d, items fixed %d, net change %+.3f" % (broken, fixed, (fixed - broken) / n))
print("  answer mismatch rate between versions: %.3f" % mismatch.mean())
drop = v1_ok.mean() - strict_v2.mean()
print("  regression alarm (strict drop > 0.05): %s, drop %.3f" % ("yes" if drop > 0.05 else "no", drop))
