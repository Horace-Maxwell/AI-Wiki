# Toy, synthetic: physics-informed fitting of a 1-D Poisson problem u'' = f on [0, 1].
# Model: one fixed tanh feature layer plus a trained linear output layer.
# Second derivatives are written out by hand; no autodiff library.
import numpy as np

rng = np.random.default_rng(0)
H = 40
centres = np.linspace(-0.1, 1.1, H)
slopes = np.where(np.arange(H) % 2 == 0, 6.0, 14.0)
P = H + 2  # tanh features, constant, x


def features(x):
    t = np.tanh(slopes * (x[:, None] - centres))
    phi = np.hstack([t, np.ones((len(x), 1)), x[:, None]])
    phi_xx = np.hstack([slopes ** 2 * (-2.0 * t * (1.0 - t ** 2)), np.zeros((len(x), 2))])
    return phi, phi_xx


def solve_loss(terms, ridge=1e-10):
    # minimise sum_j weight_j * mean((A_j w - b_j)^2) exactly (the loss is quadratic in w)
    G = ridge * np.eye(P)
    r = np.zeros(P)
    for A, b, weight in terms:
        G += weight * A.T @ A / len(b)
        r += weight * A.T @ b / len(b)
    return np.linalg.solve(G, r)


x_test = np.linspace(0.0, 1.0, 1001)
phi_test, _ = features(x_test)
x_col = np.linspace(0.0, 1.0, 50)
phi_col, phixx_col = features(x_col)
x_bc = np.array([0.0, 1.0])
phi_bc, _ = features(x_bc)


def rel_err(w, u):
    return np.linalg.norm(phi_test @ w - u(x_test)) / np.linalg.norm(u(x_test))


def u1(x):
    return np.sin(np.pi * x) + 0.5 * x


def f1(x):
    return -np.pi ** 2 * np.sin(np.pi * x)


x_dat = np.array([0.05, 0.15, 0.25, 0.35, 0.45])
phi_dat, _ = features(x_dat)
y_dat = u1(x_dat) + 0.02 * rng.standard_normal(len(x_dat))

R = (phixx_col, f1(x_col), 1.0)
B = (phi_bc, u1(x_bc), 1.0)
D = (phi_dat, y_dat, 1.0)
cases = [
    ("data only (5 noisy points in [0.05, 0.45])", [D]),
    ("residual only (no boundary, no data)", [R]),
    ("residual + data (no boundary)", [R, D]),
    ("residual + boundary (no data)", [R, B]),
    ("residual + boundary + noisy data", [R, B, D]),
]
print("Part 1: u'' = -pi^2 sin(pi x), exact u = sin(pi x) + 0.5 x")
print("loss terms used                              rel. L2 error")
for name, terms in cases:
    print(f"{name:44s} {rel_err(solve_loss(terms), u1):.2e}")

print("Part 2: gradient descent, exact u = sin(C x), residual + boundary loss")
H_r = 2.0 * phixx_col.T @ phixx_col / len(x_col)
H_b = 2.0 * phi_bc.T @ phi_bc / len(x_bc)
eig_r, eig_b = np.linalg.eigvalsh(H_r)[-1], np.linalg.eigvalsh(H_b)[-1]
lam_bal = eig_r / eig_b
print(f"largest Hessian eigenvalue: residual {eig_r:.1f}, boundary {eig_b:.2f}, ratio {lam_bal:.1f}")
print("   C  lambda_b  |grad Lr|/|grad Lb| at start   Lb after      rel. L2 error")
STEPS = 20000
for C in [1.0, 4.0, 8.0]:
    g = -C ** 2 * np.sin(C * x_col)
    h = np.sin(C * x_bc)
    for lam in [1.0, lam_bal]:
        eta = 1.0 / np.linalg.eigvalsh(H_r + lam * H_b)[-1]
        w = np.zeros(P)
        g_r0 = np.abs(H_r @ w - 2.0 * phixx_col.T @ g / len(x_col)).mean()
        g_b0 = np.abs(H_b @ w - 2.0 * phi_bc.T @ h / len(x_bc)).mean()
        for _ in range(STEPS):
            grad = 2.0 * phixx_col.T @ (phixx_col @ w - g) / len(x_col)
            grad += lam * 2.0 * phi_bc.T @ (phi_bc @ w - h) / len(x_bc)
            w -= eta * grad
        L_b = np.mean((phi_bc @ w - h) ** 2)
        err = rel_err(w, lambda x: np.sin(C * x))
        print(f"{C:4.0f}  {lam:8.1f}  {g_r0 / g_b0:27.1f}   {L_b:.2e}      {err:.2e}")
