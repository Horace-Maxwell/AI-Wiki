import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('climate-ai')
truth = ns['truth']
schemes = ns['schemes']
slow_part = ns['slow_part']
lo = float(ns['lo'])
hi = float(ns['hi'])

c_cub10 = schemes['cubic, trained F=10']
c_deg7 = schemes['degree 7, trained F=10']
c_cub18 = schemes['cubic, trained F=10+18']

# Offline RMSE at F=10
x10, u10 = truth[10.0]
off_cub10 = float(np.sqrt(((np.polyval(c_cub10, x10) - u10) ** 2).mean()))
off_deg7 = float(np.sqrt(((np.polyval(c_deg7, x10) - u10) ** 2).mean()))

# Warmer climate F=18 statistics
x18, _ = truth[18.0]
std_true18 = float(x18.std())


def online_stats(coef, f=18.0, t_end=10.0, dt=0.01):
    x = truth[f][0][0].copy()
    kept = []
    with np.errstate(over='ignore', invalid='ignore'):
        for i in range(int(t_end / dt)):
            def d(xv):
                return slow_part(xv, f) + np.polyval(coef, xv)
            k1 = d(x)
            k2 = d(x + dt / 2 * k1)
            k3 = d(x + dt / 2 * k2)
            k4 = d(x + dt * k3)
            x = x + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
            if not np.all(np.abs(x) < 1e3):
                return None, (i + 1) * dt
            if i % 10 == 0:
                kept.append(x)
    return float(np.stack(kept).std()), None


_, blow_t18 = online_stats(c_deg7, 18.0)
std_cub10_18, _ = online_stats(c_cub10, 18.0)
std_cub18_18, _ = online_stats(c_cub18, 18.0)

OUT = R / 'public' / 'anim' / 'climate-ai'


def scene_subgrid_extrapolation_stability():
    sc = Scene(bi('Extrapolating a learned climate scheme',
                  '学到的气候参数化为何难以向更暖处外推'), h=258)

    # Left panel: fitted sub-grid curve P(X) across X in [-10, 22], showing F=10 box [lo, hi]
    ax_l = Axes(sc, 'axl', x=46, y=50, w=164, h=136,
                xlim=(-10, 22), ylim=(-12, 6),
                xticks=[-10, 0, 10, 20], yticks=[-12, -6, 0, 6],
                xlabel=bi('large-scale state X', '大尺度状态 X'),
                ylabel=bi('small-scale effect U', '小尺度影响 U'), shown=False)

    # Shaded training range [lo, hi] at F=10
    bx0, bx1 = ax_l.X(lo), ax_l.X(hi)
    sc.rect('tr-box', bx0, 50, bx1 - bx0, 136,
            fill=BLUE, fill_opacity=0.13, stroke=BLUE, sw=1.2, rx=3, o=0)
    sc.text('tr-lbl', (bx0 + bx1) / 2, 16,
            bi('training range', '训练范围'),
            size=13, color=BLUE, weight=700, o=0)

    xs_grid = np.linspace(-10.0, 22.0, 45)

    def curve_pts(coef):
        ys = np.clip(np.polyval(coef, xs_grid), -11.8, 5.8)
        return ax_l.pts(xs_grid, ys)

    sc.polyline('p-deg7', curve_pts(c_deg7), stroke=RED, width=2.2, dash='4 3', o=0)
    sc.polyline('p-cub10', curve_pts(c_cub10), stroke=BLUE, width=2.2, o=0)
    sc.polyline('p-cub18', curve_pts(c_cub18), stroke=TEAL, width=2.4, o=0)

    # Right panel: coupled online climate spread (std X) at warmer F=18
    ax_r = Axes(sc, 'axr', x=250, y=50, w=128, h=136,
                xlim=(0, 3), ylim=(0, 10),
                xticks=[], yticks=[0, 5, 10],
                ylabel=bi('F=18 variability', 'F=18 波动度'), shown=False)

    base_r = ax_r.Y(0)
    y_true = ax_r.Y(std_true18)
    sc.line('true-line', ax_r.X(0.06), y_true, ax_r.X(2.94), y_true,
            stroke=WHITE, width=1.5, dash='3 3', o=0)

    bw = 26
    xs_r = [ax_r.X(0.5), ax_r.X(1.5), ax_r.X(2.5)]
    y_blow = ax_r.Y(7.8)
    y_c10 = ax_r.Y(std_cub10_18)
    y_c18 = ax_r.Y(std_cub18_18)

    sc.rect('b-deg7', xs_r[0] - bw / 2, base_r, bw, 0, fill=RED, rx=3, o=0)
    sc.rect('b-c10', xs_r[1] - bw / 2, base_r, bw, 0, fill=BLUE, rx=3, o=0)
    sc.rect('b-c18', xs_r[2] - bw / 2, base_r, bw, 0, fill=TEAL, rx=3, o=0)

    sc.text('v-deg7', xs_r[0], y_blow - 7, '✗', size=14, color=RED, weight=700, o=0)
    sc.text('v-c10', xs_r[1], y_c10 - 7, f'{std_cub10_18:.2f}', size=13, color=BLUE, weight=700, o=0)
    sc.text('v-c18', xs_r[2], y_c18 - 7, f'{std_cub18_18:.2f}', size=13, color=TEAL, weight=700, o=0)

    sc.text('c-deg7', xs_r[0], base_r + 20, bi('Deg 7', '7 次'), size=13, color=GREY, weight=700, o=0)
    sc.text('c-c10', xs_r[1], base_r + 20, bi('Cubic', '三次'), size=13, color=GREY, weight=700, o=0)
    sc.text('c-c18', xs_r[2], base_r + 20, bi('Cubic+', '三次+'), size=13, color=GREY, weight=700, o=0)

    # Step 1: Inside F=10 training range, degree-7 slightly beats cubic offline (0.513 vs 0.525)
    s1 = ax_l.show(1)
    s1.update({
        'tr-box': {'o': 1, 'stroke': YELLOW},
        'tr-lbl': {'o': 1, 'fill': YELLOW},
        'p-cub10': {'o': 0.85},
        'p-deg7': {'o': 1, 'stroke': YELLOW},
    })
    sc.change(bi(f'Toy climate: on its training data, a degree-7 curve fits the small-scale effect slightly better than a cubic one (error {off_deg7:.3f} vs {off_cub10:.3f}).',
                 f'玩具气候：在训练数据上，7 次曲线拟合小尺度影响，比三次曲线略好（误差 {off_deg7:.3f} 对 {off_cub10:.3f}）。'), s1)

    # Step 2: Past hi=14.5 in warmer F=18, degree-7 swings wildly and blows up online at t=0.15
    s2 = ax_r.show(1)
    s2.update({
        'tr-box': {'stroke': BLUE}, 'tr-lbl': {'fill': BLUE},
        'p-deg7': {'stroke': RED},
        'true-line': {'o': 1},
        'c-deg7': {'o': 1},
        'b-deg7': {'o': 1, 'y': y_blow, 'height': base_r - y_blow, 'fill': YELLOW},
        'v-deg7': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In a stronger-forcing climate (F = 18), states pass the training edge ({hi:.1f}). Degree 7 swings wildly and the run blows up at t = {blow_t18:.2f}.',
                 f'在外力更强的气候里（F = 18），状态越过训练范围的上界（{hi:.1f}）。7 次曲线剧烈摆动，模拟在 t = {blow_t18:.2f} 时崩溃。'), s2)

    # Step 3: Cubic trained at F=10 stays stable online at F=18 (spread 6.39 vs true 6.07)
    sc.change(bi(f'The cubic curve trained at F = 10 stays stable at F = 18. Its variability drifts a bit high: {std_cub10_18:.2f} vs the true {std_true18:.2f} (dashed line).',
                 f'只在 F = 10 训练的三次曲线，在 F = 18 时仍然稳定，只是变化幅度略偏高：{std_cub10_18:.2f}，真值是 {std_true18:.2f}（虚线）。'), {
        'b-deg7': {'fill': RED}, 'v-deg7': {'fill': RED},
        'p-cub10': {'o': 1, 'stroke': YELLOW},
        'c-c10': {'o': 1},
        'b-c10': {'o': 1, 'y': y_c10, 'height': base_r - y_c10, 'fill': YELLOW},
        'v-c10': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Cubic trained on both edges (F=10 and F=18) interpolates and matches true spread (6.03 vs 6.07)
    sc.change(bi(f'Train the cubic on both F = 10 and F = 18 (right bar) and its variability matches the truth: {std_cub18_18:.2f} vs {std_true18:.2f}.',
                 f'让三次曲线同时用 F = 10 和 F = 18 训练（右边的柱），变化幅度就和真值吻合：{std_cub18_18:.2f} 对 {std_true18:.2f}。'), {
        'p-cub10': {'stroke': BLUE, 'o': 0.65},
        'b-c10': {'fill': BLUE}, 'v-c10': {'fill': BLUE},
        'p-cub18': {'o': 1, 'stroke': YELLOW},
        'c-c18': {'o': 1},
        'b-c18': {'o': 1, 'y': y_c18, 'height': base_r - y_c18, 'fill': YELLOW},
        'v-c18': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this toy, a curve that fits the training data better can still blow up once plugged in, and it can fail in climates it never saw.',
                 '在这个玩具例子里，训练数据上拟合得更好的曲线，接进模型后仍可能崩溃，在没见过的气候里也可能失灵。'), {
        'p-cub18': {'stroke': TEAL},
        'b-c18': {'fill': TEAL}, 'v-c18': {'fill': TEAL},
    })

    return sc


dims = {'subgrid-extrapolation-stability': scene_subgrid_extrapolation_stability().write(OUT, 'subgrid-extrapolation-stability')}
print(json.dumps(dims))
