import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('lime')
np = ns['np']
OUT = R / 'public' / 'anim' / 'lime'


def scene_lime_kernel_width():
    black_box = ns['black_box']
    lime_tabular = ns['lime_tabular']
    x0 = ns['x0']
    mu = ns['mu']
    sd = ns['sd']
    grad = ns['grad']
    w_def = float(ns['default_width'])
    w_nar = 0.25
    w_wid = 3.0

    c_nar, r2_nar, ess_nar = lime_tabular(black_box, x0, mu, sd, w_nar, 5000, seed=1)
    c_def, r2_def, _ = lime_tabular(black_box, x0, mu, sd, w_def, 5000, seed=1)
    c_wid, r2_wid, _ = lime_tabular(black_box, x0, mu, sd, w_wid, 5000, seed=1)

    fx0 = round(float(black_box(x0[None])[0]), 2) + 0.0
    g1, g2, g3 = [round(float(v), 2) + 0.0 for v in grad]
    n1, n2, n3 = [round(float(v), 2) + 0.0 for v in c_nar]
    d1, d2, d3 = [round(float(v), 2) + 0.0 for v in c_def]
    wi1, wi2, wi3 = [round(float(v), 2) + 0.0 for v in c_wid]

    w_nar_r = round(w_nar, 2) + 0.0
    w_def_r = round(w_def, 2) + 0.0
    w_wid_r = round(w_wid, 2) + 0.0
    r2_nar_r = round(float(r2_nar), 2) + 0.0
    r2_def_r = round(float(r2_def), 2) + 0.0
    r2_wid_r = round(float(r2_wid), 2) + 0.0
    ess_nar_i = int(round(float(ess_nar)))

    sc = Scene(
        bi('How neighbourhood width flips LIME weights', '邻域宽度如何翻转 LIME 的解释'),
        h=304,
    )

    # Left panel: slice of black_box along x2 with x1 = 1.0, x3 = 0.5
    ax1 = Axes(
        sc, 'ax1', x=36, y=38, w=156, h=194,
        xlim=(-1.8, 2.2), ylim=(1.6, 7.2),
        xticks=[-1, 0, 1, 2], yticks=[2, 4, 6],
        xlabel=bi('x₂ around x₀ = 1', '目标点 1 附近的 x₂'),
        ylabel=bi('Output f', '黑箱输出'),
    )
    xs = np.linspace(-1.75, 2.15, 45)
    X_slice = np.column_stack([np.full_like(xs, x0[0]), xs, np.full_like(xs, x0[2])])
    ys = black_box(X_slice)
    sc.polyline('fcur', ax1.pts(xs, ys), stroke=WHITE, width=2.0, o=0)

    # 17 sampled points along the x2 slice whose glow shows the kernel weight around x2 = 1.0
    sx = np.linspace(-1.6, 2.05, 17)
    sy = black_box(np.column_stack([np.full_like(sx, x0[0]), sx, np.full_like(sx, x0[2])]))
    s_ids = []
    for k, (xv, yv) in enumerate(zip(sx, sy)):
        sid = f'sp{k}'
        sc.circle(sid, ax1.X(float(xv)), ax1.Y(float(yv)), 2.8, fill=BLUE, o=0)
        s_ids.append((sid, float(xv)))

    # Surrogate fitted slope line passing near (x0[1], fx0) along x2 (slope per unit x2 = coef[1] / sd[1])
    y_at_x0 = float(black_box(x0[None])[0])

    def line_pts(slope_sd, span=1.45):
        m = slope_sd / float(sd[1])
        xa, xb = max(-1.75, 1.0 - span), min(2.15, 1.0 + span)
        ya = float(np.clip(y_at_x0 + m * (xa - 1.0), 1.65, 7.15))
        yb = float(np.clip(y_at_x0 + m * (xb - 1.0), 1.65, 7.15))
        return ax1.X(xa), ax1.Y(ya), ax1.X(xb), ax1.Y(yb)

    lx1, ly1, lx2, ly2 = line_pts(float(grad[1]), span=0.8)
    sc.line('sline', lx1, ly1, lx2, ly2, stroke=YELLOW, sw=2.6, dash='4 3', o=0)
    sc.circle('pt0', ax1.X(1.0), ax1.Y(y_at_x0), 4.6, fill=TEAL, stroke=BG, sw=1.2, o=0)

    # Right panel: 3 feature weights (x1, x2, x3) per training SD
    ax2 = Axes(
        sc, 'ax2', x=238, y=46, w=108, h=186,
        xlim=(0.0, 2.2), ylim=(0.0, 3.3),
        xticks=[0.0, 1.0, 2.0], yticks=[],
        xlabel=bi('Surrogate weight', '代理模型权重'),
    )
    xz = ax2.X(0.0)
    y_rows = [ax2.Y(2.65), ax2.Y(1.65), ax2.Y(0.65)]
    flbls = [bi('x₁', 'x₁'), bi('x₂', 'x₂'), bi('x₃', 'x₃')]
    true_g = [g1, g2, g3]
    bh = 20

    for j in range(3):
        sc.text(f'wl{j}', 230, y_rows[j] + 4, flbls[j], size=13, fill=WHITE, weight='bold', anchor='end', o=0)
        # Ghost tick showing true local slope at x0
        xt = ax2.X(true_g[j])
        sc.line(f'gt{j}', xt, y_rows[j] - 13, xt, y_rows[j] + 13, stroke=WHITE, sw=1.5, dash='2 2', o=0)
        sc.rect(f'wb{j}', xz, y_rows[j] - bh / 2, max(2.0, xt - xz), bh, fill=TEAL, rx=3, o=0)
        sc.text(f'wv{j}', 352, y_rows[j] + 4, f'+{true_g[j]:.2f}',
                size=13, fill=WHITE, weight='bold', anchor='start', o=0)

    sc.text('ban', 200, 292,
            bi(f'True local slopes at x₀: x₂ = +{g2:.2f}, x₁ = +{g1:.2f}',
               f'x₀ 处真实局部斜率：x₂ = +{g2:.2f}，x₁ = +{g1:.2f}'),
            size=13, fill=YELLOW, weight='bold', o=0)

    def w_px(val):
        return max(2.0, round(ax2.X(val) - xz, 1))

    # Step 1: True curved black box and true local slopes at x0
    sc.change(
        bi(f'In this toy model, at the point x₀ the true local slope is steep for x₂ (+{g2:.2f}) and small for x₁ (+{g1:.2f}).',
           f'在这个玩具模型里，目标点 x₀ 处的真实局部斜率：x₂ 很陡（+{g2:.2f}），x₁ 很小（+{g1:.2f}）。'),
        {
            **ax1.show(), **ax2.show(),
            'fcur': {'o': 1},
            'pt0': {'o': 1, 'fill': YELLOW},
            'sline': {'o': 1, 'stroke': YELLOW},
            'wl0': {'o': 1}, 'wl1': {'o': 1, 'fill': YELLOW}, 'wl2': {'o': 1},
            'gt0': {'o': 0.8}, 'gt1': {'o': 0.8}, 'gt2': {'o': 0.8},
            'wb0': {'o': 1, 'fill': GREY}, 'wb1': {'o': 1, 'fill': YELLOW}, 'wb2': {'o': 1, 'fill': GREY},
            'wv0': {'o': 1}, 'wv1': {'o': 1, 'fill': YELLOW}, 'wv2': {'o': 1},
            'ban': {'o': 1, 'fill': YELLOW},
        },
    )

    # Step 2: Narrow kernel width 0.25 -> tracks local slope (+1.93, R^2 = 0.95, ~27 eff samples)
    nx1, ny1, nx2, ny2 = line_pts(float(c_nar[1]), span=0.95)
    s2 = {
        'pt0': {'fill': TEAL},
        'sline': {'x1': nx1, 'y1': ny1, 'x2': nx2, 'y2': ny2, 'dash': '', 'stroke': YELLOW},
        'wb0': {'width': w_px(n1), 'fill': BLUE}, 'wv0': {'text': bi(f'+{n1:.2f}', f'+{n1:.2f}'), 'fill': BLUE},
        'wl1': {'fill': YELLOW},
        'wb1': {'width': w_px(n2), 'fill': YELLOW}, 'wv1': {'text': bi(f'+{n2:.2f}', f'+{n2:.2f}'), 'fill': YELLOW},
        'wb2': {'width': w_px(n3), 'fill': BLUE}, 'wv2': {'text': bi(f'+{n3:.2f}', f'+{n3:.2f}'), 'fill': BLUE},
        'ban': {
            'text': bi(f'Width {w_nar_r:.2f}: x₂ is first (+{n2:.2f}) ✓',
                       f'宽度 {w_nar_r:.2f}：x₂ 排第一（+{n2:.2f}）✓'),
            'fill': YELLOW,
        },
    }
    for sid, xv in s_ids:
        wt = float(np.exp(-((xv - 1.0) / float(sd[1])) ** 2 / (w_nar ** 2)))
        s2[sid] = {'o': round(0.15 + 0.85 * wt, 2), 'fill': YELLOW if wt > 0.25 else DIM, 'r': 3.5 if wt > 0.25 else 2.4}
    sc.change(
        bi(f'In this run, a narrow neighbourhood (width {w_nar_r:.2f}) uses only points very close to x₀. The line follows the true slope and x₂ ranks first.',
           f'在这次运行里，窄邻域（宽度 {w_nar_r:.2f}）只用离 x₀ 很近的点，直线贴合真实斜率，x₂ 排第一。'),
        s2,
    )

    # Step 3: Default width 1.30 -> wide averaging flips #1 feature to x1 (+1.30 vs +1.10)!
    dx1, dy1, dx2, dy2 = line_pts(float(c_def[1]), span=1.55)
    s3 = {
        'sline': {'x1': dx1, 'y1': dy1, 'x2': dx2, 'y2': dy2, 'stroke': YELLOW},
        'wl0': {'fill': YELLOW}, 'wl1': {'fill': WHITE},
        'wb0': {'width': w_px(d1), 'fill': YELLOW}, 'wv0': {'text': bi(f'+{d1:.2f}', f'+{d1:.2f}'), 'fill': YELLOW},
        'wb1': {'width': w_px(d2), 'fill': BLUE}, 'wv1': {'text': bi(f'+{d2:.2f}', f'+{d2:.2f}'), 'fill': BLUE},
        'wb2': {'width': w_px(d3), 'fill': BLUE}, 'wv2': {'text': bi(f'+{d3:.2f}', f'+{d3:.2f}'), 'fill': BLUE},
        'ban': {
            'text': bi(f'Width {w_def_r:.2f}: x₁ is now first (+{d1:.2f}) ✗',
                       f'宽度 {w_def_r:.2f}：x₁ 变成第一（+{d1:.2f}）✗'),
            'fill': YELLOW,
        },
    }
    for sid, xv in s_ids:
        wt = float(np.exp(-((xv - 1.0) / float(sd[1])) ** 2 / (w_def ** 2)))
        s3[sid] = {'o': round(0.18 + 0.80 * wt, 2), 'fill': BLUE if wt > 0.25 else DIM, 'r': 3.1}
    sc.change(
        bi(f'A wider neighbourhood (width {w_def_r:.2f}) pulls in far-away points. The line flattens and x₁ jumps to first (+{d1:.2f} against +{d2:.2f}).',
           f'更宽的邻域（宽度 {w_def_r:.2f}）把远处的点也算进来，直线变平，x₁ 跳到第一（+{d1:.2f}，x₂ 为 +{d2:.2f}）。'),
        s3,
    )

    # Step 4: Wide kernel 3.00 -> x2 collapses to +0.32 (dead last)
    wx1, wy1, wx2, wy2 = line_pts(float(c_wid[1]), span=1.75)
    s4 = {
        'sline': {'x1': wx1, 'y1': wy1, 'x2': wx2, 'y2': wy2, 'stroke': YELLOW},
        'wl0': {'fill': WHITE}, 'wl1': {'fill': YELLOW},
        'wb0': {'width': w_px(wi1), 'fill': RED}, 'wv0': {'text': bi(f'+{wi1:.2f}', f'+{wi1:.2f}'), 'fill': RED},
        'wb1': {'width': w_px(wi2), 'fill': YELLOW}, 'wv1': {'text': bi(f'+{wi2:.2f}', f'+{wi2:.2f}'), 'fill': YELLOW},
        'wb2': {'width': w_px(wi3), 'fill': BLUE}, 'wv2': {'text': bi(f'+{wi3:.2f}', f'+{wi3:.2f}'), 'fill': BLUE},
        'ban': {
            'text': bi(f'Width {w_wid_r:.2f}: x₂ is last (+{wi2:.2f}) ✗',
                       f'宽度 {w_wid_r:.2f}：x₂ 排最后（+{wi2:.2f}）✗'),
            'fill': YELLOW,
        },
    }
    for sid, _ in s_ids:
        s4[sid] = {'o': 0.85, 'fill': PURPLE, 'r': 3.1}
    sc.change(
        bi(f'At width {w_wid_r:.2f} the two sides of the curve cancel out, and x₂ drops to last (+{wi2:.2f}).',
           f'宽度加到 {w_wid_r:.2f} 时，曲线两侧互相抵消，x₂ 掉到最后（+{wi2:.2f}）。'),
        s4,
    )

    # Step 5: Takeaway (show default width's flipped ranking vs dashed true local slopes)
    sc.change(
        bi('LIME fits a line to nearby points, so what counts as "near" can change which feature looks most important.',
           'LIME 用附近的点拟合一条直线，所以“多近算近”会改变哪个特征看起来最重要。'),
        {
            'sline': {'stroke': RED},
            'wl1': {'fill': RED}, 'wb1': {'fill': RED}, 'wv1': {'fill': RED},
            'ban': {
                'text': bi('Dashed ticks: the true local slopes',
                           '虚线刻度：真实的局部斜率'),
                'fill': GREY,
            },
        },
    )

    return sc


dims = {'lime-kernel-width': scene_lime_kernel_width().write(OUT, 'lime-kernel-width')}
print(json.dumps(dims))
