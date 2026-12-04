import numpy as np

M, H, STEPS, LR = 5, 32, 2000, 0.01
LOG2PI = np.log(2 * np.pi)


def truth(x, rng):
    return np.sin(x) + (0.15 + 0.1 * np.abs(x)) * rng.standard_normal(x.shape)


data_rng = np.random.default_rng(1612)
x_tr = data_rng.uniform(-3, 3, 200)
y_tr = truth(x_tr, data_rng)
x_in = data_rng.uniform(-3, 3, 5000)
y_in = truth(x_in, data_rng)
x_out = np.concatenate([data_rng.uniform(-5, -3, 2500), data_rng.uniform(3, 5, 2500)])
y_out = truth(x_out, data_rng)
EPS = 0.01 * (x_tr.max() - x_tr.min())


def init(seed):
    r = np.random.default_rng(seed)
    return [r.standard_normal(H), r.standard_normal(H),
            r.standard_normal((H, 2)) / np.sqrt(H), np.zeros(2)]


def forward(p, x):
    pre = np.outer(x, p[0]) + p[1]
    h = np.maximum(pre, 0.0)
    out = h @ p[2] + p[3]
    var = np.logaddexp(0.0, out[:, 1]) + 1e-6
    return pre, h, out, out[:, 0], var


def grads(p, x, y, loss):
    pre, h, out, mu, var = forward(p, x)
    r = y - mu
    d = np.zeros_like(out)
    if loss == "mse":
        d[:, 0] = -r
    else:
        d[:, 0] = -r / var
        d[:, 1] = (0.5 / var - 0.5 * r ** 2 / var ** 2) / (1 + np.exp(-out[:, 1]))
    d /= len(x)
    dh = (d @ p[2].T) * (pre > 0)
    g = [dh.T @ x, dh.sum(0), h.T @ d, d.sum(0)]
    return g, dh @ p[0] * len(x)


def train(seed, loss, adversarial=False):
    p = init(seed)
    m = [np.zeros_like(a) for a in p]
    v = [np.zeros_like(a) for a in p]
    for t in range(1, STEPS + 1):
        g, gx = grads(p, x_tr, y_tr, loss)
        if adversarial:
            g2, _ = grads(p, x_tr + EPS * np.sign(gx), y_tr, loss)
            g = [a + b for a, b in zip(g, g2)]
        for i in range(4):
            m[i] = 0.9 * m[i] + 0.1 * g[i]
            v[i] = 0.999 * v[i] + 0.001 * g[i] ** 2
            p[i] -= LR * (m[i] / (1 - 0.9 ** t)) / (np.sqrt(v[i] / (1 - 0.999 ** t)) + 1e-8)
    return p


def predict(nets, x):
    mus = np.array([forward(p, x)[3] for p in nets])
    vars_ = np.array([forward(p, x)[4] for p in nets])
    return mus, vars_


def mixture_nll(mus, vars_, y):
    logp = -0.5 * (LOG2PI + np.log(vars_) + (y - mus) ** 2 / vars_)
    top = logp.max(0)
    return -np.mean(top + np.log(np.mean(np.exp(logp - top), axis=0)))


def gaussian_nll(mu, var, y):
    return np.mean(0.5 * (LOG2PI + np.log(var) + (y - mu) ** 2 / var))


seeds = [11, 22, 33, 44, 55]
nll_nets = [train(s, "nll") for s in seeds]
mse_nets = [train(s, "mse") for s in seeds]
adv_nets = [train(s, "nll", adversarial=True) for s in seeds]

print("test NLL (nats per point; lower is better)")
print(f"{'model':40s}{'x in [-3,3]':>13s}{'3<|x|<5':>11s}")
for name, one, nets in (("NLL heads, ensemble of 5", "one NLL net (average of 5)", nll_nets),
                        ("NLL + adversarial, ensemble of 5", "one adversarial net (average of 5)", adv_nets)):
    singles = []
    for x, y in ((x_in, y_in), (x_out, y_out)):
        mus, vars_ = predict(nets, x)
        singles.append([gaussian_nll(mus[k], vars_[k], y) for k in range(M)])
    s_in, s_out = np.mean(singles[0]), np.mean(singles[1])
    print(f"{'  ' + one:40s}{s_in:13.3f}{s_out:11.3f}")
    mi, vi = predict(nets, x_in)
    mo, vo = predict(nets, x_out)
    print(f"{'  ' + name:40s}{mixture_nll(mi, vi, y_in):13.3f}{mixture_nll(mo, vo, y_out):11.3f}")
mi, _ = predict(mse_nets, x_in)
mo, _ = predict(mse_nets, x_out)
print(f"{'  MSE nets, spread of 5 means as variance':40s}"
      f"{gaussian_nll(mi.mean(0), mi.var(0) + 1e-6, y_in):13.3f}{gaussian_nll(mo.mean(0), mo.var(0) + 1e-6, y_out):11.3f}")

print()
mus, vars_ = predict(nll_nets, x_in)
mu_star = mus.mean(0)
var_star = (vars_ + mus ** 2).mean(0) - mu_star ** 2
print("mixture moments as Gaussian: NLL", f"{gaussian_nll(mu_star, var_star, y_in):.3f}",
      "vs exact mixture", f"{mixture_nll(mus, vars_, y_in):.3f}")
print("check: var_star = mean member variance + variance of member means:",
      np.allclose(var_star, vars_.mean(0) + mus.var(0)))

print()
print("predictive standard deviation (training inputs lie in [-3, 3])")
grid = np.array([0.0, 2.0, 3.0, 4.0, 5.0, 6.0])
mus, vars_ = predict(nll_nets, grid)
true_sd = 0.15 + 0.1 * np.abs(grid)
print("x                  " + "".join(f"{g:8.1f}" for g in grid))
print("true noise sd      " + "".join(f"{s:8.3f}" for s in true_sd))
print("one member sd      " + "".join(f"{s:8.3f}" for s in np.sqrt(vars_[0])))
print("ensemble sd        " + "".join(f"{s:8.3f}" for s in np.sqrt(vars_.mean(0) + mus.var(0))))
print("  spread of means  " + "".join(f"{s:8.3f}" for s in mus.std(0)))
print("ensemble mean      " + "".join(f"{s:8.3f}" for s in mus.mean(0)))
print("true mean sin(x)   " + "".join(f"{s:8.3f}" for s in np.sin(grid)))

print()
z = 1.6448536269514722
for name, x, y in (("x in [-3,3]", x_in, y_in), ("3<|x|<5", x_out, y_out)):
    mus, vars_ = predict(nll_nets, x)
    sd1 = np.sqrt(vars_[0])
    sde = np.sqrt(vars_.mean(0) + mus.var(0))
    c1 = np.mean(np.abs(y - mus[0]) <= z * sd1)
    ce = np.mean(np.abs(y - mus.mean(0)) <= z * sde)
    print(f"nominal 90% Gaussian interval coverage, {name}: one member {c1:.3f}, ensemble {ce:.3f}")
