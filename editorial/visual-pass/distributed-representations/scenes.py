import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('distributed-representations')
x, y = ns['data']()
train_ids = [0, 1, 2, 4]
test_ids = [3, 5, 6, 7]

f_aug = np.c_[x, np.ones(len(x))]
dist_pred, w_fit = ns['fit_predict'](f_aug, y, train_ids)
loc_pred, _ = ns['fit_predict'](np.eye(len(x)), y, train_ids)

y_test = y[test_ids].tolist()
d_test = dist_pred[test_ids].tolist()
l_test = loc_pred[test_ids].tolist()

t0, t1, t2, t3 = y_test
d0, d1, d2, d3 = d_test
loc0 = float(l_test[0])
w0, w1, w2 = float(w_fit[0]), float(w_fit[1]), float(w_fit[2])
mse_dist = float(np.mean((dist_pred[test_ids] - y[test_ids]) ** 2))
mse_loc = float(np.mean((loc_pred[test_ids] - y[test_ids]) ** 2))

OUT = R / 'public' / 'anim' / 'distributed-representations'
dims = {}


def scene_shared_features_vs_local():
    sc = Scene(bi('Shared features predict new combinations',
                  '共享特征如何预测未见过的组合'), h=256)

    # Top row: 3 shared feature weight badges
    w_xs = [74, 200, 326]
    w_vals = [f'+{w0:.0f}', f'{w1:.0f}', f'+{w2:.1f}']

    # Zero line and 4 unseen combination columns
    cols = [74, 158, 242, 326]
    signs = ['(−,+,+)', '(+,−,+)', '(+,+,−)', '(+,+,+)']
    y_zero = 150.0
    scale = 18.0
    bw = 32.0

    sc.line('z-line', 26, y_zero, 376, y_zero, stroke=DIM, width=1.4, o=0)

    # Target horizontal caps on each unseen column
    for i, cx in enumerate(cols):
        ty = y_zero - y_test[i] * scale
        sc.line(f't-cap-{i}', cx - 18, ty, cx + 18, ty, stroke=GREY, width=2.0, dash='4 2', o=0)

    # All rects drawn before any text
    for i, cx in enumerate(w_xs):
        sc.rect(f'wb-{i}', cx - 54, 14, 108, 28, fill='#172136', stroke=PURPLE, sw=1.4, rx=6, o=0)

    for i, cx in enumerate(cols):
        sc.rect(f'db-{i}', cx - bw / 2, y_zero - 1, bw, 2, fill=TEAL, rx=4, o=0)

    # Local one-hot zero prediction markers (small red pills on the zero line, offset left of bar)
    for i, cx in enumerate(cols):
        sc.circle(f'lp-{i}', cx - 23, y_zero, 4.0, fill=RED, o=0)

    # All text elements drawn after rects
    for i, cx in enumerate(w_xs):
        idx = i + 1
        sc.text(f'wt-{i}', cx, 33,
                bi(f'feat {idx}: {w_vals[i]}', f'特征 {idx}: {w_vals[i]}'),
                size=13, color=PURPLE, weight=700, o=0)

    for i, cx in enumerate(cols):
        sc.text(f'sg-{i}', cx, 238, signs[i], size=13, color=GREY, weight=600, o=0)
        ty = y_zero - y_test[i] * scale
        vy = ty - 9 if y_test[i] >= 0 else ty + 18
        sc.text(f'tv-{i}', cx, vy, f'{y_test[i]:.1f}', size=13, color=WHITE, weight=700, o=0)

    sc.text('loc-lbl', 200, 62,
            bi(f'separate IDs: predict 0 × (MSE {mse_loc:.2f})', f'独立槽位：全预测 0 ×（误差 {mse_loc:.2f}）'),
            size=13, color=RED, weight=700, o=0)

    # Step 1: Four unseen combinations and their true targets
    s1 = {'z-line': {'o': 1}}
    for i in range(4):
        s1[f'sg-{i}'] = {'o': 1}
        s1[f't-cap-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'tv-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In this toy task, after training on four cases, four unseen combinations have true targets {t0:.1f}, {t1:.1f}, {t2:.1f} and {t3:.1f}.',
                 f'在这个小例子里，用四种组合训练后，另外四种未见组合的真实目标为 {t0:.1f}、{t1:.1f}、{t2:.1f} 和 {t3:.1f}。'), s1)

    # Step 2: Separate-slot (one-hot) baseline predicts 0 on all 4 unseen combinations
    s2 = {'loc-lbl': {'o': 1, 'fill': YELLOW}}
    for i in range(4):
        s2[f't-cap-{i}'] = {'stroke': GREY}
        s2[f'tv-{i}'] = {'fill': GREY}
        s2[f'lp-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Giving each object its own separate slot leaves unseen slots at {loc0:.0f}, giving squared error {mse_loc:.2f}.',
                 f'给每个对象单独分配槽位时，未见槽位全预测为 {loc0:.0f}，均方误差高达 {mse_loc:.2f}。'), s2)

    # Step 3: Shared code learns 3 reusable feature weights (+2, -1, +0.5)
    s3 = {'loc-lbl': {'fill': RED}}
    for i in range(4):
        s3[f'lp-{i}'] = {'fill': RED}
    for i in range(3):
        s3[f'wb-{i}'] = {'o': 1, 'stroke': YELLOW}
        s3[f'wt-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'A shared code instead learns three reusable feature weights from training: {w0:.0f}, {w1:.0f} and {w2:.1f}.',
                 f'共享特征编码则从训练中学出三个可复用的特征权重：{w0:.0f}、{w1:.0f} 和 {w2:.1f}。'), s3)

    # Step 4: Recombining the 3 shared weights hits all 4 unseen targets exactly!
    s4 = {}
    for i in range(3):
        s4[f'wb-{i}'] = {'stroke': PURPLE}
        s4[f'wt-{i}'] = {'fill': PURPLE}
    for i in range(4):
        val = d_test[i]
        bh = abs(val) * scale
        by = y_zero - bh if val >= 0 else y_zero
        s4[f'db-{i}'] = {'o': 1, 'y': by, 'height': bh, 'fill': YELLOW}
        s4[f'tv-{i}'] = {'fill': YELLOW, 'text': f'{val:.1f} ✓'}
    sc.change(bi(f'Adding those shared weights with each new sign pattern hits {d0:.1f}, {d1:.1f}, {d2:.1f} and {d3:.1f} with zero error.',
                 f'按新组合的正负号把三个权重相加，就能零误差命中 {d0:.1f}、{d1:.1f}、{d2:.1f} 和 {d3:.1f}。'), s4)

    # Step 5: Final takeaway frame
    s5 = {}
    for i in range(4):
        s5[f'db-{i}'] = {'fill': TEAL}
        s5[f'tv-{i}'] = {'fill': TEAL}
    sc.change(bi('In this toy task, reusing features lets known pieces predict new combinations when the decoder fits how those pieces combine.',
                 '在这个小例子里，复用特征，只要解码方式契合组合规律，就能由已知拼出未见组合。'), s5)

    return sc


dims['shared-features-vs-local'] = scene_shared_features_vs_local().write(OUT, 'shared-features-vs-local')
print(json.dumps(dims))
