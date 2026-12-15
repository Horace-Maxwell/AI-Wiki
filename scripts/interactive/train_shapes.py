"""Train the tiny shape recogniser used by the convolution explainer.

All training pictures are drawn by this script; no outside data is used.
Run: python3 scripts/interactive/train_shapes.py
Writes src/data/shape-cnn.json and tests/fixtures/shape-cnn.json.
"""

import json
import math
import random
from pathlib import Path

import numpy as np
import torch
from torch import nn

SIZE = 22
NAMES = ["circle", "square", "triangle", "cross"]
ROOT = Path(__file__).resolve().parents[2]
YY, XX = np.mgrid[0:SIZE, 0:SIZE] + 0.5


def stroke(points, radius):
    """Same brush as src/lib/shape-cnn.ts: solid inside the radius, one soft pixel outside."""
    out = np.zeros((SIZE, SIZE))
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        dx, dy = x1 - x0, y1 - y0
        t = np.clip(((XX - x0) * dx + (YY - y0) * dy) / (dx * dx + dy * dy + 1e-9), 0, 1)
        d = np.hypot(XX - x0 - t * dx, YY - y0 - t * dy)
        out = np.maximum(out, np.clip(radius + 0.5 - d, 0, 1))
    return out


def shape(kind, rng):
    r = rng.uniform(4.5, 9)
    cx, cy = (rng.uniform(r + 1, SIZE - r - 1) for _ in "xy")
    sx, sy = rng.uniform(0.8, 1.15), rng.uniform(0.8, 1.15)
    tilt = rng.uniform(-0.22, 0.22)
    shake = rng.uniform(0, 0.45)

    def place(a, b):
        x, y = a * r * sx, b * r * sy
        return (
            cx + x * math.cos(tilt) - y * math.sin(tilt) + rng.gauss(0, shake),
            cy + x * math.sin(tilt) + y * math.cos(tilt) + rng.gauss(0, shake),
        )

    if kind == 0:
        start, gap = rng.uniform(0, 6.28), rng.uniform(-0.3, 0.2)
        turns = [start + (2 * math.pi - gap) * i / 20 for i in range(21)]
        shake /= 2
        lines = [[place(math.cos(a), math.sin(a)) for a in turns]]
    elif kind == 1:
        c = [place(*p) for p in [(-0.85, -0.85), (0.85, -0.85), (0.85, 0.85), (-0.85, 0.85)]]
        lines = [c + [c[0]]]
    elif kind == 2:
        top = rng.uniform(-0.25, 0.25)
        c = [place(*p) for p in [(top, -1), (0.95, 0.8), (-0.95, 0.8)]]
        lines = [c + [c[0]]]
    else:
        if rng.random() < 0.5:
            ends = [[(-0.8, -0.8), (0.8, 0.8)], [(0.8, -0.8), (-0.8, 0.8)]]
        else:
            ends = [[(0, -1), (0, 1)], [(-1, 0), (1, 0)]]
        lines = [[place(*p) for p in line] for line in ends]
    radius = rng.uniform(0.5, 1.2)
    return np.max([stroke(line, radius) for line in lines], axis=0)


def make(count, seed):
    rng = random.Random(seed)
    labels = [i % 4 for i in range(count)]
    x = np.stack([shape(k, rng) for k in labels])
    return torch.tensor(x, dtype=torch.float32)[:, None], torch.tensor(labels)


class Net(nn.Module):
    def __init__(self):
        super().__init__()
        self.c1, self.c2, self.out = nn.Conv2d(1, 6, 3), nn.Conv2d(6, 8, 3), nn.Linear(8 * 16, 4)

    def forward(self, x):
        x = torch.max_pool2d(torch.relu(self.c1(x)), 2)  # 20 → 10
        x = torch.max_pool2d(torch.relu(self.c2(x)), 2)  # 8 → 4
        return self.out(x.flatten(1))


def main():
    torch.manual_seed(1)
    x, y = make(16000, 1)
    tx, ty = make(4000, 2)
    net = Net()
    opt = torch.optim.AdamW(net.parameters(), 3e-3, weight_decay=0.02)
    epochs = 30
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, epochs)
    for epoch in range(epochs):
        for idx in torch.randperm(len(x)).split(64):
            opt.zero_grad()
            nn.functional.cross_entropy(net(x[idx]), y[idx], label_smoothing=0.05).backward()
            opt.step()
        sched.step()
    with torch.no_grad():
        for p in net.parameters():
            p.copy_(torch.round(p * 1e4) / 1e4)
        acc = (net(tx).argmax(1) == ty).float().mean().item()
        print("test accuracy", acc, "parameters", sum(p.numel() for p in net.parameters()))
        for k in range(4):
            print(NAMES[k], (net(tx[ty == k]).argmax(1) == k).float().mean().item())
        logits = net(tx[:4])
    flat = lambda p: [round(v, 4) for v in p.flatten().tolist()]
    (ROOT / "src/data/shape-cnn.json").write_text(json.dumps({
        "size": SIZE, "names": NAMES, "trained": len(x), "tested": len(tx), "accuracy": round(acc, 4),
        "params": sum(p.numel() for p in net.parameters()),
        "c1": {"w": flat(net.c1.weight), "b": flat(net.c1.bias)},
        "c2": {"w": flat(net.c2.weight), "b": flat(net.c2.bias)},
        "out": {"w": flat(net.out.weight), "b": flat(net.out.bias)},
    }) + "\n")
    (ROOT / "tests/fixtures/shape-cnn.json").write_text(json.dumps({
        "pictures": [[round(v, 6) for v in p.flatten().tolist()] for p in tx[:4]],
        "logits": logits.tolist(),
    }) + "\n")


if __name__ == "__main__":
    main()
