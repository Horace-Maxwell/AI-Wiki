import numpy as np

# Synthetic toy: an obstacle sits straight ahead; demonstrators pass it on the
# left (+1) or the right (-1) with equal frequency. One fixed observation, so
# the policy only has to model p(action | this observation).
rng = np.random.default_rng(0)
N = 200
side = rng.choice([-1.0, 1.0], size=N)
demos = side + 0.1 * rng.standard_normal(N)
print("demonstrations:", N, "| share passing left (+):", round(float(np.mean(demos > 0)), 3))

# 1) Mean-regression policy: the squared-loss optimum for a constant predictor
#    is the sample mean, which drives straight at the obstacle.
mse_action = float(np.mean(demos))
print("mean-regression action: %.3f  (|a| < 0.5 means hitting the obstacle)" % mse_action)

# 2) A two-component Gaussian model of the demos, estimated by splitting on sign.
#    The denoiser below is the EXACT noise predictor for this model; it stands
#    in for a trained network, so no learning error is involved.
mus = np.array([demos[demos > 0].mean(), demos[demos < 0].mean()])
pis = np.array([np.mean(demos > 0), np.mean(demos < 0)])
s2 = float(np.mean(np.concatenate([demos[demos > 0] - mus[0], demos[demos < 0] - mus[1]]) ** 2))
print("fitted modes: %.3f / %.3f, mode std %.3f" % (mus[0], mus[1], np.sqrt(s2)))

K = 100
steps = np.arange(K + 1)
f = np.cos(((steps / K) + 0.008) / 1.008 * np.pi / 2) ** 2   # squared-cosine schedule
abar = f / f[0]
alphas = np.ones(K + 1)
alphas[1:] = np.clip(abar[1:] / abar[:-1], 1e-4, 1.0)
betas = 1.0 - alphas


def eps_hat(x, k, mu_vec):
    # x: (n, d). mu_vec: (2, d). Optimal epsilon-prediction for the mixture.
    a = abar[k]
    v = a * s2 + (1.0 - a)
    d2 = ((x[:, None, :] - np.sqrt(a) * mu_vec[None, :, :]) ** 2).sum(-1)
    logw = np.log(pis)[None, :] - 0.5 * d2 / v
    logw -= logw.max(1, keepdims=True)
    r = np.exp(logw)
    r /= r.sum(1, keepdims=True)
    score = -(x[:, None, :] - np.sqrt(a) * mu_vec[None, :, :]) / v
    score = (r[:, :, None] * score).sum(1)
    return -np.sqrt(1.0 - a) * score


def ddpm_sample(n, mu_vec, gen):
    d = mu_vec.shape[1]
    x = gen.standard_normal((n, d))
    for k in range(K, 0, -1):
        e = eps_hat(x, k, mu_vec)
        x = (x - betas[k] / np.sqrt(1.0 - abar[k]) * e) / np.sqrt(alphas[k])
        if k > 1:
            var = betas[k] * (1.0 - abar[k - 1]) / (1.0 - abar[k])
            x = x + np.sqrt(var) * gen.standard_normal((n, d))
    return x


def ddim_sample(n, mu_vec, gen, n_steps):
    d = mu_vec.shape[1]
    ks = np.linspace(K, 0, n_steps + 1).round().astype(int)
    x = gen.standard_normal((n, d))
    for k, kp in zip(ks[:-1], ks[1:]):
        e = eps_hat(x, k, mu_vec)
        x0 = (x - np.sqrt(1.0 - abar[k]) * e) / np.sqrt(abar[k])
        x = np.sqrt(abar[kp]) * x0 + np.sqrt(1.0 - abar[kp]) * e
    return x


def report(name, a):
    a = a.ravel()
    print("%-22s left %.3f | right %.3f | hit obstacle %.3f | mean %.3f"
          % (name, np.mean(a > 0.5), np.mean(a < -0.5), np.mean(np.abs(a) <= 0.5), a.mean()))


gen = np.random.default_rng(1)
report("DDPM, K=100 steps:", ddpm_sample(4000, mus[:, None], gen))
report("DDIM, 10 steps:", ddim_sample(4000, mus[:, None], gen, 10))
report("DDIM, 2 steps:", ddim_sample(4000, mus[:, None], gen, 2))
mix = np.where(gen.random(4000) < pis[0], mus[0], mus[1]) + np.sqrt(s2) * gen.standard_normal(4000)
report("direct mixture draw:", mix)

# 3) Action chunks. Over an 8-step chunk each demo keeps one side for the whole
#    chunk. Sampling each step independently from the per-step mixture switches
#    sides; denoising the whole 8-D chunk jointly commits to one side.
Tp = 8
mu_chunk = np.stack([np.full(Tp, mus[0]), np.full(Tp, mus[1])])
chunks = ddpm_sample(2000, mu_chunk, gen)
indep = np.where(gen.random((2000, Tp)) < pis[0], mus[0], mus[1]) + np.sqrt(s2) * gen.standard_normal((2000, Tp))


def switches(c):
    s = np.sign(c)
    return float(np.mean(np.sum(s[:, 1:] != s[:, :-1], axis=1)))


def jitter(c):
    return float(np.mean(np.abs(np.diff(c, axis=1))))


print("chunk length Tp = %d (7 consecutive pairs)" % Tp)
print("independent per-step sampling: side switches per chunk %.3f, mean |a_t - a_t-1| %.3f"
      % (switches(indep), jitter(indep)))
print("joint chunk denoising (DDPM):  side switches per chunk %.3f, mean |a_t - a_t-1| %.3f"
      % (switches(chunks), jitter(chunks)))
