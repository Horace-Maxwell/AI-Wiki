"""Reproduce the grid experiment in van Hasselt (2010), Figure 2.

Optional extension to AI Wiki project 11. Run with NumPy 1.26.4 and Python 3.12.
See the bilingual REPLICATION.md for assumptions and aggregation.
图 2 的格子实验。实现细节、输出解释、复现条件见 REPLICATION.md。
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np

DISCOUNT = .95
START, GOAL = 6, 2
ACTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]
SEEDS = ((1., False, 731), (1., True, 732), (.8, False, 733), (.8, True, 734))


def destination(s: int, a: int) -> int:
    """An action in the goal ends the episode. The next decision is at START."""
    if s == GOAL:
        return START
    r, c = divmod(s, 3)
    dr, dc = ACTIONS[a]
    r, c = r + dr, c + dc
    return 3*r+c if 0 <= r < 3 and 0 <= c < 3 else s


NEXT = np.array([[destination(s, a) for a in range(4)] for s in range(9)])


def greedy(rows, u):
    """Choose uniformly from all tied best actions with one uniform draw per row."""
    tied = rows == rows.max(axis=1, keepdims=True)
    n = (u * tied.sum(axis=1)).astype(np.intp)
    # At most three earlier columns can be skipped.
    return (tied.cumsum(axis=1) <= n[:, None]).sum(axis=1)


def summary(x):
    """Standard error over independent runs. Never count individual steps as runs."""
    return [round(float(x.mean()), 8), round(float(x.std(ddof=1)/math.sqrt(x.size)), 8)]


def run(power, double, seed, runs, steps, block, trace=False):
    """Each row is a separate training run. A block groups consecutive time steps."""
    rng = np.random.default_rng(seed)
    row = np.arange(runs)
    q = np.zeros((2 if double else 1, runs, 9, 4))
    counts = np.zeros(q.shape, dtype=np.int32)
    visits = np.zeros((runs, 9), dtype=np.int32)
    s = np.full(runs, START)
    reward_sum = np.zeros(runs)
    history = []
    for step in range(1, steps+1):
        explore, random_action, tie, noise, coin, next_tie = rng.random((6, runs))
        visits[row, s] += 1
        eps = 1/np.sqrt(visits[row, s])
        policy = q[0, row, s]
        if double:
            policy = (policy + q[1, row, s])/2
        a = np.where(explore < eps, (random_action*4).astype(np.intp), greedy(policy, tie))
        terminal = s == GOAL
        reward = np.where(terminal, 5., np.where(noise < .5, -12., 10.))
        nxt = NEXT[s, a]
        if double:
            update = (coin >= .5).astype(np.intp)
            best = greedy(q[update, row, nxt], next_tie)
            future = q[1-update, row, nxt, best]
        else:
            update = 0
            future = q[0, row, nxt].max(axis=1)
        target = reward + np.where(terminal, 0., DISCOUNT*future)
        idx = update, row, s, a
        counts[idx] += 1
        old = q[idx]
        q[idx] = old + (target-old)/np.power(counts[idx], power)
        reward_sum += reward
        s = nxt
        if step % block == 0:
            # For Double Q use max_a of the behavior-policy table (A+B)/2.
            values = q[:, :, START, :].mean(axis=0).max(axis=1)
            history.append([step, *summary(reward_sum/block), *summary(values)])
            reward_sum.fill(0)
    if trace:
        return q, visits, counts, history
    return dict(power=power, method="double" if double else "q", seed=seed, rows=history)


def verify():
    """Replay a small common tape with a scalar loop and independent transition code."""
    assert destination(0, 0) == 0 and destination(1, 3) == GOAL
    assert all(destination(GOAL, a) == START for a in range(4))
    assert math.isclose(5*DISCOUNT**4 - sum(DISCOUNT**i for i in range(4)), .36265625)

    def choose(values, u):
        best = [i for i, v in enumerate(values) if v == max(values)]
        return best[int(u*len(best))]

    runs, steps, block = 9, 600, 100
    for power, double, seed in SEEDS:
        q, visits, counts, history = run(power, double, seed, runs, steps, block, True)
        rng = np.random.default_rng(seed)
        tape = rng.random((steps, 6, runs))
        totals = np.zeros((steps//block, runs))
        estimates = np.zeros_like(totals)
        for k in range(runs):
            t = np.zeros((2 if double else 1, 9, 4))
            n = np.zeros_like(t)
            seen = [0]*9
            s = START
            for j, (roll, pick, tie, noise, flag, tie2) in enumerate(tape[:, :, k]):
                seen[s] += 1
                values = t[:, s].mean(axis=0)
                a = int(4*pick) if roll < 1/math.sqrt(seen[s]) else choose(values, tie)
                r, c = divmod(s, 3)
                r1, c1 = [r-1, r+1, r, r][a], [c, c, c-1, c+1][a]
                nxt = r1*3+c1 if min(r1, c1) >= 0 and max(r1, c1) <= 2 else s
                m = int(double and flag >= .5)
                reward = 10 if noise >= .5 else -12
                if s == GOAL:
                    reward, nxt, target = 5, START, 5
                else:
                    b = choose(t[m, nxt], tie2)
                    target = reward + DISCOUNT*t[(1-m) if double else 0, nxt, b]
                n[m, s, a] += 1
                t[m, s, a] += (target-t[m, s, a])/(n[m, s, a]**power)
                s = nxt
                totals[j//block, k] += reward/block
                if (j+1) % block == 0:
                    estimates[j//block, k] = max(t[:, START].mean(axis=0))
            np.testing.assert_array_equal(visits[k], seen)
            np.testing.assert_array_equal(counts[:, k], n)
            np.testing.assert_allclose(q[:, k], t, atol=1e-10, rtol=1e-10)
        for item, rewards, est in zip(history, totals, estimates):
            np.testing.assert_allclose(item[1:], summary(rewards)+summary(est), atol=2e-8)
        assert counts[:, :, GOAL, :].sum() > 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--full', action='store_true', help='four arms × 10,000 runs × 10,000 steps')
    parser.add_argument('--check', action='store_true', help='scalar vs vector checks only')
    parser.add_argument('--out', type=Path, help='write JSON to this file')
    args = parser.parse_args()
    verify()
    if args.check:
        print('4 scalar cross-checks × 9 runs × 600 transitions passed')
        return
    runs, steps = (10000, 10000) if args.full else (200, 2000)
    result = dict(runs=runs, steps=steps, block=100, discount=DISCOUNT, arms=[])
    for params in SEEDS:
        arm = run(*params, runs, steps, result['block'])
        result['arms'].append(arm)
        print(arm['power'], arm['method'], 'last [step, reward, SE, max Q, SE]', arm['rows'][-1], flush=True)
    if args.out:
        args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
