"""Reproduce one 2 → 3 → 3 → 1 training example. Python 3, standard library.
Choose a parameter as (layer, neuron, incoming index). Use -1 for bias.
层、神经元、输入的下标从 0 开始。最后一个下标为 -1 表示偏置。
"""
from math import exp, log1p, tanh

# Snapshot / 实验快照
W = [[[0.53, -1.11], [-0.11, -1.02], [0.63, -0.05]],
     [[-0.03, -0.81, -0.57], [0.13, -0.73, -1], [0.51, -0.06, 0.7]],
     [[0.91, -0.42, 0.46]]]
B = [[-0.255, 0.205, 0.03], [0.4, 0.05, -0.585], [0.455]]
x, y = [0.6, -0.4], 1
activation = "tanh"
parameter = (0, 1, 0)
h, rate = 0.001, 0.5
# End snapshot / 快照结束


def sigmoid(z):
    return 1 / (1 + exp(-z)) if z >= 0 else exp(z) / (1 + exp(z))


def bend(z):
    if activation == "relu":
        return max(0, z)
    return tanh(z) if activation == "tanh" else sigmoid(z)


def slope(z):
    if activation == "relu":
        return float(z > 0)
    if activation == "tanh":
        return 1 - tanh(z) ** 2
    return sigmoid(z) * sigmoid(-z)


def forward(w, b):
    """a[0] is the input. z is the weighted sum before activation."""
    a, z = [x], []
    for layer in range(3):
        values = [bias + sum(v * u for v, u in zip(row, a[-1]))
                  for row, bias in zip(w[layer], b[layer])]
        z.append(values)
        f = sigmoid if layer == 2 else bend
        a.append([f(v) for v in values])
    s = z[-1][0]
    loss = max(0, -s if y else s) + log1p(exp(-abs(s)))
    return a, z, loss


def backward(w, a, z):
    """δ = ∂loss/∂z. Each hidden output reaches all neurons in the next layer."""
    out = z[2][0]
    delta = [[], [], [-sigmoid(-out) if y else sigmoid(out)]]
    for layer in (1, 0):
        for i, value in enumerate(z[layer]):
            incoming = sum(row[i] * d for row, d in zip(w[layer + 1], delta[layer + 1]))
            delta[layer].append(incoming * slope(value))
    dw = [[[v * d for v in a[l]] for d in delta[l]] for l in range(3)]
    return dw, delta  # derivative for a bias is just δ / 偏置的导数就是 δ


def loss_at(change):
    l, j, i = parameter
    row, n = (B[l], j) if i == -1 else (W[l][j], i)
    original = row[n]
    try:
        row[n] = original + change
        return forward(W, B)[-1]
    finally:
        row[n] = original


a, z, loss = forward(W, B)
dw, db = backward(W, a, z)
l, j, i = parameter
g = db[l][j] if i == -1 else dw[l][j][i]
estimate = (loss_at(h) - loss_at(-h)) / (2 * h)
print("p =", round(a[-1][0], 8), "  loss =", round(loss, 8))
print("backprop =", round(g, 8), "  central =", round(estimate, 8))
print("one parameter only / 只改一个参数", round(loss_at(-rate * g), 8))
# For a smooth loss try h = 0.01, 0.001 and 0.0001. Watch for ReLU corners.
# 试着缩小 h，留意 ReLU 开关是否变化。
