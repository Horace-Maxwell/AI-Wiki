import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('triplet-loss')
objective = ns['objective']
initial = ns['initial']

margin = 0.2
raw0 = initial()
z0 = raw0 / np.linalg.norm(raw0, axis=1, keepdims=True)
loss0, _, dp0, dn0 = objective(raw0, margin)

n_steps = 30
raw = raw0.copy()
for _ in range(n_steps):
    raw -= 0.05 * objective(raw, margin)[1]
z_end = raw / np.linalg.norm(raw, axis=1, keepdims=True)
loss_end, _, dp_end, dn_end = objective(raw, margin)

big_margin = 5
max_unit_sq = 4
best = np.array([[1.0, 0.0], [1.0, 0.0], [-1.0, 0.0]])
best_loss = objective(best, big_margin)[0]

OUT = R / 'public' / 'anim' / 'triplet-loss'


def scene_triplet_margin():
    sc = Scene(bi('Keeping a match closer than a rival',
                  '让正例比负例更近，并留出间隔'), h=256)

    cx, cy, rad = 100, 124, 56
    bx, bscale, bh = 204, 340.0, 22
    y_p, y_n = 70, 126

    def px(v):
        return cx + rad * float(v[0])

    def py(v):
        return cy - rad * float(v[1])

    # All rects first
    sc.rect('bg-p', bx, y_p, 174, bh, fill='#172136', stroke=DIM, sw=1.0, rx=4, o=0)
    sc.rect('bg-n', bx, y_n, 174, bh, fill='#172136', stroke=DIM, sw=1.0, rx=4, o=0)
    sc.rect('bar-p', bx, y_p, bscale * dp0, bh, fill=TEAL, rx=4, o=0)
    sc.rect('bar-n', bx, y_n, max(3.0, bscale * dn0), bh, fill=RED, rx=4, o=0)
    sc.rect('mg-box', bx + bscale * dp0, y_n - 3, bscale * margin, bh + 6,
            fill='none', stroke=YELLOW, sw=1.4, dash='3 2', rx=3, o=0)

    # Unit circle & chords
    sc.circle('ring', cx, cy, rad, fill='none', stroke=DIM, sw=1.6, o=0)
    sc.line('ax-h', cx - rad, cy, cx + rad, cy, stroke=DIM, width=1, o=0)
    sc.line('ax-v', cx, cy - rad, cx, cy + rad, stroke=DIM, width=1, o=0)

    sc.line('diam', cx - rad, cy, cx + rad, cy, stroke=RED, width=2.4, dash='4 3', o=0)
    sc.line('ch-ap', px(z0[0]), py(z0[0]), px(z0[1]), py(z0[1]), stroke=TEAL, width=2.0, o=0)
    sc.line('ch-an', px(z0[0]), py(z0[0]), px(z0[2]), py(z0[2]), stroke=RED, width=2.0, o=0)

    sc.circle('pt-a', px(z0[0]), py(z0[0]), 5.2, fill=BLUE, o=0)
    sc.circle('pt-p', px(z0[1]), py(z0[1]), 5.2, fill=TEAL, o=0)
    sc.circle('pt-n', px(z0[2]), py(z0[2]), 5.4, fill=BG, stroke=RED, sw=2.2, o=0)

    # 6 short labels total, strictly clear of circle [68..180] and bar rects
    sc.text('l-hdr', cx, 32, bi('Unit circle (a, p, n)', '单位圆（锚 a、正 p、负 n）'), size=13, fill=GREY, weight=600, o=0)
    sc.text('r-hdr', 291, 32, bi('Squared distances', '与锚点的平方距离'), size=14, fill=GREY, weight=600, o=0)
    sc.text('lbl-p', 291, y_p - 8, bi(f'match p ✓: {dp0:.3f}', f'正例 p ✓：{dp0:.3f}'), size=13, fill=TEAL, weight=600, o=0)
    sc.text('lbl-n', 291, y_n - 8, bi(f'rival n ✗: {dn0:.3f}', f'负例 n ✗：{dn0:.3f}'), size=13, fill=RED, weight=600, o=0)
    sc.text('loss-t', 291, 182, bi(f'triplet loss {loss0:.3f}', f'三元组损失 {loss0:.3f}'), size=14, fill=WHITE, weight=700, o=0)
    sc.text('bot', 200, 236,
            bi(f'max circle gap is {max_unit_sq}; margin {big_margin} leaves loss {best_loss:.0f} ✗',
               f'圆上最大平方距离为 {max_unit_sq}；若设间隔 {big_margin}，至少剩损失 {best_loss:.0f} ✗'),
            size=13, fill=RED, weight=600, o=0)

    # Step 1: Rival n starts much closer to anchor a (0.012) than match p (0.400) -> loss 0.588
    sc.change(bi(f'On the unit circle, rival n starts closer to anchor a ({dn0:.3f}) than match p does ({dp0:.3f}), giving loss {loss0:.3f}.',
                 f'单位圆上，负例 n 起初离锚点 a 更近（{dn0:.3f}），正例 p 更远（{dp0:.3f}），损失为 {loss0:.3f}。'), {
        'ring': {'o': 1}, 'ax-h': {'o': 1}, 'ax-v': {'o': 1},
        'l-hdr': {'o': 1}, 'r-hdr': {'o': 1},
        'ch-ap': {'o': 1}, 'ch-an': {'o': 1, 'stroke': YELLOW},
        'pt-a': {'o': 1}, 'pt-p': {'o': 1}, 'pt-n': {'o': 1, 'stroke': YELLOW},
        'bg-p': {'o': 1}, 'bg-n': {'o': 1},
        'bar-p': {'o': 1}, 'bar-n': {'o': 1, 'fill': YELLOW},
        'lbl-p': {'o': 1}, 'lbl-n': {'o': 1, 'fill': YELLOW},
        'loss-t': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Show the +0.2 required safety margin bracket
    sc.change(bi(f'Triplet loss asks rival distance to beat match distance by a {margin:.1f} safety gap, without collapsing p onto a.',
                 f'三元组损失要求负例距离比正例多出至少 {margin:.1f} 的安全间隔，而不强求 p 与 a 重合。'), {
        'ch-an': {'stroke': RED}, 'pt-n': {'stroke': RED},
        'bar-n': {'fill': RED}, 'lbl-n': {'fill': RED}, 'loss-t': {'fill': WHITE},
        'mg-box': {'o': 1, 'stroke': YELLOW},
    })

    # Step 3: 30 updates along the unit circle -> dp 0.039, dn 0.243, loss 0
    sc.change(bi(f'After {n_steps} updates along the circle, match distance shrinks to {dp_end:.3f} and rival reaches {dn_end:.3f}, giving {loss_end:.0f} loss.',
                 f'沿圆周更新 {n_steps} 步后，正例距离缩至 {dp_end:.3f}，负例增至 {dn_end:.3f}，跨过间隔，损失降为 {loss_end:.0f}。'), {
        'ch-ap': {'x1': px(z_end[0]), 'y1': py(z_end[0]), 'x2': px(z_end[1]), 'y2': py(z_end[1])},
        'ch-an': {'x1': px(z_end[0]), 'y1': py(z_end[0]), 'x2': px(z_end[2]), 'y2': py(z_end[2])},
        'pt-a': {'cx': px(z_end[0]), 'cy': py(z_end[0])},
        'pt-p': {'cx': px(z_end[1]), 'cy': py(z_end[1]), 'fill': YELLOW},
        'pt-n': {'cx': px(z_end[2]), 'cy': py(z_end[2]), 'stroke': YELLOW},
        'bar-p': {'width': bscale * dp_end, 'fill': YELLOW},
        'bar-n': {'width': bscale * dn_end, 'fill': YELLOW},
        'mg-box': {'x': bx + bscale * dp_end, 'stroke': TEAL},
        'lbl-p': {'fill': YELLOW, 'text': bi(f'match p ✓: {dp_end:.3f}', f'正例 p ✓：{dp_end:.3f}')},
        'lbl-n': {'fill': YELLOW, 'text': bi(f'rival n ✗: {dn_end:.3f}', f'负例 n ✗：{dn_end:.3f}')},
        'loss-t': {'fill': YELLOW, 'text': bi(f'triplet loss {loss_end:.0f} ✓', f'三元组损失 {loss_end:.0f} ✓')},
    })

    # Step 4: Impossible margin 5 vs max unit-circle squared distance 4
    sc.change(bi(f'Opposite poles on a unit circle have squared distance at most {max_unit_sq}, so margin {big_margin} leaves at least loss {best_loss:.0f}.',
                 f'单位圆两极的平方距离上限为 {max_unit_sq}，因此若设间隔为 {big_margin}，即使放得最开也至少剩损失 {best_loss:.0f}。'), {
        'pt-p': {'fill': TEAL}, 'pt-n': {'stroke': RED},
        'bar-p': {'fill': TEAL}, 'bar-n': {'fill': RED},
        'lbl-p': {'fill': TEAL}, 'lbl-n': {'fill': RED},
        'loss-t': {'fill': TEAL},
        'diam': {'o': 1, 'stroke': YELLOW},
        'bot': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Triplet loss enforces a relative distance gap rather than collapsing classes—provided the gap fits the space.',
                 '三元组损失只要求正负例拉开设定间隔，不必把同类压成一点——前提是间隔不超过空间上限。'), {
        'diam': {'stroke': RED},
        'bot': {'fill': RED},
    })

    return sc


dims = {'triplet-margin-geometry': scene_triplet_margin().write(OUT, 'triplet-margin-geometry')}
print(json.dumps(dims))
