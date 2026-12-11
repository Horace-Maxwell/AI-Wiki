import math
import numpy as np

# Part 1: f-I curve of a leaky integrate-and-fire (LIF) neuron.
# tau dU/dt = -U + I, spike when U >= 1, reset to 0, then a refractory pause.
DT, TAU, T_REF, SIM_MS = 0.1, 20.0, 2.0, 1000.0


def lif_rate(current):
    u, ref, spikes = 0.0, 0.0, 0
    for _ in range(int(SIM_MS / DT)):
        if ref > 0:
            ref -= DT
            continue
        u += DT / TAU * (-u + current)
        if u >= 1.0:
            spikes += 1
            u, ref = 0.0, T_REF
    return spikes / (SIM_MS / 1000.0)


def analytic_rate(current):
    if current <= 1.0:
        return 0.0
    return 1000.0 / (T_REF + TAU * math.log(current / (current - 1.0)))


print("Part 1: LIF f-I curve (tau=20 ms, threshold 1, refractory 2 ms)")
print("  input I | simulated Hz | formula Hz")
for i_in in [0.9, 1.0, 1.1, 1.5, 2.0, 3.0, 5.0]:
    print(f"  {i_in:7.1f} | {lif_rate(i_in):12.1f} | {analytic_rate(i_in):10.1f}")

# Part 2: rate code versus latency code for one value x in [0, 1].
rng = np.random.default_rng(20)
WINDOW, MAX_HZ, TRIALS = 100, 100.0, 200
print("\nPart 2: coding x in a 100 ms window (1 ms bins)")
print("  x   | rate: mean spikes | rate: decode sd | latency: spike at ms | latency: spikes")
for x in [0.2, 0.5, 0.8]:
    p = x * MAX_HZ / 1000.0
    counts = (rng.random((TRIALS, WINDOW)) < p).sum(axis=1)
    decoded = counts / (MAX_HZ * WINDOW / 1000.0)
    t_spike = round((1.0 - x) * (WINDOW - 1))
    print(f"  {x:.1f} | {counts.mean():17.2f} | {decoded.std():15.3f} | {t_spike:20d} | {1:15d}")

# Part 3: pair-based STDP window, dt = t_post - t_pre (ms).
A_PLUS, A_MINUS, TAU_PLUS, TAU_MINUS = 0.010, 0.012, 10.0, 10.0


def stdp(dt_ms):
    if dt_ms > 0:
        return A_PLUS * math.exp(-dt_ms / TAU_PLUS)
    return -A_MINUS * math.exp(dt_ms / TAU_MINUS)


print("\nPart 3: STDP window (A+=0.010, A-=0.012, tau+=tau-=10 ms)")
print("  " + "  ".join(f"{d:+d}ms:{stdp(d):+.4f}" for d in [-40, -20, -10, -5, 5, 10, 20, 40]))
print(f"  60 pairings at +10 ms: total dw = {60 * stdp(10):+.4f}; at -10 ms: {60 * stdp(-10):+.4f}")

# Part 4: one-layer SNN trained with a fast-sigmoid surrogate gradient.
# Discrete time: I[n+1] = a I[n] + W S_in[n];  U[n+1] = b U[n] + I[n] - S[n];  S[n] = H(U[n] - 1).
N_IN, STEPS, N_OUT = 40, 60, 2
ALPHA, BETA, LAM, LR, EPOCHS = math.exp(-1 / 5), math.exp(-1 / 10), 5.0, 0.005, 40
templates = rng.integers(5, 46, size=(N_OUT, N_IN))


def make_set(n_per_class):
    xs, ys = [], []
    for c in range(N_OUT):
        for _ in range(n_per_class):
            s = np.zeros((STEPS, N_IN))
            t = np.clip(templates[c] + rng.integers(-2, 3, size=N_IN), 0, STEPS - 1)
            keep = rng.random(N_IN) > 0.1
            s[t[keep], np.arange(N_IN)[keep]] = 1.0
            xs.append(s)
            ys.append(c)
    return np.array(xs), np.array(ys)


x_train, y_train = make_set(100)
x_test, y_test = make_set(100)


def input_traces(x):
    ti = np.zeros((x.shape[0], N_IN))
    tu = np.zeros((x.shape[0], N_IN))
    out = np.zeros_like(x)
    for n in range(STEPS):
        out[:, n] = tu
        tu = BETA * tu + ti
        ti = ALPHA * ti + x[:, n]
    return out


def forward(w, x):
    batch = x.shape[0]
    i_syn = np.zeros((batch, N_OUT))
    u = np.zeros((batch, N_OUT))
    us = np.zeros((batch, STEPS, N_OUT))
    ss = np.zeros((batch, STEPS, N_OUT))
    for n in range(STEPS):
        s = (u >= 1.0).astype(float)
        us[:, n], ss[:, n] = u, s
        u = BETA * u + i_syn - s
        i_syn = ALPHA * i_syn + x[:, n] @ w.T
    return us, ss


def evaluate(w, x, y):
    _, ss = forward(w, x)
    counts = ss.sum(axis=1)
    ties = counts[:, 0] == counts[:, 1]
    correct = (counts.argmax(axis=1) == y) & ~ties
    return correct.mean(), ties.mean(), counts


w_init = rng.normal(0.05, 0.02, size=(N_OUT, N_IN))
tr_train = input_traces(x_train)
acc0, tie0, c0 = evaluate(w_init, x_test, y_test)
print("\nPart 4: one-layer SNN, 40 inputs x 60 steps, 2 output LIF neurons, synthetic data")
print("  each input fires about once per sample, so only spike timing separates the classes")
print(f"  mean input spikes per sample: class 0 {x_test[y_test == 0].sum(axis=(1, 2)).mean():.1f}, "
      f"class 1 {x_test[y_test == 1].sum(axis=(1, 2)).mean():.1f}")
print(f"  before training: test accuracy {acc0:.3f} (ties {tie0:.3f}), mean output spikes {c0.sum(axis=1).mean():.2f}")


def train(lr, report):
    w = w_init.copy()
    at_threshold = 0
    for epoch in range(EPOCHS + 1):
        us, ss = forward(w, x_train)
        at_threshold += int(np.count_nonzero(us == 1.0))
        counts = ss.sum(axis=1)
        z = counts - counts.max(axis=1, keepdims=True)
        prob = np.exp(z) / np.exp(z).sum(axis=1, keepdims=True)
        onehot = np.eye(N_OUT)[y_train]
        loss = -np.log(prob[np.arange(len(y_train)), y_train] + 1e-12).mean()
        surrogate = 1.0 / (1.0 + LAM * np.abs(us - 1.0)) ** 2
        dcount_dw = np.einsum("bnk,bnj->bkj", surrogate, tr_train)
        grad = np.einsum("bk,bkj->kj", prob - onehot, dcount_dw) / len(y_train)
        if report and epoch in (0, 10, 20, 40):
            acc, tie, _ = evaluate(w, x_train, y_train)
            print(f"  epoch {epoch:2d}: train loss {loss:.4f}, train accuracy {acc:.3f}, ties {tie:.3f}")
        if epoch < EPOCHS:
            w -= lr * grad
    return w, at_threshold


print(f"  learning rate {LR}:")
w, at_threshold = train(LR, True)
acc1, tie1, c1 = evaluate(w, x_test, y_test)
print(f"  membrane values exactly at threshold (everywhere else the step derivative is 0): {at_threshold}")
print(f"  after training: test accuracy {acc1:.3f} (ties {tie1:.3f})")
for c in range(N_OUT):
    m = c1[y_test == c].mean(axis=0)
    print(f"  class {c} test samples: mean spikes out0 {m[0]:.2f}, out1 {m[1]:.2f}")
w_big, _ = train(10 * LR, False)
acc2, tie2, c2 = evaluate(w_big, x_test, y_test)
print(f"  same run with learning rate {10 * LR:.2f}: test accuracy {acc2:.3f} (ties {tie2:.3f}), "
      f"mean output spikes {c2.sum(axis=1).mean():.2f}")
