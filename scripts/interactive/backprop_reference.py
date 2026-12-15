"""Slopes from PyTorch autograd, used to check src/lib/backprop-net.ts.

Run: python3 scripts/interactive/backprop_reference.py
"""

import json
from pathlib import Path

import torch

torch.manual_seed(5)
torch.set_default_dtype(torch.float64)
SHAPE = [2, 3, 3, 1]
bends = {"tanh": torch.tanh, "relu": torch.relu, "sigmoid": torch.sigmoid}
cases = []
for name, bend in bends.items():
    for side in (0, 1):
        w = [(torch.rand(b, a) * 3 - 1.5).requires_grad_() for a, b in zip(SHAPE, SHAPE[1:])]
        b = [(torch.rand(n) - 0.3).requires_grad_() for n in SHAPE[1:]]
        x = torch.rand(2) * 2 - 1
        value, kept = x, []
        for layer in range(3):
            z = w[layer] @ value + b[layer]
            value = bend(z) if layer < 2 else torch.sigmoid(z)
            value.retain_grad()
            kept.append(value)
        p = value[0]
        loss = -(torch.log(p) if side else torch.log(1 - p))
        loss.backward()
        grads = lambda items: [t.grad.tolist() for t in items]
        cases.append({
            "bend": name, "side": side, "input": x.tolist(), "loss": loss.item(),
            "w": [t.tolist() for t in w], "b": [t.tolist() for t in b],
            "dw": grads(w), "db": grads(b), "da": grads(kept),
        })
out = Path(__file__).resolve().parents[2] / "tests/fixtures/backprop-net.json"
out.write_text(json.dumps(cases) + "\n")
