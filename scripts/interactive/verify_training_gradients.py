"""Compare the starter notebook to PyTorch autodiff on CPU, without external weights.

Only run on this repository's own built-in example. Notebook cells are code.
Usage: python3 scripts/interactive/verify_training_gradients.py dist
"""
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
import json
import sys

import numpy as np
import torch
import torch.nn.functional as F


def reference(parameters, rows, width, heads):
    """Use PyTorch's causal attention primitive and automatic differentiation."""
    embedding, position, query, key, value, output, up, down, unembed = parameters

    def normalize(x):
        return F.rms_norm(x, (width,), eps=1e-5)

    def block(tokens):
        n = tokens.numel()
        x = F.embedding(tokens, embedding) + position[:n]
        h = normalize(x)

        def split(projection):
            return (h @ projection).reshape(n, heads, -1).transpose(0, 1)

        mixed = F.scaled_dot_product_attention(
            split(query), split(key), split(value), is_causal=True, dropout_p=0.0
        ).transpose(0, 1).reshape(n, width)
        y = x + mixed @ output
        z = y + torch.tanh(normalize(y) @ up) @ down
        return normalize(z) @ unembed

    logits = torch.cat([block(torch.tensor(row[:-1])) for row in rows])
    labels = torch.tensor([token for row in rows for token in row[1:]])
    return F.cross_entropy(logits, labels)


def main():
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "dist") / "en/examples/tiny-gpt.ipynb"
    book = json.loads(path.read_text(encoding="utf-8"))
    scope = {}
    with redirect_stdout(StringIO()):
        for c in book["cells"]:
            if c["cell_type"] == "code":
                exec(compile("".join(c["source"]), c["id"], "exec"), scope)
    torch.set_num_threads(1)
    weights = [torch.tensor(x, dtype=torch.float64, requires_grad=True) for x in scope["w0"]]
    width, heads = scope["D"], scope["H"]
    optimizer = torch.optim.Adam(weights, lr=0.03, betas=(0.9, 0.999), eps=1e-8, foreach=False)
    updates = scope["rates"]
    largest = 0
    pairs = 0
    for step in range(len(updates) + 1):
        optimizer.zero_grad(set_to_none=True)
        loss = reference(weights, scope["examples"], width, heads)
        loss.backward()
        replay = scope["fit"](scope["initial"](), updates[:step], verbose=False)
        gradients = [np.zeros_like(w) for w in replay]
        mean = scope["batch"](replay, scope["examples"], gradients)
        validation = scope["batch"](replay, scope["checks"])
        with torch.no_grad():
            other = reference(weights, scope["checks"], width, heads)
        numbers = [(np.array([loss.item(), other.item()]), np.array([mean, validation]))]
        for w, n, g in zip(weights, replay, gradients):
            numbers.extend([(w.detach().numpy(), n), (w.grad.numpy(), g)])
        for a, b in numbers:
            np.testing.assert_allclose(a, b, rtol=1e-8, atol=1e-9)
            pairs += a.size
            largest = max(largest, float(np.abs(a - b).max()))
        if step < len(updates):
            optimizer.param_groups[0]["lr"] = updates[step]
            optimizer.step()
    print("CPU PyTorch", torch.__version__, "NumPy", np.__version__)
    print("states", len(updates) + 1, "weights, gradients and losses", pairs, "max abs", largest)


if __name__ == "__main__":
    main()
