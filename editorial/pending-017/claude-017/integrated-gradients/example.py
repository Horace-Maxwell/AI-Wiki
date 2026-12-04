# Integrated gradients on a tiny hand-built network (original toy model, not real data).
# Forward and backward passes are written out by hand; no autograd library.
import numpy as np

# A 3-input network: two tanh hidden units, sigmoid output.
# Unit 1 reads x1 with a large weight, so it saturates once x1 is large.
W1 = np.array([[3.0, 0.0],
               [0.0, 1.0],
               [0.0, -1.0]])
b1 = np.array([0.0, 0.0])
w2 = np.array([2.0, 1.0])
b2 = -1.0


def F(x):
    h = np.tanh(x @ W1 + b1)
    return 1 / (1 + np.exp(-(h @ w2 + b2)))


def grad_F(x):
    # chain rule: dF/dx = F(1-F) * W1 (w2 * (1 - h^2))
    h = np.tanh(x @ W1 + b1)
    p = 1 / (1 + np.exp(-(h @ w2 + b2)))
    return p * (1 - p) * (W1 @ (w2 * (1 - h ** 2)))


def integrated_gradients(f_grad, x, base, m, rule="right"):
    # Riemann sum along the straight line from base to x; "right" is the paper's Eq. 3
    k = np.arange(1, m + 1) if rule == "right" else np.arange(m) + 0.5
    alphas = k / m
    g = np.array([f_grad(base + a * (x - base)) for a in alphas])
    return (x - base) * g.mean(0)


x = np.array([2.0, 0.5, 0.2])
zero = np.zeros(3)
print("Part 1: a saturated input")
print(f"  F(x) = {F(x):.4f}, F(zero baseline) = {F(zero):.4f}, difference {F(x) - F(zero):.4f}")
g = grad_F(x)
ig = integrated_gradients(grad_F, x, zero, 300, "mid")
print("  gradient at x:        ", np.round(g, 4), f" (x1 entry {g[0]:.1e})")
print("  gradient x input:     ", np.round(g * x, 4))
print("  integrated gradients: ", np.round(ig, 4), f" sum {ig.sum():.4f}")
print(f"  share of IG credited to x1: {ig[0] / ig.sum():.3f}")

print("\nPart 2: completeness error |sum(IG) - (F(x) - F(base))| vs Riemann steps m")
target = F(x) - F(zero)
for m in [1, 2, 5, 10, 20, 50, 100, 300]:
    e_r = abs(integrated_gradients(grad_F, x, zero, m).sum() - target)
    e_m = abs(integrated_gradients(grad_F, x, zero, m, "mid").sum() - target)
    print(f"  m = {m:3d}: right-endpoint error {e_r:.5f} ({100 * e_r / target:5.2f}%), midpoint error {e_m:.6f}")

print("\nPart 3: the baseline changes the answer")
bases = {"(0, 0, 0)": zero, "(2, 0, 0)": np.array([2.0, 0.0, 0.0]), "(1, 0.25, 0.25)": np.array([1.0, 0.25, 0.25])}
for name, base in bases.items():
    a = integrated_gradients(grad_F, x, base, 300, "mid")
    print(f"  baseline {name:16s} F(base) {F(base):.4f}  IG {np.round(a, 4)}  sum {a.sum():.4f}  F(x)-F(base) {F(x) - F(base):.4f}")

print("\nPart 4: the paper's one-ReLU example f(x) = 1 - ReLU(1 - x), baseline 0, input 2")
f1 = lambda t: 1 - max(1 - t, 0.0)
df1 = lambda t: 1.0 if t < 1 else 0.0
print(f"  f(2) - f(0) = {f1(2.0) - f1(0.0):.1f}; gradient at 2 = {df1(2.0):.1f}")
ig1 = 2.0 * np.mean([df1(2.0 * (k + 0.5) / 1000) for k in range(1000)])
print(f"  integrated gradient = {ig1:.3f}")

print("\nPart 5: two functionally equivalent ReLU networks (Appendix B of the paper)")
relu = lambda t: np.maximum(t, 0.0)
step = lambda t: (t > 0).astype(float)


def grad_f(v):  # f = ReLU(ReLU(x1) - 1 - ReLU(x2))
    u = relu(v[0]) - 1 - relu(v[1])
    return step(u) * np.array([step(v[0]), -step(v[1])])


def grad_g(v):  # g = ReLU(ReLU(x1 - 1) - ReLU(x2))
    u = relu(v[0] - 1) - relu(v[1])
    return step(u) * np.array([step(v[0] - 1), -step(v[1])])


xe = np.array([3.0, 1.0])
print("  IG for f:", np.round(integrated_gradients(grad_f, xe, np.zeros(2), 1000, "mid"), 4))
print("  IG for g:", np.round(integrated_gradients(grad_g, xe, np.zeros(2), 1000, "mid"), 4))

print("\nPart 6: min(x1, x2), baseline (0, 0), input (1, 3): IG vs Shapley values")
fm = lambda v: min(v[0], v[1])
grad_m = lambda v: np.array([1.0, 0.0]) if v[0] < v[1] else np.array([0.0, 1.0])
print("  IG:     ", np.round(integrated_gradients(grad_m, np.array([1.0, 3.0]), np.zeros(2), 1000, "mid"), 4))
v00, v10, v01, v11 = fm([0, 0]), fm([1, 0]), fm([0, 3]), fm([1, 3])
phi1 = 0.5 * ((v10 - v00) + (v11 - v01))
phi2 = 0.5 * ((v01 - v00) + (v11 - v10))
print(f"  Shapley: [{phi1:.4f} {phi2:.4f}]")
