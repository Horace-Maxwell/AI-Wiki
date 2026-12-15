"""Train the tiny picture map (a variational autoencoder) used by the generative explainer.

All training pictures are filled shapes drawn by this script; no outside data is used.
Run: python3 scripts/interactive/train_vae.py
Writes src/data/shape-vae.json and tests/fixtures/shape-vae.json.
"""

import json
import math
import random
from pathlib import Path

import numpy as np
import torch
from torch import nn

SIZE = 14
NAMES = ["circle", "square", "triangle"]
ROOT = Path(__file__).resolve().parents[2]
FINE = 4
YY, XX = (np.mgrid[0 : SIZE * FINE, 0 : SIZE * FINE] + 0.5) / FINE - SIZE / 2


def shape(kind, r):
    """A filled shape in the middle; each pixel holds the share of it that is covered."""
    if kind == 0:
        inside = np.hypot(XX, YY) < r
    elif kind == 1:
        inside = np.maximum(abs(XX), abs(YY)) < 0.88 * r
    else:
        inside = (YY < 0.8 * r) & (YY > 2.0 * abs(XX) / 1.05 - r)
    return inside.reshape(SIZE, FINE, SIZE, FINE).mean((1, 3))


def make(count, seed):
    rng = random.Random(seed)
    kinds = [i % 3 for i in range(count)]
    return torch.tensor(np.stack([shape(k, rng.uniform(2.5, 6.5)) for k in kinds]), dtype=torch.float32).flatten(1), kinds


class Net(nn.Module):
    def __init__(self):
        super().__init__()
        self.e1, self.e2 = nn.Linear(SIZE**2, 24), nn.Linear(24, 4)
        self.d1, self.d2, self.d3 = nn.Linear(2, 24), nn.Linear(24, 24), nn.Linear(24, SIZE**2)

    def encode(self, x):
        middle, logvar = self.e2(torch.tanh(self.e1(x))).chunk(2, 1)
        return middle, logvar

    def decode(self, z):
        return self.d3(torch.tanh(self.d2(torch.tanh(self.d1(z)))))


def losses(net, x, z, middle, logvar):
    redraw = nn.functional.binary_cross_entropy_with_logits(net.decode(z), x, reduction="none").sum(1)
    tidy = 0.5 * (middle**2 + logvar.exp() - 1 - logvar).sum(1)
    return redraw, tidy


def main():
    torch.manual_seed(1)
    x, _ = make(6000, 1)
    tx, kinds = make(600, 2)
    net = Net()
    opt = torch.optim.Adam(net.parameters(), 3e-3)
    epochs = 150
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, epochs)
    for epoch in range(epochs):
        for idx in torch.randperm(len(x)).split(64):
            middle, logvar = net.encode(x[idx])
            z = middle + (0.5 * logvar).exp() * torch.randn_like(middle)
            redraw, tidy = losses(net, x[idx], z, middle, logvar)
            opt.zero_grad()
            (redraw + tidy).mean().backward()
            opt.step()
        sched.step()
    with torch.no_grad():
        for p in net.parameters():
            p.copy_(torch.round(p * 1e3) / 1e3)
        middle, logvar = net.encode(tx)
        redraw, tidy = losses(net, tx, middle, middle, logvar)
        error = (torch.sigmoid(net.decode(middle)) - tx).abs().mean().item()
        print("redraw", redraw.mean().item(), "tidy", tidy.mean().item(), "mean pixel error", error)
        print("parameters", sum(p.numel() for p in net.parameters()))
        for k in range(3):
            pick = [i for i, v in enumerate(kinds) if v == k]
            print(NAMES[k], middle[pick].mean(0).tolist(), middle[pick].std(0).tolist())
        print("all", middle.mean(0).tolist(), middle.std(0).tolist())
    flat = lambda p: [round(v, 3) for v in p.flatten().tolist()]
    layers = {n: {"w": flat(getattr(net, n).weight), "b": flat(getattr(net, n).bias)} for n in ["e1", "e2", "d1", "d2", "d3"]}
    (ROOT / "src/data/shape-vae.json").write_text(json.dumps({
        "size": SIZE, "names": NAMES, "trained": len(x), "pixelError": round(error, 4),
        "params": sum(p.numel() for p in net.parameters()),
        # Where 60 unseen pictures land on the map.
        "places": [[kinds[i], *[round(v, 2) for v in middle[i].tolist()]] for i in range(60)],
        **layers,
    }) + "\n")
    (ROOT / "tests/fixtures/shape-vae.json").write_text(json.dumps({
        "pictures": [[round(v, 6) for v in p.tolist()] for p in tx[:3]],
        "middle": middle[:3].tolist(), "logvar": logvar[:3].tolist(),
        "decoded": torch.sigmoid(net.decode(middle[:3])).tolist(),
        "redraw": redraw[:3].tolist(), "tidy": tidy[:3].tolist(),
    }) + "\n")


if __name__ == "__main__":
    main()
