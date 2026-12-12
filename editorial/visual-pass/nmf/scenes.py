import json, math, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('nmf')
fit_nmf = ns['fit_nmf']

# Scene 1: catalogue 3 sweeps vs known zero-loss certificate
V = ((4, 0, 4, 2), (0, 3, 3, 3), (4, 3, 7, 5))
W0 = ((1, 0), (0, 1), (1, 0))
H0 = ((1, 1, 1, 1), (1, 1, 1, 1))
fit = fit_nmf(V, W0, H0, max_sweeps=3)
losses = fit['losses']
l0, l1, l2, l3 = [float(v) for v in losses]
kkt_pos = fit['violation'] > 0

cert_W = ((1, 0), (0, 1), (1, 1))
cert_H = ((4, 0, 4, 2), (0, 3, 3, 3))
exact = fit_nmf(V, cert_W, cert_H, max_sweeps=0)
l_cert = exact['losses'][0]   # 0

# Scene 2: scalar V=1 stationary zero vs joint descent + revived H
bad = fit_nmf(((1,),), ((0,),), ((0,),))
bad_loss = bad['losses'][0]   # 1/2
revived = fit_nmf(((2,),), ((1,),), ((0,),))
rev_h = revived['H'][0][0]    # 2
rev_loss = revived['losses'][-1]  # 0

OUT = R / 'public' / 'anim' / 'nmf'
dims = {}


def scene_coordinate_sweeps_vs_zero_loss_certificate():
    sc = Scene(bi('Catalogue NMF: 3 sweeps vs certificate',
                  '目录 NMF：三次坐标扫描与零损失证书'), h=308)

    ax = Axes(sc, 'ax', x=46, y=54, w=184, h=124,
              xlim=(-0.6, 3.6), ylim=(0.0, 2.7),
              xticks=[], yticks=[0, 1, 2],
              xlabel='', ylabel=bi('loss f(W,H)', '损失 f(W,H)'), shown=False)
    sc.text('xl-t', 138, ax.Y(0) + 36, bi('sweep / factor set', '扫描轮次 / 因子组'), size=13, color=GREY, o=0)

    bars = [
        ('s=1', l1, f'{l1:.2f}', BLUE),
        ('s=2', l2, f'{l2:.2f}', BLUE),
        ('s=3', l3, f'{l3:.2f}', RED),
        (bi('cert', '证书'), float(l_cert), f'{l_cert}', TEAL),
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
    sc.text('ch', 312, 68, bi('Exact rational losses', '精确有理损失'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 94, bi(f'Init (s=0): {l0:.0f}', f'初始 (s=0): {l0:.0f}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r2', 312, 118, bi(f's=3: {l3:.2f} (limit)', f's=3: {l3:.2f}（达上限）'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 312, 140, bi('KKT violation > 0', 'KKT 违反量 > 0'), size=13, color=RED, o=0)
    sc.text('r4', 312, 166, bi(f'Cert: {l_cert} ({exact["status"]})', f'已知证书：{l_cert}（驻点）'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 312, 188, bi('Separate from fit', '独立于迭代结果'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Decreasing loss ≠ KKT stationarity or found optimum',
               '损失单调下降 ≠ 到达驻点或已找到全局最优'),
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
    sc.change(bi(f'Starting at loss {l0:.0f}, exact coordinate sweeps drop the Frobenius objective monotonically to {l1:.2f} (sweep 1) and {l2:.2f} (sweep 2).',
                 f'从初始损失 {l0:.0f} 出发，精确坐标扫描让 Frobenius 目标单调下降至第 1 轮 {l1:.2f} 与第 2 轮 {l2:.2f}。'), s1)

    # Step 2: Sweep 3 reaches 1.22 but hits sweep-limit with KKT violation > 0
    sc.change(bi(f'At sweep {fit["sweeps"]}, loss reaches {l3:.2f}, yet the run stops at {fit["status"]} with positive KKT violation—still unfinished.',
                 f'第 {fit["sweeps"]} 轮后损失降至 {l3:.2f}，但状态为达到扫描上限且 KKT 违反量仍大于 0，优化尚未完成。'), {
        'b-0': {'stroke': BLUE}, 'l-0': {'fill': BLUE},
        'b-1': {'stroke': BLUE}, 'l-1': {'fill': BLUE}, 'r1': {'fill': WHITE},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Known zero-loss certificate is separate from iterative fit
    sc.change(bi(f'The separate known factors achieve loss {l_cert} ({exact["status"]} at 0 sweeps), certifying global optimality without implying the 3-sweep fit found them.',
                 f'另一组已知因子在 0 轮扫描即得损失 {l_cert}（满足驻点），构成独立全局最优证书，并不说明 3 轮拟合已找到它们。'), {
        'b-2': {'stroke': RED}, 'l-2': {'fill': RED}, 'r2': {'fill': RED}, 'r3': {'fill': RED},
        'l-3': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Each coordinate step never raises loss, but a decreasing loss sequence alone does not prove KKT stationarity or global optimality.',
                 '每一步坐标更新都不会增加损失，但仅凭损失下降不能证明到达 KKT 驻点或全局最优。'), {
        'l-3': {'fill': TEAL}, 'r4': {'fill': TEAL}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_stationary_zero_vs_joint_descent():
    sc = Scene(bi('Scalar V = 1: stationary 0 vs joint descent',
                  '标量 V = 1：非最优驻点 W = H = 0 与联合下降'), h=308)

    ax = Axes(sc, 'ax', x=46, y=52, w=184, h=136,
              xlim=(-0.08, 1.58), ylim=(-0.05, 0.72),
              xticks=[0, 0.5, 1, 1.5], yticks=[0, 0.25, 0.5],
              xlabel='ε (W=H=ε)', ylabel='f(ε,ε)', shown=False)

    # Joint slice curve f(eps, eps) = (1 - eps^2)^2 / 2
    exs = [1.48 * i / 60 for i in range(61)]
    eys = [0.5 * (1 - e * e) ** 2 for e in exs]
    sc.polyline('curve', ax.pts(exs, eys), color=BLUE, sw=2.3, o=0)

    # Horizontal reference at loss = 1/2
    sc.line('ref', ax.X(0), ax.Y(float(bad_loss)), ax.X(1.48), ax.Y(float(bad_loss)),
            color=DIM, sw=1.3, dash='4 3', o=0)

    # Stationary zero point (0, 1/2) and global minimum (1, 0)
    sc.circle('pt-0', ax.X(0), ax.Y(float(bad_loss)), r=5.0, fill=RED, stroke=WHITE, sw=1.1, o=0)
    sc.text('lbl-0', ax.X(0.08), ax.Y(float(bad_loss)) - 10, bi('KKT (0,0)', '驻点 (0,0)'),
            size=13, color=RED, weight=700, anchor='start', o=0)

    sc.circle('pt-1', ax.X(1.0), ax.Y(0.0), r=5.0, fill=TEAL, stroke=WHITE, sw=1.1, o=0)
    sc.text('lbl-1', ax.X(0.92), ax.Y(0.30), bi('opt ε=1', '最优 ε=1'),
            size=13, color=TEAL, weight=700, o=0)

    # Right summary card
    sc.rect('card', 238, 48, 148, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 68, bi('Nonconvex boundary', '非凸边界行为'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 94, bi(f'W=H=0: loss {bad_loss}', f'W=H=0：损失 {bad_loss}'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 312, 114, bi(f'{bad["status"]} ({bad["sweeps"]} sweeps)', f'直接驻点（{bad["sweeps"]} 轮）'), size=13, color=RED, o=0)
    sc.text('r3', 312, 140, bi('0 < ε < √2: f < 1/2', '0 < ε < √2：f < 1/2'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 312, 166, bi(f'V=2,W=1: H 0→{rev_h}', f'V=2,W=1：H 0→{rev_h}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 312, 188, bi(f'Coord revives (loss {rev_loss})', f'坐标可唤醒（损失 {rev_loss}）'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('KKT ≠ optimum in nonconvex NMF; init matters',
               '非凸 NMF 中 KKT 驻点不等于最优；初始化很关键'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: W=H=0 passes KKT at loss 1/2 with 0 sweeps
    s1 = ax.show(1)
    s1.update({'ref': {'o': 1}, 'pt-0': {'o': 1, 'fill': YELLOW}, 'lbl-0': {'o': 1, 'fill': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1},
               'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'For V = 1, W = H = 0 satisfies KKT ({bad["status"]} in {bad["sweeps"]} sweeps) at loss {bad_loss}, because each single-factor gradient is multiplied by zero.',
                 f'对 V = 1，W = H = 0 在 {bad["sweeps"]} 轮内就于损失 {bad_loss} 处满足 KKT 驻点，因为每个单因子梯度都被另一个零因子乘成了零。'), s1)

    # Step 2: Joint diagonal W=H=eps strictly reduces loss for 0 < eps < sqrt(2)
    sc.change(bi(f'Moving both factors together along W = H = ε lowers f(ε, ε) = (1 − ε²)²/2 below {bad_loss} for 0 < ε < √2, hitting 0 at ε = 1.',
                 f'同时沿 W = H = ε 移动两因子时，在 0 < ε < √2 区间内损失严格低于 {bad_loss}，并在 ε = 1 处降至 0。'), {
        'pt-0': {'fill': RED}, 'lbl-0': {'fill': RED}, 'r1': {'fill': RED}, 'r2': {'fill': RED},
        'curve': {'o': 1, 'stroke': YELLOW}, 'pt-1': {'o': 1, 'fill': YELLOW}, 'lbl-1': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Coordinate rule revives H=0 when W=1 > 0, unlike multiplicative updates
    sc.change(bi(f'When one factor is nonzero (V = 2, W = 1), exact coordinate descent revives H = 0 to {rev_h} (loss {rev_loss}), whereas multiplicative updates can keep it at zero.',
                 f'若另一因子非零（V = 2, W = 1），精确坐标更新能把 H = 0 唤醒至 {rev_h}（损失 {rev_loss}），而乘法更新可能使它停在零。'), {
        'curve': {'stroke': BLUE}, 'pt-1': {'fill': TEAL}, 'lbl-1': {'fill': TEAL}, 'r3': {'fill': TEAL},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In nonconvex NMF, KKT stationarity does not imply optimality: single-coordinate checks can miss joint descent directions, so initialization matters.',
                 '在非凸 NMF 中，KKT 驻点并不意味着最优：单坐标检查可能漏掉联合下降方向，初始化十分重要。'), {
        'r4': {'fill': PURPLE}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('coordinate-sweeps-vs-zero-loss-certificate', scene_coordinate_sweeps_vs_zero_loss_certificate),
                 ('stationary-zero-vs-joint-descent', scene_stationary_zero_vs_joint_descent)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
