import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('bayesian-optimization')
posterior = ns['posterior']
expected_improvement = ns['expected_improvement']
optimize = ns['optimize']
objective = ns['objective']

grid = np.linspace(-2.0, 2.0, 9)
seen_all, values_all, trace = optimize(objective, grid, budget=6)

xs = np.linspace(-2.0, 2.0, 65)
true_ys = [float(objective(x)) for x in xs]

# Compute posterior & EI at stages k = 2 (endpoints), k = 3 (after x=0.5), k = 6 (final)
def stage_state(k):
    s_x = seen_all[:k]
    s_y = values_all[:k]
    mu_dense, sd_dense = posterior(s_x, s_y, xs)
    mu_g, sd_g = posterior(s_x, s_y, grid)
    best = min(s_y)
    eis = [0.0 if float(gx) in s_x else float(expected_improvement(float(m), float(s), best))
           for gx, m, s in zip(grid, mu_g, sd_g)]
    return mu_dense, sd_dense, eis

mu2, sd2, ei2 = stage_state(2)
mu3, sd3, ei3 = stage_state(3)
mu6, sd6, ei6 = stage_state(6)

pick1_x, _, _, pick1_ei, pick1_y = trace[0]   # 0.5, ..., 1.577..., 0.0823...
pick2_x, _, _, pick2_ei, pick2_y = trace[1]   # 0.0, ..., 0.1379..., 0.1225
pick3_x = trace[2][0]                         # 1.0
pick4_x = trace[3][0]                         # -0.5
best_idx = int(np.argmin(values_all))
best_x = float(seen_all[best_idx])
best_y = float(values_all[best_idx])
budget_n = len(seen_all)

OUT = R / 'public' / 'anim' / 'bayesian-optimization'


def scene_surrogate_and_expected_improvement():
    sc = Scene(bi('Picking the next costly trial with uncertainty',
                  '利用不确定性挑选下一次昂贵试验'), h=262)

    px0, pw = 48.0, 328.0
    ty0, th = 28.0, 104.0
    x_lo, x_hi = -2.2, 2.2
    y_lo, y_hi = -0.6, 6.2

    def X(v):
        return px0 + (v - x_lo) / (x_hi - x_lo) * pw

    def Y(v):
        return ty0 + th - (v - y_lo) / (y_hi - y_lo) * th

    def band_d(mu, sd):
        hi = [f'{X(x):.2f},{Y(float(m + s)):.2f}' for x, m, s in zip(xs, mu, sd)]
        lo = [f'{X(x):.2f},{Y(float(m - s)):.2f}' for x, m, s in reversed(list(zip(xs, mu, sd)))]
        return 'M ' + ' L '.join(hi + lo) + ' Z'

    def curve_pts(ys):
        return pts_str([(X(x), Y(float(y))) for x, y in zip(xs, ys)])

    # Top panel: surrogate curve, uncertainty band, measured points
    sc.text('top-hdr', px0 + 4, 18,
            bi('guessed loss & uncertainty', '损失预测与不确定带'),
            size=13, fill=BLUE, anchor='start', weight=700, o=0)
    sc.text('best-lbl', px0 + pw, 18,
            bi(f'best: x = {best_x:g} ({best_y:.2f}) ✓', f'最优：x = {best_x:g}（{best_y:.2f}）✓'),
            size=13, fill=TEAL, anchor='end', weight=700, o=0)

    sc.line('t-ax-x', px0, ty0 + th, px0 + pw, ty0 + th, stroke=GREY, width=1.4, o=0)
    sc.line('t-ax-y', px0, ty0, px0, ty0 + th, stroke=GREY, width=1.4, o=0)
    for yv in (0, 2, 4, 6):
        sc.text(f'yt-{yv}', px0 - 7, Y(yv) + 4, str(yv), size=13, fill=GREY, anchor='end', o=0)

    sc.path('true-curve', 'M ' + ' L '.join(f'{X(x):.2f},{Y(y):.2f}' for x, y in zip(xs, true_ys)),
            stroke=GREY, width=1.4, dash='3 3', o=0)
    sc.path('band', band_d(mu2, sd2), stroke='none', fill=BLUE, fill_opacity=0.2, o=0)
    sc.polyline('mean-curve', [(X(x), Y(float(m))) for x, m in zip(xs, mu2)], stroke=BLUE, width=2.3, o=0)

    for k, (sx, sy) in enumerate(zip(seen_all, values_all)):
        sc.circle(f'obs-{k}', X(sx), Y(sy), 4.8, fill=YELLOW, o=0)

    # Bottom panel: Expected Improvement bars at 9 grid points
    by_base = 216.0
    bh_max = 36.0
    ei_max = max(ei2)

    def bh(v):
        return max(0.0, v / ei_max * bh_max)

    sc.text('bot-hdr', px0 + 4, 156,
            bi('expected improvement (where to test next)', '期望改进（下一步测哪里）'),
            size=13, fill=PURPLE, anchor='start', weight=700, o=0)
    sc.line('b-ax-x', px0, by_base, px0 + pw, by_base, stroke=GREY, width=1.4, o=0)

    for j, gx in enumerate(grid):
        cx = X(float(gx))
        sc.circle(f'g-tick-{j}', cx, by_base, 2.2, fill=DIM, o=0)
        sc.rect(f'ei-bar-{j}', cx - 7, by_base, 14, 0, fill=PURPLE, rx=2, o=0)

    idx_05 = int(np.argmin(np.abs(grid - pick1_x)))
    idx_00 = int(np.argmin(np.abs(grid - pick2_x)))
    sc.text('ei-peak', X(pick1_x), by_base - bh(pick1_ei) - 6, f'{pick1_ei:.2f}',
            size=13, fill=YELLOW, weight=700, o=0)

    for xv in (-2, -1, 0, 1, 2):
        sc.text(f'xt-{xv}', X(xv), by_base + 18, str(xv), size=13, fill=GREY, o=0)
    sc.text('xlbl', px0 + pw / 2, 253, bi('candidate setting x', '候选设置 x'), size=13, fill=GREY, o=0)

    # Step 1: Two endpoint measurements (-2 and 2) + wide uncertainty band
    s1 = {
        'top-hdr': {'o': 1}, 't-ax-x': {'o': 1}, 't-ax-y': {'o': 1},
        'band': {'o': 1}, 'mean-curve': {'o': 1},
        'obs-0': {'o': 1, 'fill': YELLOW}, 'obs-1': {'o': 1, 'fill': YELLOW},
        'b-ax-x': {'o': 1}, 'xlbl': {'o': 1},
    }
    for yv in (0, 2, 4, 6):
        s1[f'yt-{yv}'] = {'o': 1}
    for xv in (-2, -1, 0, 1, 2):
        s1[f'xt-{xv}'] = {'o': 1}
    for j in range(len(grid)):
        s1[f'g-tick-{j}'] = {'o': 1}
    sc.change(bi('Start by measuring only the two ends, −2 and 2. Between them, the guessed curve has a wide uncertainty band.',
                 '先只测量两端 −2 和 2。中间未测区域的预测曲线带着很宽的不确定带。'), s1)

    # Step 2: Score the 9 grid points by expected improvement -> x = 0.5 tops at 1.58
    s2 = {'obs-0': {'fill': WHITE}, 'obs-1': {'fill': WHITE}, 'bot-hdr': {'o': 1}, 'ei-peak': {'o': 1, 'fill': YELLOW}}
    for j, val in enumerate(ei2):
        h_j = bh(val)
        s2[f'ei-bar-{j}'] = {
            'o': 1, 'y': by_base - h_j, 'height': h_j,
            'fill': YELLOW if j == idx_05 else PURPLE,
        }
    sc.change(bi(f'Expected improvement scores unmeasured points using both mean and uncertainty: x = {pick1_x:g} leads at {pick1_ei:.2f}.',
                 f'期望改进同时利用预测均值和不确定性给未测点打分：x = {pick1_x:g} 以 {pick1_ei:.2f} 居首。'), s2)

    # Step 3: Measure x = 0.5 -> loss 0.08, band pinches tight, EI shifts to x = 0
    h_p2 = max(4.0, bh(pick2_ei))
    s3 = {
        'obs-2': {'o': 1, 'fill': YELLOW, 'r': 6.0},
        'band': {'d': band_d(mu3, sd3)},
        'mean-curve': {'points': curve_pts(mu3)},
        'ei-peak': {'x': X(pick2_x), 'y': by_base - h_p2 - 6, 'text': f'{pick2_ei:.2f}', 'fill': YELLOW},
    }
    for j, val in enumerate(ei3):
        h_j = max(4.0, bh(val)) if j == idx_00 else bh(val)
        s3[f'ei-bar-{j}'] = {
            'y': by_base - h_j, 'height': h_j,
            'fill': YELLOW if j == idx_00 else PURPLE,
        }
    sc.change(bi(f'Measuring {pick1_x:g} gives loss {pick1_y:.2f} and pinches uncertainty tight there. Next, {pick2_x:g} scores highest ({pick2_ei:.2f}).',
                 f'测量 {pick1_x:g} 得到损失 {pick1_y:.2f}，该处不确定带收紧；下一步最高分移到 {pick2_x:g}（{pick2_ei:.2f}）。'), s3)

    # Step 4: Remaining 3 calls (0, 1, -0.5) complete the 6-run budget
    s4 = {
        'obs-2': {'fill': WHITE, 'r': 4.8},
        'obs-3': {'o': 1, 'fill': YELLOW},
        'obs-4': {'o': 1, 'fill': YELLOW},
        'obs-5': {'o': 1, 'fill': YELLOW},
        'band': {'d': band_d(mu6, sd6)},
        'mean-curve': {'points': curve_pts(mu6)},
        'ei-peak': {'o': 0},
    }
    for j, val in enumerate(ei6):
        h_j = bh(val)
        s4[f'ei-bar-{j}'] = {'y': by_base - h_j, 'height': h_j, 'fill': PURPLE}
    sc.change(bi(f'Three more guided trials test {pick2_x:g}, {pick3_x:g} and {pick4_x:g}, finishing the {budget_n}-run budget without testing every point.',
                 f'随后依次测量 {pick2_x:g}、{pick3_x:g} 和 {pick4_x:g}，用完 {budget_n} 次预算，跳过了低潜力点。'), s4)

    # Step 5: Takeaway — mark best observed x = 0.5 (0.08) and dashed true curve
    sc.change(bi(f'Using uncertainty alongside predicted loss guides costly trials toward promising regions, finding {best_y:.2f} at x = {best_x:g} here.',
                 f'把不确定性与预测损失结合起来，能把昂贵试验引向有潜力的区域，此处在 x = {best_x:g} 测得 {best_y:.2f}。'), {
        'obs-3': {'fill': WHITE}, 'obs-4': {'fill': WHITE}, 'obs-5': {'fill': WHITE},
        'obs-2': {'fill': TEAL, 'r': 6.4},
        'true-curve': {'o': 1},
        'best-lbl': {'o': 1},
    })

    return sc


dims = {'surrogate-and-expected-improvement': scene_surrogate_and_expected_improvement().write(OUT, 'surrogate-and-expected-improvement')}
print(json.dumps(dims))
