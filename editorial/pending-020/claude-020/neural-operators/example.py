# Toy, synthetic: one linear Fourier layer (a miniature FNO-style spectral layer)
# learns a 1-D periodic Poisson solution operator from sampled input functions.
import numpy as np

rng = np.random.default_rng(0)
K_IN = 20          # input functions use Fourier modes 1..20
N_TRAIN, N_TEST = 200, 100
N0 = 64            # training grid


def sample(m):
    k = np.arange(1, K_IN + 1)
    return rng.standard_normal((m, K_IN)) / k, rng.standard_normal((m, K_IN)) / k, k


def on_grid(coef, n, solve=False):
    a, b, k = coef
    x = np.arange(n) / n
    fac = 1.0 / (2 * np.pi * k) ** 2 if solve else np.ones(len(k))
    arg = 2 * np.pi * np.outer(k, x)
    return (a * fac) @ np.cos(arg) + (b * fac) @ np.sin(arg)


A_FINE = 1024
xf = np.arange(A_FINE) / A_FINE
a_x = 1.0 + 0.5 * np.sin(2 * np.pi * xf)


def variable_op(f_fine, n):
    # -u'' = a(x) f(x) - mean(a f), periodic, zero-mean u; solved exactly in Fourier space
    g = a_x * f_fine
    gh = np.fft.rfft(g - g.mean(), axis=1)
    kk = np.arange(gh.shape[1])
    mult = np.zeros(gh.shape[1])
    mult[1:] = 1.0 / (2 * np.pi * kk[1:]) ** 2
    u = np.fft.irfft(gh * mult, n=A_FINE, axis=1)
    return u[:, :: A_FINE // n]


def rel_err(pred, true):
    return np.mean(np.linalg.norm(pred - true, axis=1) / np.linalg.norm(true, axis=1))


def fit_spectral(F, U, kmax):
    Fh = np.fft.rfft(F, axis=1)[:, : kmax + 1]
    Uh = np.fft.rfft(U, axis=1)[:, : kmax + 1]
    R = (np.conj(Fh) * Uh).sum(0) / np.maximum((np.abs(Fh) ** 2).sum(0), 1e-30)
    R[0] = 0.0
    return R


def apply_spectral(R, F):
    Fh = np.fft.rfft(F, axis=1)
    out = np.zeros_like(Fh)
    out[:, : len(R)] = Fh[:, : len(R)] * R
    return np.fft.irfft(out, n=F.shape[1], axis=1)


def periodic_interp(P, n_from, n_to):
    xs = np.append(np.arange(n_from) / n_from, 1.0)
    xt = np.arange(n_to) / n_to
    return np.array([np.interp(xt, xs, np.append(r, r[0])) for r in P])


tr, te = sample(N_TRAIN), sample(N_TEST)
F0 = on_grid(tr, N0)
U0 = on_grid(tr, N0, solve=True)
U0_noisy = U0 + 0.01 * U0.std() * rng.standard_normal(U0.shape)

print("Part 1: Poisson operator -u'' = f (periodic), toy data")
print(f"train pairs {N_TRAIN} on {N0}-point grid, test pairs {N_TEST}, output noise 1% of std")
print("kmax  params  err@64   err@128  err@256")
for kmax in [4, 8, 12, 16]:
    R = fit_spectral(F0, U0_noisy, kmax)
    errs = [rel_err(apply_spectral(R, on_grid(te, n)), on_grid(te, n, True)) for n in (64, 128, 256)]
    print(f"{kmax:4d}  {2 * kmax:6d}  " + "  ".join(f"{e:.5f}" for e in errs))

R16 = fit_spectral(F0, U0_noisy, 16)
print("Part 2: learned vs exact multiplier 1/(2 pi k)^2, kmax = 16")
for k in [1, 4, 8, 12, 16]:
    exact = 1.0 / (2 * np.pi * k) ** 2
    print(f"k={k:2d} exact {exact:.3e} learned {R16[k].real:.3e}{R16[k].imag:+.1e}i rel.err {abs(R16[k] - exact) / exact:.3f}")

W, *_ = np.linalg.lstsq(F0, U0_noisy, rcond=None)
F256, U256 = on_grid(te, 256), on_grid(te, 256, True)
print("Part 3: dense 64x64 matrix baseline")
print(f"params {W.size}, err@64 {rel_err(on_grid(te, 64) @ W, on_grid(te, 64, True)):.5f}")
print(f"err@256 via subsample + periodic linear interpolation {rel_err(periodic_interp(F256[:, ::4] @ W, 64, 256), U256):.5f}")

Ftr_f, Fte_f = on_grid(tr, A_FINE), on_grid(te, A_FINE)
V0 = variable_op(Ftr_f, N0)
V0_noisy = V0 + 0.01 * V0.std() * rng.standard_normal(V0.shape)
Rv = fit_spectral(F0, V0_noisy, 16)
Wv, *_ = np.linalg.lstsq(F0, V0_noisy, rcond=None)
print("Part 4: variable coefficient -u'' = a(x) f - mean, a(x) = 1 + 0.5 sin(2 pi x)")
for n in (64, 256):
    print(f"spectral kmax=16 err@{n} {rel_err(apply_spectral(Rv, on_grid(te, n)), variable_op(Fte_f, n)):.5f}")
print(f"dense err@64 {rel_err(on_grid(te, 64) @ Wv, variable_op(Fte_f, 64)):.5f}")
