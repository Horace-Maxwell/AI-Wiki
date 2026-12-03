import numpy as np

# Synthetic fusion of two estimates of the same 2-D state (original toy, not real sensors).
# Compares naive (independence-assuming) fusion, optimal fusion with known cross-covariance
# (Bar-Shalom/Campo form) and covariance intersection (CI).


def inv2(m):
    a, b, c, d = m[0, 0], m[0, 1], m[1, 0], m[1, 1]
    return np.array([[d, -b], [-c, a]]) / (a * d - b * c)


def naive(CA, CB):
    P = inv2(inv2(CA) + inv2(CB))
    return P @ inv2(CA), P @ inv2(CB), P


def optimal(CA, CB, CAB):
    R = CA + CB - CAB - CAB.T
    Ri = inv2(R)
    KA = (CB - CAB.T) @ Ri
    KB = (CA - CAB) @ Ri
    P = CA - (CA - CAB) @ Ri @ (CA - CAB).T
    return KA, KB, P


def ci(CA, CB, w):
    P = inv2(w * inv2(CA) + (1 - w) * inv2(CB))
    return w * P @ inv2(CA), (1 - w) * P @ inv2(CB), P


def best_ci(CA, CB):
    ws = np.linspace(0.0, 1.0, 1001)
    tr = [np.trace(ci(CA, CB, w)[2]) for w in ws]
    w = ws[int(np.argmin(tr))]
    return (w,) + ci(CA, CB, w)


def true_cov(KA, KB, CA, CB, CAB):
    return KA @ CA @ KA.T + KA @ CAB @ KB.T + KB @ CAB.T @ KA.T + KB @ CB @ KB.T


def fmt(m):
    return "[" + "; ".join(" ".join(f"{round(v, 4) + 0.0:7.4f}" for v in row) for row in m) + "]"


# common error c (shared by both estimates) plus independent errors a, b
Cc = 1.5 * np.eye(2)
Ca = np.diag([0.5, 3.5])
Cb = np.diag([3.5, 0.5])
CA, CB, CAB = Cc + Ca, Cc + Cb, Cc

print("== 1. covariances of the two estimates ==")
print(f"CA  = {fmt(CA)}")
print(f"CB  = {fmt(CB)}")
print(f"CAB = {fmt(CAB)}  (true cross-covariance from the shared error)")

rng = np.random.default_rng(16)
M = 200000
c = rng.normal(size=(M, 2)) * np.sqrt(np.diag(Cc))
eA = c + rng.normal(size=(M, 2)) * np.sqrt(np.diag(Ca))
eB = c + rng.normal(size=(M, 2)) * np.sqrt(np.diag(Cb))

rows = []
KA, KB, P = naive(CA, CB)
rows.append(("naive (assume CAB = 0)", KA, KB, P))
KA, KB, P = optimal(CA, CB, CAB)
rows.append(("optimal, CAB known", KA, KB, P))
w, KA, KB, P = best_ci(CA, CB)
rows.append((f"CI, w = {w:.3f}", KA, KB, P))

print("\n== 2. claimed vs actual error covariance of the fused estimate ==")
for name, KA, KB, P in rows:
    T = true_cov(KA, KB, CA, CB, CAB)
    e = eA @ KA.T + eB @ KB.T
    emp = e.T @ e / M
    nees = np.mean(np.einsum("ij,jk,ik->i", e, inv2(P), e))
    ok = np.min(np.linalg.eigvalsh(P - T)) >= -1e-12
    print(f"{name}:")
    print(f"  claimed P  = {fmt(P)}  trace {np.trace(P):.4f}")
    print(f"  actual     = {fmt(T)}  trace {np.trace(T):.4f}  (Monte Carlo trace {np.trace(emp):.4f})")
    print(f"  mean NEES {nees:.3f} (2.0 if claimed = actual); claimed >= actual: {ok}")

print("\n== 3. CI bound holds for every admissible cross-covariance ==")
w, KA, KB, Pci = best_ci(CA, CB)
worst = np.inf
for s in np.linspace(-1.0, 1.0, 41):
    for t in np.linspace(-1.0, 1.0, 41):
        X = np.diag([s * np.sqrt(CA[0, 0] * CB[0, 0]), t * np.sqrt(CA[1, 1] * CB[1, 1])])
        T = true_cov(KA, KB, CA, CB, X)
        worst = min(worst, np.min(np.linalg.eigvalsh(Pci - T)))
print(f"min eigenvalue of (CI bound - actual) over 41 x 41 diagonal cross-covariances: {worst:.4f}")
KA, KB, P = naive(CA, CB)
worst_n = np.inf
for s in np.linspace(-1.0, 1.0, 41):
    X = np.diag([s * np.sqrt(CA[0, 0] * CB[0, 0])] * 2)
    worst_n = min(worst_n, np.min(np.linalg.eigvalsh(P - true_cov(KA, KB, CA, CB, X))))
print(f"same check for the naive bound: {worst_n:.4f} (negative = overconfident)")

print("\n== 4. price of CI when the errors really are independent ==")
Z = np.zeros((2, 2))
_, _, Popt0 = optimal(Ca, Cb, Z)
w0, _, _, Pci0 = best_ci(Ca, Cb)
print("CA = diag(0.5, 3.5), CB = diag(3.5, 0.5), truly independent")
print(f"optimal trace {np.trace(Popt0):.4f}, CI trace {np.trace(Pci0):.4f} (w = {w0:.3f})")

print("\n== 5. double counting: two nodes repeatedly fuse each other's estimate, no new data ==")
p_naive = 1.0
p_ci = 1.0
for k in range(1, 6):
    p_naive = 1.0 / (1.0 / p_naive + 1.0 / p_naive)
    p_ci = 1.0 / (0.5 / p_ci + 0.5 / p_ci)
    print(f"  round {k}: naive claimed variance {p_naive:.4f}, CI variance {p_ci:.4f}, actual 1.0000")
