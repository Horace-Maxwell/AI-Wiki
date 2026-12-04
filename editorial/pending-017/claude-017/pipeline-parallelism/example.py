from fractions import Fraction

TF, TB = 1, 2


def gpipe_order(p, m):
    return [[("F", i, s) for i in range(m)] + [("B", i, s) for i in range(m)] for s in range(p)]


def one_f_one_b_order(p, m):
    orders = []
    for s in range(p):
        warm = min(p - 1 - s, m)
        ops = [("F", i, s) for i in range(warm)]
        f, b = warm, 0
        while b < m:
            if f < m:
                ops.append(("F", f, s))
                f += 1
            ops.append(("B", b, s))
            b += 1
        orders.append(ops)
    return orders


def interleaved_order(p, m, v):
    orders = []
    for d in range(p):
        fwd = [(i, c * p + d) for g in range(m // p) for c in range(v) for i in range(g * p, g * p + p)]
        bwd = [(i, c * p + d) for g in range(m // p) for c in reversed(range(v)) for i in range(g * p, g * p + p)]
        warm = min(len(fwd), 2 * (p - 1 - d) + (v - 1) * p)
        ops = [("F",) + x for x in fwd[:warm]]
        f, b = warm, 0
        while b < len(bwd):
            if f < len(fwd):
                ops.append(("F",) + fwd[f])
                f += 1
            ops.append(("B",) + bwd[b])
            b += 1
        orders.append(ops)
    return orders


def simulate(orders, n_stages, tf, tb):
    done, nxt, free = {}, [0] * len(orders), [Fraction(0)] * len(orders)
    timeline = [[] for _ in orders]
    remaining = sum(len(o) for o in orders)
    while remaining:
        progressed = False
        for d, ops in enumerate(orders):
            if nxt[d] == len(ops):
                continue
            kind, i, s = ops[nxt[d]]
            if kind == "F":
                deps = [("F", i, s - 1)] if s > 0 else []
            else:
                deps = [("F", i, s)] + ([("B", i, s + 1)] if s < n_stages - 1 else [])
            if all(x in done for x in deps):
                start = max([free[d]] + [done[x] for x in deps])
                end = start + (tf if kind == "F" else tb)
                done[(kind, i, s)] = end
                free[d] = end
                timeline[d].append((start, end, kind, i, s))
                nxt[d] += 1
                remaining -= 1
                progressed = True
        if not progressed:
            raise RuntimeError("deadlock")
    makespan = max(free)
    busy = sum(e - st for row in timeline for st, e, *_ in row)
    bubble = 1 - busy / (len(orders) * makespan)
    peak = []
    for row in timeline:
        events = []
        for st, e, kind, i, s in row:
            events.append((e, 1 if kind == "F" else 0, 1 if kind == "F" else -1))
        events.sort()
        live = best = 0
        for _, _, delta in events:
            live += delta
            best = max(best, live)
        peak.append(best)
    return makespan, bubble, peak, timeline


def run(schedule, p, m, v=1):
    if schedule == "gpipe":
        return simulate(gpipe_order(p, m), p, Fraction(TF), Fraction(TB))
    if schedule == "1f1b":
        return simulate(one_f_one_b_order(p, m), p, Fraction(TF), Fraction(TB))
    return simulate(interleaved_order(p, m, v), p * v, Fraction(TF, v), Fraction(TB, v))


def draw(timeline, makespan, unit=1):
    rows = []
    for d, row in enumerate(timeline):
        cells = ["."] * int(makespan / unit)
        for st, e, kind, i, s in row:
            for k in range(int(st / unit), int(e / unit)):
                cells[k] = str(i + 1) if kind == "F" else chr(ord("a") + i)
        rows.append(f"stage {d + 1} |" + "".join(cells) + "|")
    return "\n".join(rows)


p, m = 4, 8
print(f"Part 1: timelines, p={p} stages, m={m} micro-batches, forward=1 unit, backward=2 units")
print("digits = forward of micro-batch n, letters = backward (a = 1), dots = idle")
for name in ["gpipe", "1f1b"]:
    span, bub, peak, tl = run(name, p, m)
    print(f"{name}: makespan {span}, bubble {float(bub):.3f}, peak stored activations per stage {peak}")
    print(draw(tl, span))

print()
print(f"Part 2: bubble fraction and peak stored activations on stage 1, p={p}")
print("    m   formula  gpipe   1f1b   interleaved(v=2)  ratio(p-1)/m  peak gpipe/1f1b/interleaved")
for m in [1, 2, 4, 8, 16, 32, 64]:
    g = run("gpipe", p, m)
    o = run("1f1b", p, m)
    formula = Fraction(p - 1, m + p - 1)
    if m % p == 0:
        it = run("interleaved", p, m, 2)
        it_bub, it_peak = f"{float(it[1]):.3f}", f"{it[2][0] / 2}"
    else:
        it_bub, it_peak = "  -  ", "-"
    print(f"{m:5d}   {float(formula):.3f}   {float(g[1]):.3f}  {float(o[1]):.3f}   {it_bub:>8}"
          f"          {(p - 1) / m:6.3f}        {g[2][0]} / {o[2][0]} / {it_peak}")
it = run("interleaved", p, 8, 2)
print(f"interleaved v=2, m=8: bubble {float(it[1]):.3f}, formula (p-1)/(v*m+p-1) = {(p - 1) / (2 * 8 + p - 1):.3f}")
print(f"interleaved peak on stage 1 in full-stage units: {it[2][0] / 2}, Korthikanti p+(p-1)/v = {p + (p - 1) / 2}")

print()
print("Part 3: PipeDream-style 1F1B without flushes, p=4, weights updated after every backward")
p, m = 4, 12
span, bub, peak, tl = run("1f1b", p, m)
for s in range(p):
    row = tl[s]
    f_start = next(st for st, e, k, i, ss in row if k == "F" and i == 4)
    b_start = next(st for st, e, k, i, ss in row if k == "B" and i == 4)
    upd_f = sum(1 for st, e, k, i, ss in row if k == "B" and e <= f_start)
    upd_b = sum(1 for st, e, k, i, ss in row if k == "B" and e <= b_start)
    print(f"stage {s + 1}: updates applied before micro-batch 5 forward {upd_f}, before its backward {upd_b}, "
          f"in between {upd_b - upd_f}; weight versions to stash {peak[s]}")

print()
print("Part 4: activation recomputation, p=4, m=32")
p, m = 4, 32
for name, tb in [("store activations", TB), ("recompute in backward", TB + TF)]:
    span, bub, peak, tl = simulate(one_f_one_b_order(p, m), p, Fraction(TF), Fraction(tb))
    print(f"{name}: makespan {span}, compute per micro-batch {TF + tb} units, bubble {float(bub):.3f}")
s, b, h, a, layers = 2048, 1, 12288, 96, 12
full = s * b * h * (34 + 5 * a * s / h) * layers
ckpt = 2 * s * b * h * layers
print(f"one stage of {layers} layers, s={s}, h={h}, a={a}, no tensor parallelism, bytes per micro-batch: "
      f"all {full / 2**30:.1f} GiB, inputs only {ckpt / 2**30:.2f} GiB, ratio {full / ckpt:.0f}x")
