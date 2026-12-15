"""Reference answers for tests/descent-lab.test.ts, from PyTorch and scikit-learn.

Run: python3 scripts/interactive/descent_reference.py
"""

import json
from pathlib import Path

import numpy as np
import torch
from sklearn.linear_model import ElasticNet, Ridge

ROOT = Path(__file__).resolve().parents[2]
LANDS = {
    "valley": (lambda x, y: 0.05 * x**2 + y**2, [-3.4, 1.6]),
    "bend": (lambda x, y: 0.2 * (1 - x) ** 2 + (y - x**2) ** 2, [-1.6, 0.4]),
    "saddle": (lambda x, y: 0.5 * y**2 - 0.5 * x**2 + 0.08 * x**4, [-0.02, 2.2]),
    "bowls": (
        lambda x, y: 0.12 * x**2 + 0.3 * y**2 - 0.3 * torch.exp(-4 * ((x + 2) ** 2 + y**2)),
        [-3.2, 1.4],
    ),
}
WALKERS = {
    "sgd": lambda p, lr: torch.optim.SGD(p, lr),
    "momentum": lambda p, lr: torch.optim.SGD(p, lr, momentum=0.9),
    "nesterov": lambda p, lr: torch.optim.SGD(p, lr, momentum=0.9, nesterov=True),
    "adagrad": lambda p, lr: torch.optim.Adagrad(p, lr, eps=1e-8),
    "rmsprop": lambda p, lr: torch.optim.RMSprop(p, lr, alpha=0.9, eps=1e-8),
    "adam": lambda p, lr: torch.optim.Adam(p, lr),
}


def main():
    torch.set_default_dtype(torch.float64)
    paths = {}
    for land, (f, start) in LANDS.items():
        for name, make in WALKERS.items():
            p = torch.tensor(start, requires_grad=True)
            opt = make([p], 0.05)
            path = []
            for _ in range(60):
                opt.zero_grad()
                f(p[0], p[1]).backward()
                opt.step()
                path.append(p.tolist())
            paths[f"{land} {name}"] = [path[0], path[9], path[59]]
    rng = np.random.default_rng(3)
    x = np.sort(rng.uniform(-1, 1, 12))
    y = np.sin(2.6 * x) * 0.8 + 0.2 * rng.normal(size=12)
    X = np.exp(-((x[:, None] - np.linspace(-1, 1, 15)) ** 2) / (2 * 0.16**2))
    square = Ridge(alpha=12 * 0.01, tol=1e-12).fit(X, y)
    # scikit-learn halves the squared error, so its penalty is halved too.
    absolute = ElasticNet(alpha=0.01 / 2 + 1e-7, l1_ratio=0.005 / (0.005 + 1e-7), tol=1e-14, max_iter=1_000_000).fit(X, y)
    (ROOT / "tests/fixtures/descent-lab.json").write_text(json.dumps({
        "paths": paths,
        "data": [{"x": a, "y": b} for a, b in zip(x.tolist(), y.tolist())],
        "square": {"w": square.coef_.tolist(), "b": float(square.intercept_)},
        "absolute": {"w": absolute.coef_.tolist(), "b": float(absolute.intercept_)},
    }) + "\n")


if __name__ == "__main__":
    main()
