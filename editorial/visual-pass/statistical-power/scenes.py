import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('statistical-power')
F = ns['F']
comb = ns['comb']
tails = ns['tails']
design = ns['design']

p0 = F(1, 2)
p1 = F(4, 5)
alpha = F(1, 20)
n10 = 10
c10, sz10, pw10, bt10 = design(n10, p0, p1, alpha)      # 9, 11/1024, ~0.375810, ~0.624190

pmf_null = [F(comb(n10, k)) * (p0 ** k) * ((1 - p0) ** (n10 - k)) for k in range(n10 + 1)]
pmf_alt = [F(comb(n10, k)) * (p1 ** k) * ((1 - p1) ** (n10 - k)) for k in range(n10 + 1)]

ns_grid = [10, 16, 18, 20, 40]
rows = [design(n, p0, p1, alpha) for n in ns_grid]      # (crit, size, power, beta)
assert rows[3][2] < rows[2][2], 'index 3 must be the power dip'
target_pw = F(4, 5)                                     # 0.8
n_scan_lo, n_scan_hi = 1, 80
first_n = next(n for n in range(n_scan_lo, n_scan_hi + 1) if design(n, p0, p1, alpha)[2] >= target_pw)  # 18

OUT = R / 'public' / 'anim' / 'statistical-power'
dims = {}


def scene_null_cutoff_vs_alternative_power():
    sc = Scene(bi(f'Fixed cutoff K ≥ {c10}: size vs. power (n={n10})',
                  f'固定阈值 K ≥ {c10}：实际大小与备择功效（n={n10}）'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=196, h=146,
              xlim=(-0.6, 10.6), ylim=(0.0, 0.34),
              xticks=[0, 2, 4, 6, 8, 10], yticks=[0, 0.1, 0.2, 0.3],
              xlabel='k', ylabel='P(K=k)', shown=False)

    # Shaded rejection region K >= 9
    sc.rect('rej-bg', ax.X(8.5), ax.Y(0.33), ax.X(10.5) - ax.X(8.5), ax.Y(0) - ax.Y(0.33),
            fill=YELLOW, fill_opacity=0.14, stroke=YELLOW, sw=1.2, dash='3 2', o=0)

    ks = list(range(n10 + 1))
    sc.polyline('c-null', ax.pts(ks, [float(v) for v in pmf_null]), color=BLUE, sw=2.3, o=0)
    sc.polyline('c-alt', ax.pts(ks, [float(v) for v in pmf_alt]), color=TEAL, sw=2.3, o=0)

    for k in range(c10, n10 + 1):
        sc.circle(f'dn-{k}', ax.X(k), ax.Y(float(pmf_null[k])), 4.2, fill=RED, o=0)
        sc.circle(f'da-{k}', ax.X(k), ax.Y(float(pmf_alt[k])), 4.4, fill=TEAL, o=0)

    # Right summary card
    sc.rect('card', 252, 50, 136, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 320, 70, bi(f'n={n10}, α={float(alpha):g}', f'n={n10}, α={float(alpha):g}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 320, 98, bi(f'reject K ≥ {c10}', f'拒绝 K ≥ {c10}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 320, 124, bi(f'size: {float(sz10):.4f}', f'大小: {float(sz10):.4f}'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 320, 150, bi(f'power: {float(pw10):.4f}', f'功效: {float(pw10):.4f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 320, 178, f'β = {float(bt10):.4f}', size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Power depends on stated p₁, n & α; not 1 − p',
               '功效取决于所设 p₁、n 与 α；并非 1 − p 值'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Under null p0 = 0.5, cutoff c = 9 gives actual size 11/1024 ≈ 0.0107
    s1 = ax.show(1)
    s1.update({'c-null': {'o': 1, 'stroke': YELLOW}, 'rej-bg': {'o': 1},
               'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}})
    for k in range(c10, n10 + 1):
        s1[f'dn-{k}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Under p₀ = {float(p0):g} and α = {float(alpha):g}, the smallest allowed cutoff is K ≥ {c10}, with actual size {sz10} ≈ {float(sz10):.4f}.',
                 f'在 p₀ = {float(p0):g} 与 α = {float(alpha):g} 下，最小允许阈值为 K ≥ {c10}，实际大小 {sz10} ≈ {float(sz10):.4f}。'), s1)

    # Step 2: Hold cutoff fixed and evaluate under p1 = 0.8 -> power ≈ 0.3758
    s2 = {'c-null': {'stroke': BLUE}, 'r1': {'fill': BLUE}, 'r2': {'fill': RED},
          'c-alt': {'o': 1, 'stroke': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}}
    for k in range(c10, n10 + 1):
        s2[f'dn-{k}'] = {'fill': RED}
        s2[f'da-{k}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Holding K ≥ {c10} fixed under the stated alternative p₁ = {float(p1):g} gives power ≈ {float(pw10):.4f}.',
                 f'保持 K ≥ {c10} 不变，在备择 p₁ = {float(p1):g} 下计算的检验功效约为 {float(pw10):.4f}。'), s2)

    # Step 3: Type II error beta = 1 - power ≈ 0.6242
    s3 = {'c-alt': {'stroke': TEAL}, 'r3': {'fill': TEAL}, 'r4': {'o': 1, 'fill': YELLOW}}
    for k in range(c10, n10 + 1):
        s3[f'da-{k}'] = {'fill': TEAL}
    sc.change(bi(f'The miss rate is β = 1 − power ≈ {float(bt10):.4f}: under the stated model, this test misses p₁ = {float(p1):g} roughly {float(bt10)*100:.1f}% of the time.',
                 f'第二类错误率 β = 1 − 功效 ≈ {float(bt10):.4f}：给定模型下约 {float(bt10)*100:.1f}% 的时候会漏掉 p₁ = {float(p1):g}。'), s3)

    # Step 4: Takeaway
    sc.change(bi('Power is a function of the specified alternative p₁, sample size n, and α—never 1 minus an observed p-value.',
                 '功效取决于指定的备择 p₁、样本量 n 与显著性 α，绝不是 1 减去观测到的 p 值。'), {
        'r4': {'fill': PURPLE}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_discrete_power_nonmonotone():
    sc = Scene(bi(f'Discrete power across n (p₀={float(p0):g}, p₁={float(p1):g})',
                  f'离散样本量下的功效变化（p₀={float(p0):g}, p₁={float(p1):g}）'), h=308)

    ax = Axes(sc, 'ax', x=50, y=50, w=320, h=146,
              xlim=(-0.5, 4.5), ylim=(0.0, 1.12),
              xticks=[], yticks=[0, 0.25, 0.5, 0.75, 1.0],
              xlabel=bi('selected n (non-linear)', '选定样本量 n（非等距）'), ylabel=bi('power', '功效'), shown=False)

    # Axis break mark // between n=20 (index 3) and n=40 (index 4)
    sc.text('brk', ax.X(3.5), ax.Y(0) + 17, '//', size=13, color=GREY, weight=700, o=0)

    for i, (nv, (crit, sz, pw, bt)) in enumerate(zip(ns_grid, rows)):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 17, f'{nv}', size=13, color=GREY, o=0)
        col = TEAL if pw >= target_pw else BLUE
        if i == 3:  # the dip design
            col = RED
        yt = ax.Y(float(pw))
        sc.rect(f'b-{i}', cx - 16, yt, 32, ax.Y(0) - yt,
                fill=col, fill_opacity=0.72, stroke=col, sw=1.4, rx=3, o=0)
        sc.text(f'bl-{i}', cx, yt - 6, f'{float(pw):.3f}', size=13, color=col, weight=700, o=0)

    # Dashed 0.80 target line drawn after bars; anchor label at start inside the plot
    sc.line('tgt', ax.X(-0.5), ax.Y(float(target_pw)), ax.X(4.5), ax.Y(float(target_pw)),
            color=YELLOW, sw=1.5, dash='4 3', o=0)
    sc.text('tgt-l', ax.X(-0.42), ax.Y(float(target_pw)) - 6, bi(f'target {float(target_pw):g}', f'目标 {float(target_pw):g}'),
            size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi(f'Cutoff jumps dip power at n={ns_grid[3]}; first ≥ {float(target_pw):g} is n={first_n}',
               f'阈值跳变使 n={ns_grid[3]} 功效回落；首次达 {float(target_pw):g} 为 n={first_n}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: n = 10 and n = 16 fall below 0.80 target
    s1 = ax.show(1)
    for i in range(len(ns_grid)):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    s1.update({'brk': {'o': 1}, 'tgt': {'o': 1}, 'tgt-l': {'o': 1},
               'b-0': {'o': 1, 'stroke': YELLOW}, 'bl-0': {'o': 1, 'fill': YELLOW},
               'b-1': {'o': 1, 'stroke': YELLOW}, 'bl-1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'At α={float(alpha):g} and p₁={float(p1):g}, n={ns_grid[0]} (power {float(rows[0][2]):.3f}) and n={ns_grid[1]} ({float(rows[1][2]):.3f}) remain below {float(target_pw):g}.',
                 f'在 α={float(alpha):g}、p₁={float(p1):g} 下，n={ns_grid[0]}（功效 {float(rows[0][2]):.3f}）与 n={ns_grid[1]}（{float(rows[1][2]):.3f}）均未达到 {float(target_pw):g}。'), s1)

    # Step 2: n = 18 is first to reach 0.80 (power ≈ 0.867, size ≈ 0.0481)
    sc.change(bi(f'n={first_n} (cutoff K≥{rows[2][0]}, actual size {float(rows[2][1]):.4f}) is the first n in {n_scan_lo}..{n_scan_hi} to reach {float(target_pw):g}, with power {float(rows[2][2]):.3f}.',
                 f'n={first_n}（阈值 K≥{rows[2][0]}，实际大小 {float(rows[2][1]):.4f}）是 {n_scan_lo}..{n_scan_hi} 中首个达到 {float(target_pw):g} 的样本量，功效 {float(rows[2][2]):.3f}。'), {
        'b-0': {'stroke': BLUE}, 'bl-0': {'fill': BLUE},
        'b-1': {'stroke': BLUE}, 'bl-1': {'fill': BLUE},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'bl-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: n = 20 dips to 0.804 because cutoff jumps to 15 (size drops to 0.0207)
    sc.change(bi(f'At n={ns_grid[3]}, the cutoff jumps to K≥{rows[3][0]} (size drops to {float(rows[3][1]):.4f}), so power dips to {float(rows[3][2]):.3f} < {float(rows[2][2]):.3f}.',
                 f'n={ns_grid[3]} 时临界值跳到 K≥{rows[3][0]}（实际大小降至 {float(rows[3][1]):.4f}），功效反而回落到 {float(rows[3][2]):.3f} < {float(rows[2][2]):.3f}。'), {
        'b-2': {'stroke': TEAL}, 'bl-2': {'fill': TEAL},
        'b-3': {'o': 1, 'stroke': YELLOW}, 'bl-3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: n = 40 reaches 0.992; direct scan needed because discrete power is non-monotone
    sc.change(bi(f'At n={ns_grid[4]}, power reaches {float(rows[4][2]):.3f}; scan candidate sizes directly instead of assuming monotonicity.',
                 f'n={ns_grid[4]} 时功效升至 {float(rows[4][2]):.3f}；因离散阈值会跳变，应直接扫描候选 n 而非假设单调。'), {
        'b-3': {'stroke': RED}, 'bl-3': {'fill': RED},
        'b-4': {'o': 1, 'stroke': YELLOW}, 'bl-4': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('null-cutoff-vs-alternative-power', scene_null_cutoff_vs_alternative_power),
                 ('discrete-power-nonmonotone', scene_discrete_power_nonmonotone)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
