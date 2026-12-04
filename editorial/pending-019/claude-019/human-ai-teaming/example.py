# Simulated humans and a model deciding yes/no cases together. Each case has a
# visible "type" z in [0, 1]; the model is strong where z is high, the human
# where z is low in scenario A; other scenarios change that. All data are synthetic.
import numpy as np
from math import erf, sqrt

rng = np.random.default_rng(42)


def phi(x):
    return 0.5 * (1 + erf(x / sqrt(2)))


def cases(n, k_ai, k_h):
    z = rng.uniform(0, 1, n)
    y = rng.uniform(0, 1, n) < 0.5
    sign = np.where(y, 1.0, -1.0)
    e_ai = sign * k_ai(z) + rng.normal(0, 1, n)  # model's evidence
    e_h = sign * k_h(z) + rng.normal(0, 1, n)  # human's evidence, independent noise
    p_ai = 1 / (1 + np.exp(-2 * k_ai(z) * e_ai))  # calibrated P(y = 1)
    return {"z": z, "y": y, "ai": p_ai > 0.5, "conf": np.maximum(p_ai, 1 - p_ai),
            "logit": np.log(p_ai / (1 - p_ai)), "hu": e_h > 0}


def acc(pred, d):
    return np.mean(pred == d["y"])


def run(name, k_ai, k_h):
    train, d = cases(20000, k_ai, k_h), cases(20000, k_ai, k_h)
    hu, ai = d["hu"], d["ai"]
    print("%s" % name)
    print("  human alone %.3f | AI alone %.3f | either right (ceiling) %.3f | both wrong %.3f"
          % (acc(hu, d), acc(ai, d), np.mean((hu == d["y"]) | (ai == d["y"])),
             np.mean((hu != d["y"]) & (ai != d["y"]))))
    # Uniform reliance: on disagreement, switch to the AI with probability b,
    # regardless of whether the AI is right (b = 1 is always following it).
    for b in (0.5, 1.0):
        switch = (hu != ai) & (rng.uniform(0, 1, len(hu)) < b)
        print("  follow AI on disagreement with prob %.1f: %.3f" % (b, acc(np.where(switch, ai, hu), d)))
    # Confidence-based reliance: follow the AI only if its shown confidence >= 0.8.
    rely = d["conf"] >= 0.8
    print("  follow if calibrated confidence >= 0.8:  %.3f (follows on %.3f of cases)"
          % (acc(np.where(rely, ai, hu), d), rely.mean()))
    shown = 1 / (1 + np.exp(-3 * np.abs(d["logit"])))  # overconfident display
    rely_o = shown >= 0.8
    print("  follow if inflated confidence >= 0.8:    %.3f (follows on %.3f; mean shown %.3f vs AI acc %.3f)"
          % (acc(np.where(rely_o, ai, hu), d), rely_o.mean(), shown.mean(), acc(ai, d)))
    # Learned deferral (plug-in rule): estimate the human's accuracy per z-bin on
    # training data, then let whoever is more likely to be right decide.
    bins = np.minimum((train["z"] * 10).astype(int), 9)
    h_acc = np.array([np.mean(train["hu"][bins == i] == train["y"][bins == i]) for i in range(10)])
    defer = h_acc[np.minimum((d["z"] * 10).astype(int), 9)] > d["conf"]
    print("  learned deferral to the human:          %.3f (defers %.3f of cases)"
          % (acc(np.where(defer, hu, ai), d), defer.mean()))
    defer_o = h_acc[np.minimum((d["z"] * 10).astype(int), 9)] > shown
    print("  same rule fed the inflated confidence:  %.3f (defers %.3f of cases)"
          % (acc(np.where(defer_o, hu, ai), d), defer_o.mean()))
    print()


run("A. comparable accuracy, opposite strengths", lambda z: 0.2 + 2.2 * z, lambda z: 2.4 - 2.2 * z)
run("B. AI stronger everywhere", lambda z: 1.0 + 1.6 * z, lambda z: 0.3 + 0.8 * z)
run("C. same hard cases for both", lambda z: 0.2 + 2.2 * z, lambda z: 0.2 + 2.2 * z)
run("D. human stronger everywhere", lambda z: 0.3 + 0.8 * z, lambda z: 1.0 + 1.6 * z)
print("analytic check, scenario A at z = 0.5: P(AI right) %.3f, P(human right) %.3f"
      % (phi(0.2 + 2.2 * 0.5), phi(2.4 - 2.2 * 0.5)))
