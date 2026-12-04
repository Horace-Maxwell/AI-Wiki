# Superposition in a toy model and a sparse autoencoder that recovers the features.
# Original synthetic experiment (numpy only); no real language model is involved.
import numpy as np

rng = np.random.default_rng(17)


def adam_step(params, grads, state, lr, t, b1=0.9, b2=0.999):
    for k in params:
        m, v = state.get(k, (0.0, 0.0))
        m = b1 * m + (1 - b1) * grads[k]
        v = b2 * v + (1 - b2) * grads[k] ** 2
        state[k] = (m, v)
        params[k] -= lr * (m / (1 - b1 ** t)) / (np.sqrt(v / (1 - b2 ** t)) + 1e-8)


def features(batch, n, p_active):
    # each feature is zero with probability 1 - p_active, else uniform on [0, 1]
    return rng.random((batch, n)) * (rng.random((batch, n)) < p_active)


def train_toy(n, m, p_active, importance, relu, steps=2500):
    # h = W x (m numbers), x' = ReLU(W^T h + b); loss = importance-weighted squared error
    P = {"W": rng.normal(scale=0.3, size=(m, n)), "b": np.zeros(n)}
    state = {}
    for t in range(1, steps + 1):
        X = features(512, n, p_active)
        Z = X @ P["W"].T @ P["W"] + P["b"]
        dZ = 2 * importance * ((np.maximum(Z, 0) if relu else Z) - X) / len(X)
        if relu:
            dZ = dZ * (Z > 0)
        G = X.T @ dZ
        adam_step(P, {"W": P["W"] @ (G + G.T), "b": dZ.sum(0)}, state, 0.01, t)
    return P["W"], P["b"]


def train_sae(H, latents, l1, steps=3000):
    # f = ReLU(We^T (h - bd) + be), h_hat = Wd^T f + bd, unit-norm decoder rows
    d = H.shape[1]
    P = {"We": rng.normal(scale=0.5, size=(d, latents)), "be": np.zeros(latents),
         "bd": H.mean(0)}
    P["Wd"] = P["We"].T / np.linalg.norm(P["We"].T, axis=1, keepdims=True)
    state = {}
    for t in range(1, steps + 1):
        Hb = H[rng.integers(0, len(H), 256)]
        Z = (Hb - P["bd"]) @ P["We"] + P["be"]
        F = np.maximum(Z, 0)
        dHat = 2 * (F @ P["Wd"] + P["bd"] - Hb) / len(Hb)
        dZ = (dHat @ P["Wd"].T + l1 / len(Hb)) * (Z > 0)
        grads = {"Wd": F.T @ dHat, "We": (Hb - P["bd"]).T @ dZ, "be": dZ.sum(0),
                 "bd": dHat.sum(0) - (dZ @ P["We"].T).sum(0)}
        adam_step(P, grads, state, 0.01 * (1 - t / (steps + 1)), t)
        P["Wd"] /= np.linalg.norm(P["Wd"], axis=1, keepdims=True)
    return P


def fmt(v):
    return " ".join(f"{x:6.2f}" for x in v)


n, m = 5, 2
importance = 0.8 ** np.arange(n)
print(f"Part 1: {n} features, {m} hidden dimensions, importance {fmt(importance)}")
for name, p, relu in (("linear, sparse", 0.05, False), ("ReLU, dense   ", 1.0, True),
                      ("ReLU, sparse  ", 0.05, True)):
    W, b = train_toy(n, m, p, importance, relu)
    norms = np.linalg.norm(W, axis=0)
    print(f"  [{name}] ||W_i||: {fmt(norms)} | represented (norm > 0.5): {int((norms > 0.5).sum())}")
U = W / np.linalg.norm(W, axis=0)
angles = np.sort(np.degrees(np.arctan2(W[1], W[0])) % 360)
print("  sparse ReLU model, angles of the 5 feature directions:", fmt(angles))
print("  gaps between neighbouring directions (degrees):     ",
      fmt(np.diff(np.append(angles, angles[0] + 360))))
interference = [sum((U[:, i] @ W[:, j]) ** 2 for j in range(n) if j != i) for i in range(n)]
print("  interference sum_j (W_i_hat . W_j)^2 per feature:   ", fmt(interference))
print("  bias b:                                             ", fmt(b))
x = np.zeros(n)
x[0] = 1.0
pre = x @ W.T @ W + b
print("  only feature 0 on: before ReLU", fmt(pre))
print("                      after ReLU", fmt(np.maximum(pre, 0)))

print("\nPart 2: read the 2-number hidden vectors h = W x of the sparse model")
X = features(50000, n, 0.05)
H = X @ W.T
print(f"  true active features per input: {np.mean((X > 0).sum(1)):.2f}")
print("  |cos| of each feature with hidden axis 1:", fmt(np.abs(U[0])))
print("  |cos| of each feature with hidden axis 2:", fmt(np.abs(U[1])))
for l1 in (0.03, 0.3):
    S = train_sae(H, n, l1)
    F = np.maximum((H - S["bd"]) @ S["We"] + S["be"], 0)
    Hhat = F @ S["Wd"] + S["bd"]
    fve = 1 - np.sum((Hhat - H) ** 2) / np.sum((H - H.mean(0)) ** 2)
    best = (U.T @ S["Wd"].T).max(1)
    print(f"  SAE with 5 latents, L1 = {l1}: best cosine per true feature {fmt(best)}")
    print(f"      variance explained {fve:.3f} | active latents per input {np.mean((F > 0).sum(1)):.2f}")
