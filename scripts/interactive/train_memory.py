"""Train the three small recurrent networks used by the memory explainer.

Task: read numbers one at a time, some of them marked; after every step, answer with the
last marked number (0 before any mark). All data is random numbers made by this script.
Run: python3 scripts/interactive/train_memory.py
Writes src/data/memory-nets.json and tests/fixtures/memory-nets.json.
"""

import json
from pathlib import Path

import torch
from torch import nn

ROOT = Path(__file__).resolve().parents[2]
SIZE, LONGEST, STEPS, SEEDS = 2, 20, 6000, 5


def batch(count, length, rng):
    value = torch.rand(count, length, generator=rng) * 2 - 1
    marks = torch.randint(1, 4, (count,), generator=rng)
    mark = (torch.rand(count, length, generator=rng) < (marks / length)[:, None]).float()
    target, held = [], torch.zeros(count)
    for t in range(length):
        held = torch.where(mark[:, t] > 0, value[:, t], held)
        target.append(held)
    return torch.stack([value, mark], -1), torch.stack(target, 1)


class Net(nn.Module):
    def __init__(self, kind, size):
        super().__init__()
        self.cell = {"rnn": nn.RNN, "gru": nn.GRU, "lstm": nn.LSTM}[kind](2, size, batch_first=True)
        self.out = nn.Linear(size, 1)

    def forward(self, x):
        return self.out(self.cell(x)[0])[..., 0]


def train(kind, seed, size=SIZE):
    torch.manual_seed(seed)
    rng = torch.Generator().manual_seed(seed)
    net = Net(kind, size)
    opt = torch.optim.Adam(net.parameters(), 0.01)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, STEPS)
    for _ in range(STEPS):
        length = int(torch.randint(5, LONGEST + 1, (1,), generator=rng))
        x, y = batch(128, length, rng)
        opt.zero_grad()
        ((net(x) - y) ** 2).mean().backward()
        nn.utils.clip_grad_norm_(net.parameters(), 1.0)
        opt.step()
        sched.step()
    return net


def miss(net, length, seed):
    x, y = batch(4000, length, torch.Generator().manual_seed(seed))
    with torch.no_grad():
        return (net(x) - y).abs().mean().item()


def main():
    torch.set_num_threads(1)
    result, fixture = {}, []
    for kind in ("rnn", "gru", "lstm"):
        # Same budget for each kind; the seed is picked on one random set and reported on another.
        nets = [train(kind, s) for s in range(SEEDS)]
        scores = [miss(n, LONGEST, 100) for n in nets]
        net = nets[scores.index(min(scores))]
        with torch.no_grad():
            for p in net.parameters():
                p.copy_(torch.round(p * 1e4) / 1e4)
        print(kind, [round(s, 3) for s in scores], {n: round(miss(net, n, 200), 3) for n in (10, 20, 40)})
        c = net.cell
        grid = lambda m: [[round(v, 4) for v in row] for row in m.tolist()]
        result[kind] = {
            "x": grid(c.weight_ih_l0),
            "h": grid(c.weight_hh_l0),
            # PyTorch keeps two biases; GRU needs the second one apart because of its reset gate.
            "b": [round(v, 4) for v in c.bias_ih_l0.tolist()],
            "b2": [round(v, 4) for v in c.bias_hh_l0.tolist()],
            "out": [round(v, 4) for v in net.out.weight[0].tolist()],
            "bias": round(net.out.bias.item(), 4),
            "miss": {n: round(miss(net, n, 200), 4) for n in (LONGEST, 2 * LONGEST)},
        }
        net.double()
        x, _ = batch(2, 12, torch.Generator().manual_seed(9))
        x = x.double().requires_grad_()
        y = net(x)
        y[:, -1].sum().backward()
        fixture.append({"kind": kind, "input": x.tolist(), "answers": y.tolist(), "slopes": x.grad[..., 0].tolist()})
    # A plain RNN with four memory numbers, for the fairness note on the page.
    wide = [train("rnn", s, 4) for s in range(SEEDS)]
    best = min(wide, key=lambda n: miss(n, LONGEST, 100))
    result["wide"] = {"miss": {n: round(miss(best, n, 200), 4) for n in (LONGEST, 2 * LONGEST)}}
    print(result["wide"])
    (ROOT / "src/data/memory-nets.json").write_text(json.dumps({"size": SIZE, "longest": LONGEST, **result}) + "\n")
    (ROOT / "tests/fixtures/memory-nets.json").write_text(json.dumps(fixture) + "\n")


if __name__ == "__main__":
    main()
