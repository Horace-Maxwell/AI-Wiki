import json, math, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('nmf')
fit_nmf = ns['fit_nmf']
ORANGE = '#ffa657'

V = ((4, 0, 4, 2), (0, 3, 3, 3), (4, 3, 7, 5))
W0 = ((1, 0), (0, 1), (1, 0))
H0 = ((1, 1, 1, 1), (1, 1, 1, 1))
fit = fit_nmf(V, W0, H0, max_sweeps=3)
losses = fit['losses']
l0, l1, l2, l3 = [float(v) for v in losses]

cert_W = ((1, 0), (0, 1), (1, 1))
cert_H = ((4, 0, 4, 2), (0, 3, 3, 3))
exact = fit_nmf(V, cert_W, cert_H, max_sweeps=0)
l_cert = exact['losses'][0]   # 0

bad = fit_nmf(((1,),), ((0,),), ((0,),))
bad_loss = bad['losses'][0]   # 1/2
revived = fit_nmf(((2,),), ((1,),), ((0,),))
rev_h = revived['H'][0][0]    # 2
rev_loss = revived['losses'][-1]  # 0

OUT = R / 'public' / 'anim' / 'nmf'
dims = {}


def scene_coordinate_sweeps_vs_zero_loss_certificate():
    sc = Scene(bi('NMF table fit: 3 sweeps vs zero-error',
                  '非负矩阵分解：三轮更新与零误差解'), h=308)

    ax = Axes(sc, 'ax', x=46, y=54, w=184, h=124,
              xlim=(-0.6, 3.6), ylim=(0.0, 2.7),
              xticks=[], yticks=[0, 1, 2],
              xlabel='', ylabel=bi('table error', '表格误差'), shown=False)
    sc.text('xl-t', 138, ax.Y(0) + 36, bi('sweep / known pair', '更新轮次 / 已知解'), size=13, color=GREY, o=0)

    bars = [
        ('#1', l1, f'{l1:.2f}', BLUE),
        ('#2', l2, f'{l2:.2f}', BLUE),
        ('#3', l3, f'{l3:.2f}', ORANGE),
        (bi('known', '已知'), float(l_cert), f'{l_cert}', TEAL),
    ]
    for i, (lbl, val, txt, col) in enumerate(bars):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 16, lbl, size=13, color=GREY, o=0)
        yv = ax.Y(val)
        if val > 0:
            sc.rect(f'b-{i}', cx - 14, yv, 28, ax.Y(0) - yv,
                    fill=col, fill_opacity=0.78, stroke=col, sw=1.2, rx=2, o=0)
            sc.text(f'l-{i}', cx, yv - 6, txt, size=13, color=col, weight=700, o=0)
        else:
            sc.text(f'l-{i}', cx, ax.Y(0) - 8, txt, size=13, color=col, weight=700, o=0)

    # Right summary card
    sc.rect('card', 238, 48, 148, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 68, bi('Exact error steps', '精确分数误差'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 94, bi(f'Start (#0): {l0:.0f}', f'起点 (#0): {l0:.0f}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r2', 312, 118, bi(f'#3: {l3:.2f} (budget)', f'#3: {l3:.2f}（到限）'), size=13, color=ORANGE, weight=700, o=0)
    sc.text('r3', 312, 140, bi('slope left > 0', '剩余斜率 > 0'), size=13, color=ORANGE, o=0)
    sc.text('r4', 312, 166, bi(f'Known pair: {l_cert}', f'已知精确解: {l_cert}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 312, 188, bi('separate from run', '独立于三轮结果'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Shrinking error ≠ settled or best factors',
               '误差每轮下降 ≠ 已停稳或找到最佳分解'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Initial loss 49 drops sharply on sweeps 1 and 2
    s1 = ax.show(1)
    s1.update({'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
               'b-0': {'o': 1, 'stroke': YELLOW}, 'l-0': {'o': 1, 'fill': YELLOW},
               'b-1': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
               'r1': {'o': 1, 'fill': YELLOW}})
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    sc.change(bi(f'A made-up nonnegative table is rebuilt from two small factor tables. Each sweep over their entries cuts the error: {l0:.0f}, {l1:.2f}, {l2:.2f}.',
                 f'一张虚构的非负表，由两张小的因子表相乘来还原。每扫一遍（一轮）因子里的所有元素，误差就下降：{l0:.0f}、{l1:.2f}、{l2:.2f}。'), s1)

    # Step 2: Sweep 3 reaches 1.22 but hits budget with positive remaining slope
    sc.change(bi(f'Sweep {fit["sweeps"]} lowers error to {l3:.2f} and stops at the limit on sweeps. A downhill slope remains, so the factors have not settled.',
                 f'第 {fit["sweeps"]} 轮把误差降到 {l3:.2f}，到了轮数上限才停。此时仍有下坡的斜率，说明因子还没有停稳。'), {
        'b-0': {'stroke': BLUE}, 'l-0': {'fill': BLUE},
        'b-1': {'stroke': BLUE}, 'l-1': {'fill': BLUE}, 'r1': {'fill': WHITE},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Known zero-error pair is separate from iterative fit
    sc.change(bi(f'A separate known pair of nonnegative patterns scores {l_cert} error right away, proving an exact split exists—not that three sweeps found it.',
                 f'另一组预先构造的非负因子直接达到误差 {l_cert}，证明精确分解确实存在，但不代表三轮更新已找到它。'), {
        'b-2': {'stroke': ORANGE}, 'l-2': {'fill': ORANGE}, 'r2': {'fill': ORANGE}, 'r3': {'fill': ORANGE},
        'l-3': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway & scope
    sc.change(bi('In this small example, each coordinate pass never raises error, yet steady drops alone prove neither a resting point nor the best split.',
                 '在这个小例子里，单坐标更新保证误差不反弹，但仅凭误差持续下降，既不能证明已到驻点也不保证全局最优。'), {
        'l-3': {'fill': TEAL}, 'r4': {'fill': TEAL}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_stationary_zero_vs_joint_descent():
    sc = Scene(bi('Stuck at W = H = 0 vs moving together',
                  '卡在 W = H = 0 的假停点与联合下降'), h=308)

    ax = Axes(sc, 'ax', x=46, y=52, w=184, h=136,
              xlim=(-0.08, 1.58), ylim=(-0.05, 0.72),
              xticks=[0, 0.5, 1, 1.5], yticks=[0, 0.25, 0.5],
              xlabel='ε (W = H = ε)', ylabel=bi('error', '误差'), shown=False)

    exs = [1.48 * i / 60 for i in range(61)]
    eys = [0.5 * (1 - e * e) ** 2 for e in exs]
    sc.polyline('curve', ax.pts(exs, eys), color=BLUE, sw=2.3, o=0)

    sc.line('ref', ax.X(0), ax.Y(float(bad_loss)), ax.X(1.48), ax.Y(float(bad_loss)),
            color=DIM, sw=1.3, dash='4 3', o=0)

    sc.circle('pt-0', ax.X(0), ax.Y(float(bad_loss)), r=5.0, fill=ORANGE, stroke=WHITE, sw=1.1, o=0)
    sc.text('lbl-0', ax.X(0.08), ax.Y(float(bad_loss)) - 10, bi('stuck (0, 0)', '卡住 (0, 0)'),
            size=13, color=ORANGE, weight=700, anchor='start', o=0)

    sc.circle('pt-1', ax.X(1.0), ax.Y(0.0), r=5.0, fill=TEAL, stroke=WHITE, sw=1.1, o=0)
    sc.text('lbl-1', ax.X(0.92), ax.Y(0.30), bi('best ε = 1', '最优 ε = 1'),
            size=13, color=TEAL, weight=700, o=0)

    # Right summary card
    sc.rect('card', 238, 48, 148, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 68, bi('Nonconvex trap', '乘积非凸陷阱'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 94, bi(f'W=H=0: err {bad_loss}', f'W=H=0: 误差 {bad_loss}'), size=13, color=ORANGE, weight=700, o=0)
    sc.text('r2', 312, 114, bi(f'stops ({bad["sweeps"]} sweeps)', f'零斜率停住 ({bad["sweeps"]} 轮)'), size=13, color=ORANGE, o=0)
    sc.text('r3', 312, 140, bi('both ε > 0: drops', '同取 ε > 0: 下降'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 312, 166, bi(f'V=2, W=1: H 0→{rev_h}', f'V=2, W=1: H 0→{rev_h}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 312, 188, bi(f'wakes up (err {rev_loss})', f'可唤醒 (误差 {rev_loss})'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Zero 1-by-1 slope ≠ best fit; start matters',
               '单因子零斜率 ≠ 最优解；初始值决定能否脱困'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: W=H=0 stops at loss 1/2 with 0 sweeps
    s1 = ax.show(1)
    s1.update({'ref': {'o': 1}, 'pt-0': {'o': 1, 'fill': YELLOW}, 'lbl-0': {'o': 1, 'fill': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1},
               'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Made-up one-number case: rebuild V = 1 as W × H. At W = H = 0 each slope is multiplied by zero, so the search stops at error {bad_loss}.',
                 f'虚构的单个数字：把 V = 1 写成 W × H。W = H = 0 时每个斜率都乘上了零，搜索在误差 {bad_loss} 处就停住了。'), s1)

    # Step 2: Joint diagonal W=H=eps strictly reduces error
    sc.change(bi(f'Nudging both factors together along W = H = ε cuts the error below {bad_loss} right away and reaches 0 at ε = 1.',
                 f'若把两个因子同时改为正数 W = H = ε，误差立刻跌破 {bad_loss}，并在 ε = 1 处降到 0。'), {
        'pt-0': {'fill': ORANGE}, 'lbl-0': {'fill': ORANGE}, 'r1': {'fill': ORANGE}, 'r2': {'fill': ORANGE},
        'curve': {'o': 1, 'stroke': YELLOW}, 'pt-1': {'o': 1, 'fill': YELLOW}, 'lbl-1': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Coordinate rule revives H=0 when W=1 > 0
    sc.change(bi(f'With W positive and V = 2, a coordinate step moves H from 0 to {rev_h} (zero error). A multiplicative update can keep H stuck at 0.',
                 f'当 W 为正、V = 2 时，坐标更新能把 H 从 0 推到 {rev_h}（误差为零）；乘法更新则可能让 H 一直停在 0。'), {
        'curve': {'stroke': BLUE}, 'pt-1': {'fill': TEAL}, 'lbl-1': {'fill': TEAL}, 'r3': {'fill': TEAL},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway & scope
    sc.change(bi('Because the two unknown factors multiply, checking one coordinate at a time can miss joint downhill moves—starting values matter in NMF.',
                 '由于两个未知因子相乘使问题非凸，逐个坐标检查会漏掉联合下降方向，因此初始值在 NMF 中至关重要。'), {
        'r4': {'fill': PURPLE}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('coordinate-sweeps-vs-zero-loss-certificate', scene_coordinate_sweeps_vs_zero_loss_certificate),
                 ('stationary-zero-vs-joint-descent', scene_stationary_zero_vs_joint_descent)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
