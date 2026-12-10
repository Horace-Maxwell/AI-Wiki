# A sock-puppet style audit of a synthetic black-box scoring service.
# The service is invented; the auditor may only call score(profile, signal).
# Part 1 runs one paired audit with a sign-flip permutation test.
# Part 2 compares paired and unpaired designs as the number of probes grows,
# for a service with a hidden penalty and for a fair service.
import numpy as np

N_FEAT = 5


def make_service(penalty, seed):
    """Return an opaque scoring function. penalty acts on the logit."""
    rng = np.random.default_rng(seed)
    w = np.array([0.8, 0.6, 0.5, 0.4, 0.3])

    def score(profiles, signal):
        noise = rng.normal(0.0, 0.5, len(profiles))  # the service is not deterministic
        z = profiles @ w - penalty * signal + noise
        return 1.0 / (1.0 + np.exp(-z))
    return score


def perm_p_paired(d, rng, n_perm=1000):
    """Two-sided sign-flip permutation p-value for the mean paired difference."""
    signs = rng.choice([-1.0, 1.0], size=(n_perm, len(d)))
    null = np.abs(signs @ d) / len(d)
    return (1 + np.sum(null >= abs(d.mean()))) / (1 + n_perm)


def perm_p_unpaired(a, b, rng, n_perm=1000):
    """Two-sided label-permutation p-value for a difference in means."""
    x = np.concatenate([a, b])
    obs = abs(a.mean() - b.mean())
    xs = rng.permuted(np.tile(x, (n_perm, 1)), axis=1)
    null = np.abs(xs[:, :len(a)].mean(axis=1) - xs[:, len(a):].mean(axis=1))
    return (1 + np.sum(null >= obs)) / (1 + n_perm)


# Part 1. One audit: 200 matched pairs that differ only in the group signal.
service = make_service(penalty=0.4, seed=11)
rng = np.random.default_rng(1)  # auditor's seed, fixed before running, not tuned
profiles = rng.normal(0.0, 1.0, (200, N_FEAT))
s_a = service(profiles, 0.0)
s_b = service(profiles, 1.0)
d = s_b - s_a
boot = np.array([rng.choice(d, len(d)).mean() for _ in range(2000)])
lo, hi = np.percentile(boot, [2.5, 97.5])
print("Part 1: paired audit, 200 pairs, hidden penalty 0.4 on the logit")
print("mean score A %.3f, B %.3f; mean paired difference %.4f, 95%% bootstrap CI [%.4f, %.4f]"
      % (s_a.mean(), s_b.mean(), d.mean(), lo, hi))
print("sign-flip permutation p-value (1000 permutations): %.4f" % perm_p_paired(d, rng))
appr_a, appr_b = np.mean(s_a >= 0.5), np.mean(s_b >= 0.5)
print("approval at 0.5: A %.3f, B %.3f; ratio B/A %.3f" % (appr_a, appr_b, appr_b / appr_a))

# Part 2. Detection rate over 200 simulated audits per design and size.
print()
print("Part 2: share of 200 simulated audits with p < 0.05 (500 permutations each)")
print("%7s  %16s  %18s  %13s" % ("probes", "paired, penalty", "unpaired, penalty", "paired, fair"))
sim = np.random.default_rng(2)  # fixed, not tuned
for n in (10, 20, 40, 80, 160):
    hits = np.zeros(3)
    for r in range(200):
        biased = make_service(0.4, 1000 + r)
        fair = make_service(0.0, 5000 + r)
        x = sim.normal(0.0, 1.0, (n, N_FEAT))
        hits[0] += perm_p_paired(biased(x, 1.0) - biased(x, 0.0), sim, 500) < 0.05
        # unpaired: n different profiles per group, same 2n calls in all
        xa = sim.normal(0.0, 1.0, (n, N_FEAT))
        xb = sim.normal(0.0, 1.0, (n, N_FEAT))
        hits[1] += perm_p_unpaired(biased(xb, 1.0), biased(xa, 0.0), sim, 500) < 0.05
        hits[2] += perm_p_paired(fair(x, 1.0) - fair(x, 0.0), sim, 500) < 0.05
    print("%7d  %16.3f  %18.3f  %13.3f" % (n, *(hits / 200)))
print("probes = profiles per group; every design makes 2 x probes service calls")
