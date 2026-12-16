import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('partial-dependence')
np = ns['np']
OUT = R / 'public' / 'anim' / 'partial-dependence'


def scene_pdp_hides_ice_fan():
    pd_curve = ns['pd_curve']
    ice_curves = ns['ice_curves']

    # Re-create Part 1 exact 1000-row sample from seed 2017 (~0.003s)
    rng1 = np.random.default_rng(2017)
    n = 1000
    X1 = rng1.uniform(-1, 1, size=(n, 3))
    y1 = 4 * X1[:, 0] * X1[:, 1] + X1[:, 1] + 0.2 * rng1.normal(size=n)
    F = lambda Z: np.column_stack([
        np.ones(len(Z)), Z,
        Z[:, 0] * Z[:, 1], Z[:, 0] * Z[:, 2], Z[:, 1] * Z[:, 2],
    ])
    coef = np.linalg.lstsq(F(X1), y1, rcond=None)[0]
    model1 = lambda Z: F(Z) @ coef

    grid = np.linspace(-1.0, 1.0, 5)
    pd1 = pd_curve(model1, X1, 0, grid)
    ice = ice_curves(model1, X1, 0, grid)
    slopes = (ice[:, -1] - ice[:, 0]) / 2.0

    base_mse = round(float(np.mean((y1 - model1(X1)) ** 2)), 3) + 0.0
    Xp = X1.copy()
    Xp[:, 0] = rng1.permutation(Xp[:, 0])
    shuf_mse = round(float(np.mean((y1 - model1(Xp)) ** 2)), 2) + 0.0

    pd_lo = round(float(pd1[0]), 2) + 0.0
    pd_hi = round(float(pd1[-1]), 2) + 0.0
    pd_sl = round(float((pd1[-1] - pd1[0]) / 2.0), 2) + 0.0
    sl_min = round(float(slopes.min()), 2) + 0.0
    sl_max = round(float(slopes.max()), 2) + 0.0

    sc = Scene(
        bi('How a flat average hides opposite effects', '平坦的平均曲线如何掩盖相反效应'),
        h=292,
    )

    ax = Axes(
        sc, 'ax', x=44, y=36, w=228, h=208,
        xlim=(-1.0, 1.0), ylim=(-5.3, 5.3),
        xticks=[-1.0, -0.5, 0.0, 0.5, 1.0], yticks=[-4, -2, 0, 2, 4],
        xlabel=bi('Input feature x₁', '输入特征 x₁'),
        ylabel=bi('Prediction', '模型预测'),
    )

    # Pick 6 positive-x2 rows and 6 negative-x2 rows evenly spaced by x2
    ord_x2 = np.argsort(X1[:, 1])
    neg_idx = ord_x2[np.linspace(15, 420, 6).astype(int)]
    pos_idx = ord_x2[np.linspace(580, 985, 6).astype(int)]

    pdp_pts = ax.pts(grid, pd1)
    pos_ids, neg_ids = [], []
    for k, i in enumerate(pos_idx):
        cid = f'ip{k}'
        # Start collapsed on the flat PDP line so they fan outward visually!
        sc.polyline(cid, pdp_pts, stroke=YELLOW, width=1.6, o=0)
        pos_ids.append((cid, int(i)))
    for k, i in enumerate(neg_idx):
        cid = f'in{k}'
        sc.polyline(cid, pdp_pts, stroke=YELLOW, width=1.6, o=0)
        neg_ids.append((cid, int(i)))

    sc.polyline('pdp', pdp_pts, stroke=YELLOW, width=3.2, o=0)

    # Dedicated right-column legend & diagnostics (x >= 282, completely clear of ax)
    xr = 282
    sc.text('rp_h', xr, 58, bi('Average (PDP)', '平均曲线 (PDP)'),
            size=13, fill=YELLOW, weight='bold', anchor='start', o=0)
    sc.text('rp_v', xr, 76, bi(f'Slope {pd_sl:+.2f}', f'斜率 {pd_sl:+.2f}'),
            size=13, fill=YELLOW, anchor='start', o=0)

    sc.text('rm_h', xr, 114, bi('Shuffle x₁ MSE', '打乱 x₁ 误差'),
            size=13, fill=YELLOW, weight='bold', anchor='start', o=0)
    sc.text('rm_v', xr, 132, f'{base_mse:.2f} → {shuf_mse:.2f}',
            size=13, fill=YELLOW, anchor='start', o=0)

    sc.text('ri_p', xr, 174, bi('ICE (x₂ > 0) ↗', '单行 x₂ > 0 ↗'),
            size=13, fill=TEAL, weight='bold', anchor='start', o=0)
    sc.text('ri_pv', xr, 192, bi(f'up to +{sl_max:.2f}', f'斜率至 +{sl_max:.2f}'),
            size=13, fill=TEAL, anchor='start', o=0)

    sc.text('ri_n', xr, 224, bi('ICE (x₂ < 0) ↘', '单行 x₂ < 0 ↘'),
            size=13, fill=BLUE, weight='bold', anchor='start', o=0)
    sc.text('ri_nv', xr, 242, bi(f'down to {sl_min:.2f}', f'斜率至 {sl_min:.2f}'),
            size=13, fill=BLUE, anchor='start', o=0)

    # Step 1: Flat PDP line looks like x1 barely matters
    sc.change(
        bi('In this synthetic example, we sweep x₁ from -1 to +1 for all 1000 rows. The average prediction stays almost flat.',
           '在这个合成例子里，把全部 1000 行的 x₁ 从 -1 扫到 +1，平均预测几乎是一条平线。'),
        {
            **ax.show(),
            'pdp': {'o': 1, 'stroke': YELLOW},
            'rp_h': {'o': 1, 'fill': YELLOW},
            'rp_v': {'o': 1, 'fill': YELLOW},
        },
    )

    # Step 2: Yet shuffling x1 blows up MSE (0.04 -> 3.59) — the model relies heavily on x1!
    sc.change(
        bi(f'Yet shuffling x₁ sends mean squared error from {base_mse:.3f} to {shuf_mse:.2f}: '
           f'the model relies heavily on x₁ despite the {pd_sl:+.2f} average slope.',
           f'然而打乱 x₁ 会让均方误差从 {base_mse:.3f} 暴增至 {shuf_mse:.2f}：尽管平均斜率仅 {pd_sl:+.2f}，模型仍高度依赖 x₁。'),
        {
            'pdp': {'stroke': WHITE}, 'rp_h': {'fill': WHITE}, 'rp_v': {'fill': GREY},
            'rm_h': {'o': 1, 'fill': YELLOW},
            'rm_v': {'o': 1, 'fill': YELLOW},
        },
    )

    # Step 3: Fan out positive-x2 ICE curves upward
    s3 = {
        'rm_h': {'fill': RED}, 'rm_v': {'fill': RED},
        'ri_p': {'o': 1, 'fill': YELLOW},
        'ri_pv': {'o': 1, 'fill': YELLOW},
    }
    for cid, i in pos_ids:
        s3[cid] = {'o': 0.85, 'points': pts_str(ax.pts(grid, ice[i])), 'stroke': YELLOW}
    sc.change(
        bi(f'Unpacking individual rows (ICE curves) shows why: when x₂ > 0, '
           f'predictions climb steeply with x₁ (slopes up to +{sl_max:.2f}).',
           f'拆开单行预测（ICE 曲线）可见原因：当 x₂ > 0 时，预测随 x₁ 陡峭上升（斜率高达 +{sl_max:.2f}）。'),
        s3,
    )

    # Step 4: Fan out negative-x2 ICE curves downward
    s4 = {
        'ri_p': {'fill': TEAL}, 'ri_pv': {'fill': TEAL},
        'ri_n': {'o': 1, 'fill': YELLOW},
        'ri_nv': {'o': 1, 'fill': YELLOW},
    }
    for cid, _ in pos_ids:
        s4[cid] = {'stroke': TEAL, 'o': 0.72}
    for cid, i in neg_ids:
        s4[cid] = {'o': 0.85, 'points': pts_str(ax.pts(grid, ice[i])), 'stroke': YELLOW}
    sc.change(
        bi(f'When x₂ < 0, predictions fall just as steeply with x₁ (slopes down to {sl_min:.2f}), '
           f'cancelling the rising half in the average.',
           f'而当 x₂ < 0 时，预测随 x₁ 同样陡峭下降（斜率低至 {sl_min:.2f}），在取平均时与上升的一半正好抵消。'),
        s4,
    )

    # Step 5: Takeaway
    s5 = {
        'ri_n': {'fill': BLUE}, 'ri_nv': {'fill': BLUE},
        'pdp': {'stroke': WHITE},
    }
    for cid, _ in neg_ids:
        s5[cid] = {'stroke': BLUE, 'o': 0.72}
    sc.change(
        bi(f'Opposite row slopes ({sl_min:.2f} to +{sl_max:.2f}) average to {pd_sl:+.2f}; '
           f'plot ICE curves beside partial dependence so interactions do not hide.',
           f'相反的单行斜率（{sl_min:.2f} 至 +{sl_max:.2f}）平均后只剩 {pd_sl:+.2f}；把 ICE 画在部分依赖旁才能看清交互。'),
        s5,
    )

    return sc


dims = {'pdp-hides-ice-fan': scene_pdp_hides_ice_fan().write(OUT, 'pdp-hides-ice-fan')}
print(json.dumps(dims))
