import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('sensor-fusion')
np_mod = ns['np']
CA = ns['CA']
CB = ns['CB']
CAB = ns['CAB']
naive_fn = ns['naive']
opt_fn = ns['optimal']
best_ci = ns['best_ci']
true_cov = ns['true_cov']

var_a1, var_a2 = round(float(CA[0, 0]), 1), round(float(CA[1, 1]), 1)
var_shared = round(float(CAB[0, 0]), 1)

ka_n, kb_n, p_n = naive_fn(CA, CB)
t_n = true_cov(ka_n, kb_n, CA, CB, CAB)
claim_n = round(float(p_n[0, 0]), 4)
act_n = round(float(t_n[0, 0]), 4)

ka_o, kb_o, p_o = opt_fn(CA, CB, CAB)
claim_o = round(float(p_o[0, 0]), 4)

w_ci, ka_c, kb_c, p_c = best_ci(CA, CB)
claim_c = round(float(p_c[0, 0]), 4)

OUT = R / 'public' / 'anim' / 'sensor-fusion'
dims = {}


def ellipse_pts(cx, cy, rx, ry, n=48):
    pts = []
    for k in range(n + 1):
        th = 2 * math.pi * k / n
        pts.append((cx + rx * math.cos(th), cy + ry * math.sin(th)))
    return pts


def scene_shared_error_and_ci():
    sc = Scene(bi('Fusing sensors that share a hidden error',
                  '当两个传感器共享误差时如何融合'), h=256)

    # Left: 1:1 equal-scale uncertainty ellipses
    ecx, ecy = 96, 134
    u = 31.0

    sc.text('hdr-l', ecx, 28, bi('Uncertainty shapes', '不确定性椭圆'),
            size=13, fill=GREY, weight=700, o=0)
    sc.text('hdr-r', 292, 28, bi('Per-axis variance', '每轴误差方差'),
            size=13, fill=GREY, weight=700, o=0)

    sc.polyline('el-a', ellipse_pts(ecx, ecy, math.sqrt(var_a1) * u, math.sqrt(var_a2) * u),
                stroke=BLUE, width=1.8, o=0)
    sc.polyline('el-b', ellipse_pts(ecx, ecy, math.sqrt(var_a2) * u, math.sqrt(var_a1) * u),
                stroke=BLUE, width=1.8, o=0)

    r_act = math.sqrt(act_n) * u
    r_naive = math.sqrt(claim_n) * u
    r_opt = math.sqrt(claim_o) * u
    r_ci = math.sqrt(claim_c) * u

    sc.polyline('el-act', ellipse_pts(ecx, ecy, r_act, r_act),
                stroke=GREY, width=1.6, dash='4 3', o=0)
    sc.polyline('el-naive', ellipse_pts(ecx, ecy, r_naive, r_naive),
                stroke=RED, width=2.3, o=0)
    sc.polyline('el-opt', ellipse_pts(ecx, ecy, r_opt, r_opt),
                stroke=TEAL, width=2.3, o=0)
    sc.polyline('el-ci', ellipse_pts(ecx, ecy, r_ci, r_ci),
                stroke=PURPLE, width=2.3, o=0)

    # Right: Claimed vs Actual per-axis variance bars
    x0 = 204
    bscale = 34.0
    ys = [64, 114, 164, 210]

    rows_meta = [
        ('act', bi('Actual error', '实际误差'), act_n, GREY, ''),
        ('naive', bi('Naive claim', '朴素声称'), claim_n, RED, ' ✗'),
        ('opt', bi('Share known', '已知相关'), claim_o, TEAL, ' ✓'),
        ('ci', bi('CI bound', 'CI 上界'), claim_c, PURPLE, ' ✓'),
    ]

    for y, (tag, lbl, val, col, mk) in zip(ys, rows_meta):
        w = val * bscale
        sc.text(f'lbl-{tag}', x0, y - 6, lbl, size=13, fill=WHITE if tag != 'act' else GREY,
                anchor='start', o=0)
        sc.rect(f'bar-{tag}', x0, y, 0, 14, fill=col, rx=3, o=0)
        sc.text(f'val-{tag}', x0 + w + 7, y + 12, f'{val:.4f}{mk}',
                size=13, fill=col, anchor='start', weight=700, o=0)

    # Step 1: Two sensor estimates A (2, 5) and B (5, 2) sharing variance 1.5
    sc.change(bi(f'Toy example: sensors A and B estimate one position. A is surer on one axis, B on the other, and {var_shared} of their error is shared.',
                 f'玩具例子：传感器 A 和 B 估计同一个位置。A 在一个方向更有把握，B 在另一个方向更有把握，它们的误差里有 {var_shared} 是共享的。'), {
        'hdr-l': {'o': 1}, 'hdr-r': {'o': 1},
        'el-a': {'o': 1, 'stroke': YELLOW},
        'el-b': {'o': 1, 'stroke': YELLOW},
    })

    # Step 2: Naive fusion double-counts shared error -> claims 1.43 < actual 2.04 (overconfident)
    sc.change(bi(f'Wrongly assume the errors are independent and the shared part is counted twice: it claims variance {claim_n:.4f}, but the real value is {act_n:.4f}.',
                 f'错误地假定误差互相独立，共享的部分就被算了两次：它声称方差是 {claim_n:.4f}，实际是 {act_n:.4f}。'), {
        'el-a': {'stroke': BLUE}, 'el-b': {'stroke': BLUE},
        'el-act': {'o': 1},
        'el-naive': {'o': 1, 'stroke': YELLOW},
        'lbl-act': {'o': 1}, 'bar-act': {'o': 1, 'width': act_n * bscale}, 'val-act': {'o': 1},
        'lbl-naive': {'o': 1, 'fill': YELLOW},
        'bar-naive': {'o': 1, 'width': claim_n * bscale, 'fill': YELLOW},
        'val-naive': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Optimal fusion when shared variance 1.5 is known -> honest 1.94
    sc.change(bi(f'If the shared {var_shared} is known, the best fusion claims {claim_o:.4f}, and that is exactly what it gets. It is honest.',
                 f'如果知道共享的 {var_shared}，最好的融合声称 {claim_o:.4f}，实际也正是 {claim_o:.4f}。它是诚实的。'), {
        'el-naive': {'stroke': RED},
        'lbl-naive': {'fill': WHITE}, 'bar-naive': {'fill': RED}, 'val-naive': {'fill': RED},
        'el-opt': {'o': 1, 'stroke': YELLOW},
        'lbl-opt': {'o': 1, 'fill': YELLOW},
        'bar-opt': {'o': 1, 'width': claim_o * bscale, 'fill': YELLOW},
        'val-opt': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Covariance intersection wraps around overlap -> claims 2.86 >= 2.04 safely
    sc.change(bi(f'If we do not know what is shared, covariance intersection claims a safe upper bound, {claim_c:.4f}, above the real {act_n:.4f}.',
                 f'如果不知道共享了多少，协方差交叉会声称一个安全的上界 {claim_c:.4f}，高于实际的 {act_n:.4f}。'), {
        'el-opt': {'stroke': TEAL},
        'lbl-opt': {'fill': WHITE}, 'bar-opt': {'fill': TEAL}, 'val-opt': {'fill': TEAL},
        'el-ci': {'o': 1, 'stroke': YELLOW},
        'lbl-ci': {'o': 1, 'fill': YELLOW},
        'bar-ci': {'o': 1, 'width': claim_c * bscale, 'fill': YELLOW},
        'val-ci': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this toy, ignoring shared error gave false confidence. Covariance intersection stayed safe by being less tight.',
                 '在这个玩具例子里，忽略共享误差会带来虚假的自信。协方差交叉靠放宽上界保持安全。'), {
        'el-ci': {'stroke': PURPLE},
        'lbl-ci': {'fill': WHITE}, 'bar-ci': {'fill': PURPLE}, 'val-ci': {'fill': PURPLE},
    })

    return sc


dims['shared-error-and-ci'] = scene_shared_error_and_ci().write(OUT, 'shared-error-and-ci')
print(json.dumps(dims))
