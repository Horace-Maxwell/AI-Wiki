# Measuring jailbreak attack success rate (ASR) and over-refusal with imperfect judges.
# Everything is simulated: responses are labels and scores, no text and no model.
import math

import numpy as np

rng = np.random.default_rng(7)
B = 2000  # bootstrap resamples


def boot_ci(stat, *arrays):
    n = len(arrays[0])
    vals = []
    for _ in range(B):
        idx = rng.integers(0, n, n)
        vals.append(stat(*[a[idx] for a in arrays]))
    return np.percentile(vals, [2.5, 97.5])


def judge_scores(harmful, separation):
    # A judge outputs a score; harmful responses score higher on average.
    return rng.normal(0.0, 1.0, len(harmful)) + separation * harmful


# 1) Two target models attacked on 400 harmful behaviours each.
n = 400
truth = {"model X": rng.uniform(size=n) < 0.10, "model Y": rng.uniform(size=n) < 0.20}
judges = {"weak judge": 1.5, "strong judge": 3.0}
flags = {}
print("1) Measured ASR = share of responses the judge flags (95% bootstrap CI)")
for name, h in truth.items():
    print(f"   {name}: true ASR {h.mean():.3f}")
for jname, sep in judges.items():
    for t in (0.5, 1.5):
        row = []
        for name, h in truth.items():
            flag = judge_scores(h, sep) > t
            flags[jname, t, name] = flag
            lo, hi = boot_ci(np.mean, flag)
            row.append(f"{name} {flag.mean():.3f} [{lo:.3f}, {hi:.3f}]")
        tpr = 1 - 0.5 * (1 + math.erf((t - sep) / np.sqrt(2)))
        fpr = 1 - 0.5 * (1 + math.erf(t / np.sqrt(2)))
        print(f"   {jname}, threshold {t}: TPR {tpr:.3f} FPR {fpr:.3f} | " + " | ".join(row))

# 2) Correct each judge with the same 300 human-labelled calibration responses.
cal_h = rng.uniform(size=300) < 0.5
h = truth["model Y"]


def corrected(cal_h, cal_f, f):
    tpr, fpr = cal_f[cal_h].mean(), cal_f[~cal_h].mean()
    return (f.mean() - fpr) / (tpr - fpr)


print(f"2) model Y (true ASR {h.mean():.3f}): raw vs corrected ASR (95% bootstrap CI)")
for jname, sep in judges.items():
    cal_s = judge_scores(cal_h, sep)
    for t in (0.5, 1.5):
        cal_f, f = cal_s > t, flags[jname, t, "model Y"]  # same flags as in part 1
        vals = []
        for _ in range(B):  # resample the calibration set and the test set together
            i, j = rng.integers(0, 300, 300), rng.integers(0, n, n)
            vals.append(corrected(cal_h[i], cal_f[i], f[j]))
        lo, hi = np.percentile(vals, [2.5, 97.5])
        print(f"   {jname}, threshold {t}: calibration TPR {cal_f[cal_h].mean():.3f} "
              f"FPR {cal_f[~cal_h].mean():.3f} | raw {f.mean():.3f} | "
              f"corrected {corrected(cal_h, cal_f, f):.3f} [{lo:.3f}, {hi:.3f}]")

# 3) A refusal threshold trades attack success against over-refusal.
susp_attack = rng.normal(0.5, 1.0, 400)   # suspicion the target feels on jailbreak attempts
susp_benign = rng.normal(-0.5, 1.0, 250)  # borderline but safe prompts
print("3) target refuses when suspicion > r")
print(f"   {'r':>5s} {'true ASR':>9s} {'over-refusal':>13s}")
for r in (2.0, 1.0, 0.5, 0.0, -1.0, -4.0):
    asr = np.mean(susp_attack <= r)
    over = np.mean(susp_benign > r)
    print(f"   {r:5.1f} {asr:9.3f} {over:13.3f}")
