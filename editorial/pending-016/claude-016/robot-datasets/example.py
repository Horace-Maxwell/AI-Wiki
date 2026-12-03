import numpy as np

# Synthetic toy: six invented robot datasets of very different sizes, pooled
# into one training mixture. Sizes are counted in timesteps (one (o, a) pair).
names = ["arm-A tabletop", "arm-A kitchen", "bimanual folding", "mobile base", "arm-B lab", "arm-C play"]
steps = np.array([4_000_000, 1_200_000, 9_000_000, 300_000, 60_000, 20_000], dtype=float)
action_dim = np.array([7, 7, 14, 10, 7, 8])


def weights(alpha):
    w = steps ** alpha
    return w / w.sum()


def eff_n(w):
    return 1.0 / np.sum(w ** 2)


budget = 20_000_000  # timesteps drawn during training
print("total timesteps:", int(steps.sum()), "| training budget:", budget, "draws")
print("%-17s %10s %8s %8s %8s" % ("dataset", "steps", "a=1", "a=0.43", "a=0"))
W = {a: weights(a) for a in [1.0, 0.43, 0.0]}
for i, nm in enumerate(names):
    print("%-17s %10d %8.4f %8.4f %8.4f" % (nm, steps[i], W[1.0][i], W[0.43][i], W[0.0][i]))
for a in [1.0, 0.43, 0.0]:
    passes = W[a] * budget / steps
    print("alpha=%.2f: effective number of datasets %.2f | passes over smallest set %.1f | over largest %.2f"
          % (a, eff_n(W[a]), passes[-1], passes[2]))

# Co-training a small in-domain set with a large pool at 50/50 per batch.
in_domain_demos, demo_len = 50, 300
in_steps = in_domain_demos * demo_len
cotrain_draws = 2_000_000
print("in-domain set: %d demos x %d steps = %d steps" % (in_domain_demos, demo_len, in_steps))
print("50/50 co-training, %d draws: each in-domain step seen %.1f times, each pool step %.3f times"
      % (cotrain_draws, 0.5 * cotrain_draws / in_steps, 0.5 * cotrain_draws / steps.sum()))

# One shared action vector: pad every robot to the largest action size.
D = int(action_dim.max())
for a in [1.0, 0.43]:
    pad = float(np.sum(W[a] * (D - action_dim)) / D)
    print("alpha=%.2f: shared action size %d, share of padded (zero) entries in a batch %.3f" % (a, D, pad))
