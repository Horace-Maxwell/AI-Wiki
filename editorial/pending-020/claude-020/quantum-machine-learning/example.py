# Classical state-vector simulation of 2 qubits in numpy. Nothing here runs on, or says
# anything about, quantum hardware; every quantity below is computed exactly by a laptop.
import numpy as np

I2 = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], dtype=complex)
Y = np.array([[0, -1j], [1j, 0]])
Z = np.diag([1.0, -1.0]).astype(complex)
H = np.array([[1, 1], [1, -1]], dtype=complex) / np.sqrt(2)
HH = np.kron(H, H)
CZ = np.diag([1, 1, 1, -1]).astype(complex)
ZZ = np.kron(Z, Z)
PAULIS = [np.kron(p, q) for p in (I2, X, Y, Z) for q in (I2, X, Y, Z)][1:]


def feature_state(x):
    # Havlicek et al. feature map: U_phi(x) H^2 U_phi(x) H^2 |00>, with
    # U_phi = exp(i [x1 Z1 + x2 Z2 + (pi - x1)(pi - x2) Z1 Z2]) (diagonal).
    z1 = np.array([1, 1, -1, -1])
    z2 = np.array([1, -1, 1, -1])
    phase = x[0] * z1 + x[1] * z2 + (np.pi - x[0]) * (np.pi - x[1]) * z1 * z2
    u = np.exp(1j * phase)
    psi = np.zeros(4, dtype=complex)
    psi[0] = 1.0
    return u * (HH @ (u * (HH @ psi)))


def rot(ty, tz):
    ry = np.array([[np.cos(ty / 2), -np.sin(ty / 2)], [np.sin(ty / 2), np.cos(ty / 2)]], dtype=complex)
    rz = np.diag([np.exp(-1j * tz / 2), np.exp(1j * tz / 2)])
    return rz @ ry


def circuit(theta):
    # One variational layer: local rotations, CZ, local rotations (8 angles).
    l1 = np.kron(rot(theta[0], theta[1]), rot(theta[2], theta[3]))
    l2 = np.kron(rot(theta[4], theta[5]), rot(theta[6], theta[7]))
    return l2 @ CZ @ l1


def expect(states, U, obs=ZZ):
    out = states @ U.T
    return np.real(np.einsum("ni,ij,nj->n", out.conj(), obs, out))


# Labels: sign of <phi(x)| V^dag Z1Z2 V |phi(x)> for a fixed random unitary V, keeping only
# points with |value| >= 0.3, as in Havlicek et al. The data are built to suit this feature map.
rng = np.random.default_rng(3)
V = np.linalg.qr(rng.normal(size=(4, 4)) + 1j * rng.normal(size=(4, 4)))[0]
label_obs = V.conj().T @ ZZ @ V
xs, ys = [], []
while min(sum(1 for y in ys if y == 1), sum(1 for y in ys if y == -1)) < 40:
    x = rng.uniform(0, 2 * np.pi, 2)
    m = np.real(feature_state(x).conj() @ label_obs @ feature_state(x))
    if abs(m) >= 0.3:
        y = 1 if m > 0 else -1
        if sum(1 for t in ys if t == y) < 40:
            xs.append(x)
            ys.append(y)
xs, ys = np.array(xs), np.array(ys)
order = np.argsort(-ys, kind="stable")
xs, ys = xs[order], ys[order]
tr = np.r_[0:20, 40:60]
te = np.r_[20:40, 60:80]
S = np.array([feature_state(x) for x in xs])
print("Synthetic data labelled with the feature map itself (as in Havlicek et al.):")
print(f"  {len(tr)} training and {len(te)} test points, 20 per label each, gap 0.3")


def loss_and_acc(theta, b, idx):
    f = expect(S[idx], circuit(theta)) + b
    return float(np.mean((f - ys[idx]) ** 2)), float(np.mean(np.sign(f) == ys[idx]))


# Train by gradient descent on squared error; gradients by the parameter-shift rule on exact
# expectations. Three random starts; keep the one with the lowest training loss.
best = None
for restart in range(3):
    theta = rng.uniform(0, 2 * np.pi, 8)
    b = 0.0
    for step in range(300):
        grad = np.zeros(8)
        for j in range(8):
            d = np.zeros(8)
            d[j] = np.pi / 2
            fp = expect(S[tr], circuit(theta + d)) + b
            fm = expect(S[tr], circuit(theta - d)) + b
            f0 = expect(S[tr], circuit(theta)) + b
            grad[j] = np.mean(2 * (f0 - ys[tr]) * (fp - fm) / 2)
        gb = np.mean(2 * (expect(S[tr], circuit(theta)) + b - ys[tr]))
        theta -= 0.2 * grad
        b -= 0.2 * gb
    tl, ta = loss_and_acc(theta, b, tr)
    print(f"  restart {restart}: training loss {tl:.4f}, training accuracy {ta:.3f}")
    if best is None or tl < best[0]:
        best = (tl, theta.copy(), b)
_, theta, b = best
print("Variational classifier (feature map + 1 layer, exact expectation values):")
print(f"  training accuracy {loss_and_acc(theta, b, tr)[1]:.3f}, test accuracy {loss_and_acc(theta, b, te)[1]:.3f}")

# A real device returns samples, not expectations: estimate <Z1Z2> from a finite number of shots.
shots_rng = np.random.default_rng(4)
for shots in [10, 100, 1000]:
    accs = []
    for rep in range(20):
        p_plus = (1 + expect(S[te], circuit(theta))) / 2
        est = 2 * shots_rng.binomial(shots, np.clip(p_plus, 0, 1)) / shots - 1
        accs.append(np.mean(np.sign(est + b) == ys[te]))
    print(f"  test accuracy from {shots:4d} simulated shots per point: mean {np.mean(accs):.3f} over 20 repeats")


def logreg(F_tr, F_te, steps=5000, lr=0.5):
    mu, sd = F_tr.mean(0), F_tr.std(0) + 1e-12
    A_tr = np.c_[np.ones(len(F_tr)), (F_tr - mu) / sd]
    A_te = np.c_[np.ones(len(F_te)), (F_te - mu) / sd]
    t = (ys[tr] + 1) / 2
    w = np.zeros(A_tr.shape[1])
    for _ in range(steps):
        p = 1 / (1 + np.exp(-A_tr @ w))
        w -= lr * (A_tr.T @ (p - t) / len(t) + 1e-3 * np.r_[0, w[1:]])
    acc = lambda A, idx: float(np.mean(np.where(A @ w > 0, 1, -1) == ys[idx]))
    return acc(A_tr, tr), acc(A_te, te)


# Baselines: the same classifier family a laptop can fit. The 15 Pauli expectations are the
# coordinates of the feature state in which the circuit's decision rule is linear.
raw = xs
pauli_feats = np.array([[np.real(s.conj() @ P @ s) for P in PAULIS] for s in S])
print("Classical logistic regression on the same points:")
for name, F in [("raw inputs (x1, x2)", raw), ("15 Pauli expectations of the feature state", pauli_feats)]:
    a_tr, a_te = logreg(F[tr], F[te])
    print(f"  {name}: training accuracy {a_tr:.3f}, test accuracy {a_te:.3f}")
