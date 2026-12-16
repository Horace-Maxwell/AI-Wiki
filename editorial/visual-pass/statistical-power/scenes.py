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
    sc = Scene(bi('Why a strict test can miss a real jump',
                  '为什么严格检验容易漏掉真实提升'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=192, h=146,
              xlim=(-0.6, 10.6), ylim=(0.0, 0.34),
              xticks=[0, 2, 4, 6, 8, 10], yticks=[0, 0.1, 0.2, 0.3],
              xlabel=bi('wins k', '成功次数 k'), ylabel=bi('chance', '概率'), shown=False)

    # Shaded rejection region k >= 9
    sc.rect('rej-bg', ax.X(8.5), ax.Y(0.33), ax.X(10.5) - ax.X(8.5), ax.Y(0) - ax.Y(0.33),
            fill=YELLOW, fill_opacity=0.14, stroke=YELLOW, sw=1.2, dash='3 2', o=0)

    ks = list(range(n10 + 1))
    sc.polyline('c-null', ax.pts(ks, [float(v) for v in pmf_null]), color=BLUE, sw=2.3, o=0)
    sc.polyline('c-alt', ax.pts(ks, [float(v) for v in pmf_alt]), color=TEAL, sw=2.3, o=0)

    for k in range(c10, n10 + 1):
        sc.circle(f'dn-{k}', ax.X(k), ax.Y(float(pmf_null[k])), 4.2, fill=RED, o=0)
        sc.circle(f'da-{k}', ax.X(k), ax.Y(float(pmf_alt[k])), 4.4, fill=TEAL, o=0)

    # Right summary card
    sc.rect('card', 246, 50, 142, 146, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 317, 70, bi(f'{n10} trials, cap {float(alpha):g}', f'{n10} 次试验，上限 {float(alpha):g}'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 317, 98, bi(f'rule: k ≥ {c10}', f'判定：k ≥ {c10}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 317, 124, bi(f'false alarm: {float(sz10):.4f}', f'误报率：{float(sz10):.4f}'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 317, 150, bi(f'catch rate: {float(pw10):.4f}', f'检出率：{float(pw10):.4f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 317, 178, bi(f'miss rate: {float(bt10):.4f}', f'漏检率：{float(bt10):.4f}'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Power comes from the planned setup, not 1 − p',
               '功效取决于事先设定的检验方案，绝不是 1 − p 值'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Under baseline 0.5, cutoff k >= 9 gives false-alarm rate 0.0107
    s1 = ax.show(1)
    s1.update({'c-null': {'o': 1, 'stroke': YELLOW}, 'rej-bg': {'o': 1},
               'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}})
    for k in range(c10, n10 + 1):
        s1[f'dn-{k}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In this made-up ten-trial plan (baseline {float(p0):g}, false-alarm cap {float(alpha):g}), requiring {c10} or more wins keeps false alarms at {float(sz10):.4f}.',
                 f'在这个十次试验虚构方案里（基线 {float(p0):g}，误报上限 {float(alpha):g}），要求至少赢 {c10} 次时实际误报率为 {float(sz10):.4f}。'), s1)

    # Step 2: Hold cutoff fixed and evaluate under 0.8 -> power ≈ 0.3758
    s2 = {'c-null': {'stroke': BLUE}, 'r1': {'fill': BLUE}, 'r2': {'fill': RED},
          'c-alt': {'o': 1, 'stroke': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}}
    for k in range(c10, n10 + 1):
        s2[f'dn-{k}'] = {'fill': RED}
        s2[f'da-{k}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Keep that {c10}-win cutoff fixed: if the true win rate rises to {float(p1):g}, the chance of catching it—the test\'s power—is only {float(pw10):.4f}.',
                 f'保持“至少赢 {c10} 次”的门槛不变：就算真实胜率升到 {float(p1):g}，检出它的概率（功效）也只有 {float(pw10):.4f}。'), s2)

    # Step 3: Miss rate = 1 - power ≈ 0.6242
    s3 = {'c-alt': {'stroke': TEAL}, 'r3': {'fill': TEAL}, 'r4': {'o': 1, 'fill': YELLOW}}
    for k in range(c10, n10 + 1):
        s3[f'da-{k}'] = {'fill': TEAL}
    sc.change(bi(f'That leaves a miss rate of {float(bt10):.4f}: in this model, ten trials fail to spot the {float(p1):g} rate roughly {float(bt10)*100:.1f}% of the time.',
                 f'对应的漏检率高达 {float(bt10):.4f}：在这个模型下，十次试验约有 {float(bt10)*100:.1f}% 的机会漏掉 {float(p1):g} 的真胜率。'), s3)

    # Step 4: Takeaway
    sc.change(bi('In this planned design, power depends on the target rate, trial count, and cutoff—never 1 minus an observed result score.',
                 '在这个预设方案里，功效取决于目标胜率、试验次数和判定门槛，绝不是用 1 减去观测到的结果分数。'), {
        'r4': {'fill': PURPLE}, 'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_discrete_power_nonmonotone():
    sc = Scene(bi('More trials can briefly lower detection',
                  '增加试验次数有时反而会让检出率回落'), h=308)

    ax = Axes(sc, 'ax', x=50, y=50, w=320, h=146,
              xlim=(-0.5, 4.5), ylim=(0.0, 1.12),
              xticks=[], yticks=[0, 0.25, 0.5, 0.75, 1.0],
              xlabel=bi('planned trials n (not to scale)', '计划试验次数 n（非等距）'),
              ylabel=bi('power', '检出率（功效）'), shown=False)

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

    # Dashed 0.80 goal line drawn after bars; anchor label at start inside the plot
    sc.line('tgt', ax.X(-0.5), ax.Y(float(target_pw)), ax.X(4.5), ax.Y(float(target_pw)),
            color=YELLOW, sw=1.5, dash='4 3', o=0)
    sc.text('tgt-l', ax.X(-0.42), ax.Y(float(target_pw)) - 6,
            bi(f'goal {float(target_pw):g}', f'目标 {float(target_pw):g}'),
            size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi(f'Cutoff jump dips n={ns_grid[3]}; first ≥ {float(target_pw):g} is n={first_n}',
               f'门槛跳变使 n={ns_grid[3]} 回落；首次达 {float(target_pw):g} 是 n={first_n}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: n = 10 and n = 16 fall below 0.80 goal
    s1 = ax.show(1)
    for i in range(len(ns_grid)):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    s1.update({'brk': {'o': 1}, 'tgt': {'o': 1}, 'tgt-l': {'o': 1},
               'b-0': {'o': 1, 'stroke': YELLOW}, 'bl-0': {'o': 1, 'fill': YELLOW},
               'b-1': {'o': 1, 'stroke': YELLOW}, 'bl-1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'In this made-up plan for spotting a {float(p1):g} win rate, {ns_grid[0]} trials and {ns_grid[1]} trials both fall short of the {float(target_pw):.2f} detection goal.',
                 f'在这个检测 {float(p1):g} 胜率的虚构方案里，{ns_grid[0]} 次和 {ns_grid[1]} 次试验的检出率都还没达到 {float(target_pw):.2f} 的目标线。'), s1)

    # Step 2: n = 18 is first to reach 0.80 (power ≈ 0.867)
    sc.change(bi(f'At {first_n} trials (needing {rows[2][0]} wins), detection reaches {float(rows[2][2]):.3f}—the smallest trial count up to {n_scan_hi} that clears the goal.',
                 f'到 {first_n} 次试验（需赢 {rows[2][0]} 次）时，检出率升至 {float(rows[2][2]):.3f}，是 {n_scan_hi} 以内最早达标的试验次数。'), {
        'b-0': {'stroke': BLUE}, 'bl-0': {'fill': BLUE},
        'b-1': {'stroke': BLUE}, 'bl-1': {'fill': BLUE},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'bl-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: n = 20 dips to 0.804 because cutoff jumps to 15
    sc.change(bi(f'Surprisingly, {ns_grid[3]} trials dip to {float(rows[3][2]):.3f}: keeping false alarms under {float(alpha):g} forces the win cutoff to jump to {rows[3][0]}.',
                 f'意外的是，{ns_grid[3]} 次试验反而回落到 {float(rows[3][2]):.3f}：为把误报压在 {float(alpha):g} 内，获胜门槛跳到了 {rows[3][0]} 次。'), {
        'b-2': {'stroke': TEAL}, 'bl-2': {'fill': TEAL},
        'b-3': {'o': 1, 'stroke': YELLOW}, 'bl-3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: n = 40 climbs to 0.992
    sc.change(bi(f'By {ns_grid[4]} trials, detection climbs to {float(rows[4][2]):.3f}, well above the goal.',
                 f'增加到 {ns_grid[4]} 次试验后，检出率升至 {float(rows[4][2]):.3f}，远超目标线。'), {
        'b-3': {'stroke': RED}, 'bl-3': {'fill': RED},
        'b-4': {'o': 1, 'stroke': YELLOW}, 'bl-4': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this whole-number test, cutoff jumps make detection wobble as trials grow, so check each candidate count directly.',
                 '在这个整数计数检验里，门槛跳变会让检出率随次数上下波动，因此应逐个检查候选次数。'), {
        'b-4': {'stroke': TEAL}, 'bl-4': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('null-cutoff-vs-alternative-power', scene_null_cutoff_vs_alternative_power),
                 ('discrete-power-nonmonotone', scene_discrete_power_nonmonotone)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
