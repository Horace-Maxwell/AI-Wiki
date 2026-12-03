import numpy as np

# Synthetic toy: turning continuous robot actions into discrete tokens, as
# token-based VLAs do, and measuring what the round trip costs.
# Each action: 6 end-effector deltas (heavy-tailed) + 1 gripper value in [0, 1].
rng = np.random.default_rng(0)
n = 20000
deltas = 0.01 * rng.standard_t(df=3, size=(n, 6))
gripper = (rng.random((n, 1)) < 0.5).astype(float)
gripper = np.clip(gripper + 0.02 * rng.standard_normal((n, 1)), 0.0, 1.0)
actions = np.hstack([deltas, gripper])
train, test = actions[:15000], actions[15000:]


def make_bins(x, lo_q, hi_q):
    return np.quantile(x, lo_q, axis=0), np.quantile(x, hi_q, axis=0)


def encode(a, lo, hi, nb):
    u = (np.clip(a, lo, hi) - lo) / (hi - lo)
    return np.minimum((u * nb).astype(int), nb - 1)


def decode(tok, lo, hi, nb):
    return lo + (tok + 0.5) / nb * (hi - lo)


def evaluate(lo, hi, nb):
    tok = encode(test, lo, hi, nb)
    err = decode(tok, lo, hi, nb) - test
    e = np.abs(err[:, :6])
    inside = (test[:, :6] >= lo[:6]) & (test[:, :6] <= hi[:6])
    return {
        "rmse": float(np.sqrt(np.mean(err[:, :6] ** 2))),
        "rmse_inside": float(np.sqrt(np.mean(e[inside] ** 2))),
        "max_err": float(e.max()),
        "clipped": float(np.mean(~inside)),
        "bin_width": float(np.mean((hi - lo)[:6] / nb)),
    }


print("test actions:", len(test), "| dims: 6 deltas + 1 gripper")
lo_mm, hi_mm = make_bins(train, 0.0, 1.0)
lo_q, hi_q = make_bins(train, 0.01, 0.99)
for name, lo, hi in [("min-max range", lo_mm, hi_mm), ("1st-99th quantile", lo_q, hi_q)]:
    r = evaluate(lo, hi, 256)
    print("256 bins, %-18s width %.6f | RMSE %.6f | RMSE (in range) %.6f | max err %.4f | clipped %.4f"
          % (name, r["bin_width"], r["rmse"], r["rmse_inside"], r["max_err"], r["clipped"]))

print("bin count sweep (quantile range): bins -> RMSE (in range)")
for nb in [16, 64, 256, 1024]:
    r = evaluate(lo_q, hi_q, nb)
    print("  %4d -> %.6f   (uniform-error theory width/sqrt(12) = %.6f)"
          % (nb, r["rmse_inside"], r["bin_width"] / np.sqrt(12)))

# One action as a token string (8 integers: 7 action dims + 1 terminate flag).
a0 = test[0]
tok0 = encode(a0[None, :], lo_q, hi_q, 256)[0]
print("action:", np.round(a0, 4).tolist())
print("tokens:", " ".join(str(t) for t in tok0.tolist() + [0]))

# Sequence-length arithmetic for autoregressive decoding.
tokens_per_step = 8
for hz in [3, 5, 50]:
    print("control at %2d Hz with one token per dimension: %4d action tokens per second"
          % (hz, tokens_per_step * hz))
chunk = 50
print("a 50-step chunk of 7-D actions: %d sequential token-decoding passes, versus %d passes"
      " of a continuous head integrated with 10 Euler steps" % (chunk * 7, 10))
