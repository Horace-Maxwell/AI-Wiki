import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('law-large-numbers')
F = ns['F']
fair_coin_tail = ns['fair_coin_tail']

eps = F(1, 10)
n_vals = [10, 50, 100, 200]
rows = []
for nv in n_vals:
    ex, bd = fair_coin_tail(nv, eps)
    rows.append((nv, float(ex), float(bd)))

OUT = R / 'public' / 'anim' / 'law-large-numbers'
dims = {}


def scene_exact_tail_vs_chebyshev():
    sc = Scene(bi('More coin flips, fewer big misses from 1/2',
                  '抛硬币越多，偏离一半的概率越小'), h=308)

    ax = Axes(sc, 'ax', x=52, y=50, w=320, h=148,
              xlim=(0.4, 4.6), ylim=(0.0, 1.12),
              xticks=[], yticks=[0, 0.25, 0.5, 0.75, 1],
              xlabel=bi('number of flips', '抛掷次数'), ylabel=bi('chance', '概率'), shown=False)

    # Manual evenly spaced categorical ticks for n = 10, 50, 100, 200
    for i, (nv, ex_f, bd_f) in enumerate(rows):
        cx = i + 1
        sc.line(f'xtk-{i}', ax.X(cx), ax.Y(0), ax.X(cx), ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', ax.X(cx), ax.Y(0) + 17, str(nv), size=13, color=GREY, o=0)

        # Pair of bars: left = Exact (TEAL), right = Chebyshev (BLUE)
        bw = 22
        y_ex = ax.Y(ex_f)
        h_ex = max(2.0, ax.Y(0) - y_ex)
        sc.rect(f'ex-{i}', ax.X(cx) - bw - 2, y_ex, bw, h_ex,
                fill=TEAL, fill_opacity=0.65, stroke=TEAL, sw=1.4, rx=3, o=0)

        y_bd = ax.Y(bd_f)
        h_bd = max(2.0, ax.Y(0) - y_bd)
        sc.rect(f'bd-{i}', ax.X(cx) + 2, y_bd, bw, h_bd,
                fill=BLUE, fill_opacity=0.35, stroke=BLUE, sw=1.4, rx=3, o=0)

        # Value labels above bars (compact)
        ex_lbl = f'{ex_f:.3f}' if ex_f >= 0.01 else f'{ex_f:.4f}'
        bd_lbl = f'{bd_f:g}' if bd_f < 1 else '1.0'
        if i == 3:
            sc.text(f'exl-{i}', ax.X(cx) - 6, y_ex - 6, ex_lbl, size=13, color=TEAL, weight=700, anchor='end', o=0)
            sc.text(f'bdl-{i}', ax.X(cx) + 4, y_bd - 6, bd_lbl, size=13, color=BLUE, weight=700, anchor='start', o=0)
        else:
            sc.text(f'exl-{i}', ax.X(cx) - 4, y_ex - 6, ex_lbl, size=13, color=TEAL, weight=700, anchor='end', o=0)
            sc.text(f'bdl-{i}', ax.X(cx) + bw / 2 + 2, y_bd - 6, bd_lbl, size=13, color=BLUE, weight=700, o=0)

    # Legend in upper right
    sc.rect('lg1', 206, 56, 10, 10, fill=TEAL, fill_opacity=0.65, stroke=TEAL, sw=1.2, rx=2, o=0)
    sc.text('lg1t', 222, 65, bi('True chance', '真实偏离概率'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('lg2', 206, 74, 10, 10, fill=BLUE, fill_opacity=0.35, stroke=BLUE, sw=1.2, rx=2, o=0)
    sc.text('lg2t', 222, 83, bi('Chebyshev ceiling', 'Chebyshev 上界'), size=13, color=BLUE, weight=700, anchor='start', o=0)

    # Bottom bar
    sc.rect('bar', 16, 248, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 18 + 5,
            bi('Both drop toward 0; the ceiling is safe but loose',
               '两者都趋向 0；上界始终有效，但偏宽松'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: n = 10
    s1 = ax.show(1)
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    s1.update({
        'lg1': {'o': 1}, 'lg1t': {'o': 1}, 'lg2': {'o': 1}, 'lg2t': {'o': 1},
        'ex-0': {'o': 1, 'stroke': YELLOW}, 'exl-0': {'o': 1, 'fill': YELLOW},
        'bd-0': {'o': 1, 'stroke': YELLOW}, 'bdl-0': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In {rows[0][0]} fair coin flips, the true chance of the head share missing half by {float(eps):g} or more is {rows[0][1]:.3f}; the Chebyshev guaranteed ceiling is {min(1.0, float(rows[0][2])):.1f}.',
                 f'抛 {rows[0][0]} 次公平硬币，正面比例偏离一半 {float(eps):g} 以上的真实概率是 {rows[0][1]:.3f}；Chebyshev 给出的保证上限是 {min(1.0, float(rows[0][2])):.1f}。'), s1)

    # Step 2: n = 50
    sc.change(bi(f'At {rows[1][0]} flips, the true chance of that miss drops to {rows[1][1]:.3f}, already far below the Chebyshev ceiling of {rows[1][2]:.2f}.',
                 f'抛到 {rows[1][0]} 次时，真实偏离概率降到 {rows[1][1]:.3f}，已经远低于 Chebyshev 上界 {rows[1][2]:.2f}。'), {
        'ex-0': {'stroke': TEAL}, 'exl-0': {'fill': TEAL},
        'bd-0': {'stroke': BLUE}, 'bdl-0': {'fill': BLUE},
        'ex-1': {'o': 1, 'stroke': YELLOW}, 'exl-1': {'o': 1, 'fill': YELLOW},
        'bd-1': {'o': 1, 'stroke': YELLOW}, 'bdl-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: n = 100
    sc.change(bi(f'At {rows[2][0]} flips, the true chance is {rows[2][1]:.4f} while the ceiling is {rows[2][2]:.2f}: the ceiling holds, even though it is loose.',
                 f'抛到 {rows[2][0]} 次时，真实概率为 {rows[2][1]:.4f}，上界为 {rows[2][2]:.2f}：上界依然成立，只是比较宽松。'), {
        'ex-1': {'stroke': TEAL}, 'exl-1': {'fill': TEAL},
        'bd-1': {'stroke': BLUE}, 'bdl-1': {'fill': BLUE},
        'ex-2': {'o': 1, 'stroke': YELLOW}, 'exl-2': {'o': 1, 'fill': YELLOW},
        'bd-2': {'o': 1, 'stroke': YELLOW}, 'bdl-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: n = 200
    sc.change(bi(f'At {rows[3][0]} flips, the true chance falls to {rows[3][1]:.4f} under a {rows[3][2]:.3f} ceiling—exact coin counts, not a random simulation.',
                 f'抛到 {rows[3][0]} 次时，真实概率降至 {rows[3][1]:.4f}，低于上界 {rows[3][2]:.3f}；这些都是精确计数，不是随机模拟。'), {
        'ex-2': {'stroke': TEAL}, 'exl-2': {'fill': TEAL},
        'bd-2': {'stroke': BLUE}, 'bdl-2': {'fill': BLUE},
        'ex-3': {'o': 1, 'stroke': YELLOW}, 'exl-3': {'o': 1, 'fill': YELLOW},
        'bd-3': {'o': 1, 'stroke': YELLOW}, 'bdl-3': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('As independent flips grow, the ceiling shrinks toward zero and drags the miss chance down, even if single steps can wiggle.',
                 '独立抛掷越多，上界就越逼近零，把偏离概率一起压下去（尽管相邻步未必每步都降）。'), {
        'ex-3': {'stroke': TEAL}, 'exl-3': {'fill': TEAL},
        'bd-3': {'stroke': BLUE}, 'bdl-3': {'fill': BLUE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_weak_vs_strong_and_assumptions():
    sc = Scene(bi('Two laws of averages—and when they fail', '两条大数定律，以及它们何时失效'), h=308)

    # Top-left card: Weak law
    sc.rect('c1', 16, 54, 178, 92, fill='#172136', stroke=BLUE, sw=1.4, rx=7, o=0)
    sc.text('c1a', 105, 76, bi('Weak law', '弱大数定律'), size=13, color=BLUE, weight=700, o=0)
    sc.text('c1b', 105, 100, bi('Miss chance → 0', '偏离概率 → 0'), size=13, color=WHITE, weight=700, o=0)
    sc.text('c1c', 105, 122, bi('One sample size at a time', '逐个样本量 n 检查'), size=13, color=GREY, o=0)
    sc.text('c1d', 105, 140, bi('Proved here via variance', '本文用有限方差证明'), size=13, color=GREY, o=0)

    # Top-right card: Strong law
    sc.rect('c2', 206, 54, 178, 92, fill='#172136', stroke=TEAL, sw=1.4, rx=7, o=0)
    sc.text('c2a', 295, 76, bi('Strong law', '强大数定律'), size=13, color=TEAL, weight=700, o=0)
    sc.text('c2b', 295, 100, bi('Limit = true mean', '长期均值 → 真实均值'), size=13, color=WHITE, weight=700, o=0)
    sc.text('c2c', 295, 122, bi('Follows the whole sequence', '跟踪整条无限序列'), size=13, color=GREY, o=0)
    sc.text('c2d', 295, 140, bi('Stays close in the end', '最终一直留在范围内'), size=13, color=GREY, o=0)

    # Middle-bottom card: Broken assumptions
    sc.rect('c3', 16, 160, 368, 72, fill='#172136', stroke=RED, sw=1.4, rx=7, o=0)
    sc.text('c3a', 200, 182, bi('When more data does NOT fix the average:', '什么时候多测几次也救不了平均值：'),
            size=13, color=RED, weight=700, o=0)
    sc.text('c3b', 200, 204, bi('Shared noise Z: every reading copies Z',
                                '共享噪声 Z：每次读数都带着同一个 Z'),
            size=13, color=WHITE, o=0)
    sc.text('c3c', 200, 224, bi('Fixed bias +b: average settles at true mean + b',
                                '固定偏差 +b：平均值会停在真实均值 + b'),
            size=13, color=WHITE, o=0)

    # Bottom bar
    sc.rect('bar', 16, 248, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 248 + 18 + 5,
            bi('Needs independent draws from one finite-mean source',
               '前提：独立抽取自同一个均值有限的分布'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Weak law
    sc.change(bi('Pick an error margin first: the weak law says that at a large sample size n, the average is very unlikely to miss the true mean.',
                 '先定好允许的误差范围：弱大数定律说，当样本量 n 足够大时，平均值落在范围外的概率趋近于零。'), {
        'c1': {'o': 1, 'stroke': YELLOW}, 'c1a': {'o': 1}, 'c1b': {'o': 1, 'fill': YELLOW},
        'c1c': {'o': 1}, 'c1d': {'o': 1},
    })

    # Step 2: Strong law
    sc.change(bi('The strong law watches one endless run: with probability 1, the running average eventually stays inside that margin for good.',
                 '强大数定律看整条无限序列：以概率 1，滚动平均值最终会一直留在误差范围内，不再跑出去。'), {
        'c1': {'stroke': BLUE}, 'c1b': {'fill': WHITE},
        'c2': {'o': 1, 'stroke': YELLOW}, 'c2a': {'o': 1}, 'c2b': {'o': 1, 'fill': YELLOW},
        'c2c': {'o': 1}, 'c2d': {'o': 1},
    })

    # Step 3: Shared noise & bias
    sc.change(bi('Averaging fails when assumptions break: shared noise Z never cancels out, and a fixed offset +b shifts the final target by +b.',
                 '前提破坏时取平均也没用：共享噪声 Z 不会相互抵消，固定偏差 +b 会让最终均值也偏离 +b。'), {
        'c2': {'stroke': TEAL}, 'c2b': {'fill': WHITE},
        'c3': {'o': 1, 'stroke': YELLOW}, 'c3a': {'o': 1}, 'c3b': {'o': 1}, 'c3c': {'o': 1},
    })

    # Step 4: Takeaway
    sc.change(bi('Both laws hold for independent draws from the same distribution with a finite average, even when the variance is infinite.',
                 '只要各次抽样相互独立、来自同一分布且期望有限，就算方差无穷，两条定律也依然成立。'), {
        'c3': {'stroke': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('exact-tail-vs-chebyshev', scene_exact_tail_vs_chebyshev),
                 ('weak-vs-strong-and-assumptions', scene_weak_vs_strong_and_assumptions)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
