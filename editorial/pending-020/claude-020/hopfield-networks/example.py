import math
import numpy as np

def hebb(patterns):
    N = patterns.shape[1]
    W = patterns.T @ patterns / N
    np.fill_diagonal(W, 0.0)
    return W

def energy(W, s):
    return -0.5 * s @ W @ s

def settle(W, S, rng, max_sweeps=50):
    S = S.copy()
    N = W.shape[0]
    for sweep in range(max_sweeps):
        before = S.copy()
        for i in rng.permutation(N):
            S[i] = np.where(W[i] @ S >= 0, 1.0, -1.0)
        if np.array_equal(S, before):
            return S, sweep + 1
    return S, max_sweeps

print("Classical Hopfield network: +-1 units, Hebbian weights W = (1/N) sum xi xi^T, zero diagonal")
print("asynchronous updates in random order until a full sweep changes nothing")
print()

rng = np.random.default_rng(0)
N = 100
X = rng.choice([-1.0, 1.0], size=(5, N))
W = hebb(X)
s = X[0].copy()
flip = rng.choice(N, 20, replace=False)
s[flip] *= -1
s0 = s.copy()
energies = [energy(W, s)]
for sweep in range(5):
    for i in rng.permutation(N):
        s[i] = 1.0 if W[i] @ s >= 0 else -1.0
        energies.append(energy(W, s))
rises = sum(b > a + 1e-12 for a, b in zip(energies, energies[1:]))
print(f"Demo N={N}, P=5: cue = pattern 0 with 20 of {N} bits flipped")
print(f"overlap with pattern 0: start {X[0] @ s0 / N:.2f}, end {X[0] @ s / N:.2f}")
print(f"energy: start {energies[0]:.2f}, end {energies[-1]:.2f}, "
      f"single-unit updates that raised energy: {rises} of {len(energies) - 1}")
print()

print("Recall of stored patterns vs load P/N (start exactly at each stored pattern)")
print("recalled = final state differs from the stored pattern in fewer than 5 bits")
for N, trials in ((100, 10), (400, 4)):
    print(f"N = {N}, {trials} random weight sets per row")
    print("  P/N    P   recalled  exactly-stable  mean final overlap")
    for alpha in (0.05, 0.10, 0.12, 0.14, 0.16, 0.20, 0.30):
        P = int(round(alpha * N))
        rec = stab = 0
        ov = []
        for trial in range(trials):
            r = np.random.default_rng(1000 * N + 10 * P + trial)
            X = r.choice([-1.0, 1.0], size=(P, N))
            W = hebb(X)
            stab += int(np.sum(np.all(np.where(W @ X.T >= 0, 1.0, -1.0) == X.T, axis=0)))
            S, _ = settle(W, X.T, r)
            errs = np.sum(S != X.T, axis=0)
            rec += int(np.sum(errs < 5))
            ov.extend((np.sum(S * X.T, axis=0) / N).tolist())
        tot = trials * P
        print(f"  {alpha:4.2f} {P:4d}   {rec / tot:6.2f}      {stab / tot:6.2f}          {np.mean(ov):.3f}")
print()

print("Hopfield (1982) noise estimate for 0/1 units, N=100, n=10 stored states")
x = math.sqrt(100 / (2 * (10 - 1)))
p_bit = 0.5 * math.erfc(x / math.sqrt(2))
print(f"signal/noise = {x:.3f}; P(bit error) = {p_bit:.4f}; "
      f"P(no error in 100 bits) = {(1 - p_bit) ** 100:.2f}, exp(-100 P) = {math.exp(-100 * p_bit):.2f}")
print()

print("Modern continuous Hopfield update: xi_new = X softmax(beta X^T xi)")
rng = np.random.default_rng(1)
d, P = 100, 50
Xm = rng.choice([-1.0, 1.0], size=(d, P))
M = np.max(np.linalg.norm(Xm, axis=0))

def lse(beta, z):
    m = np.max(z)
    return m + np.log(np.sum(np.exp(beta * (z - m)))) / beta

def mh_energy(xi, beta):
    return -lse(beta, Xm.T @ xi) + 0.5 * xi @ xi + np.log(P) / beta + 0.5 * M ** 2

def softmax(z):
    e = np.exp(z - np.max(z))
    return e / e.sum()

q = Xm[:, 0].copy()
q[rng.choice(d, 20, replace=False)] *= -1
print(f"d = {d}, P = {P} stored +-1 patterns (P/d = {P / d:.2f}), query = pattern 0 with 20 bits flipped")
for beta in (0.01, 0.05, 0.1, 1.0):
    p = softmax(beta * Xm.T @ q)
    new = Xm @ p
    cos = new @ Xm[:, 0] / (np.linalg.norm(new) * np.linalg.norm(Xm[:, 0]))
    print(f"beta {beta:5.2f}: max softmax weight {p.max():.3f} (on pattern {int(p.argmax())}), "
          f"cosine to pattern 0 after one update {cos:.3f}, "
          f"energy {mh_energy(q, beta):8.2f} -> {mh_energy(new, beta):8.2f}")

Wc = hebb(Xm.T)
Sc, _ = settle(Wc, Xm[:, :1].copy(), np.random.default_rng(2))
print(f"classical network, same 50 patterns, started exactly at pattern 0: "
      f"final overlap {float(Sc[:, 0] @ Xm[:, 0]) / d:.2f}")

beta = 1 / math.sqrt(d)
Q = q[None, :]
K = Xm.T
V = Xm.T
attn = softmax((Q @ K.T / math.sqrt(d))[0]) @ V
hop = Xm @ softmax(beta * Xm.T @ q)
print(f"attention softmax(QK^T/sqrt(d))V vs Hopfield update with beta = 1/sqrt(d): "
      f"max abs difference {'below 1e-12' if np.max(np.abs(attn - hop)) < 1e-12 else 'LARGE'}")
