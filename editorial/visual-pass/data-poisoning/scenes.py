import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('data-poisoning')
make = ns['make']
fit = ns['fit']
predict = ns['predict']
acc = ns['acc']
robust_keep = ns['robust_keep']
flip_random = ns['flip_random']
inject = ns['inject']

xtr, ytr = ns['xtr'], ns['ytr']
xte, yte = ns['xte'], ns['yte']
w0 = ns['w0']
RADIUS = float(ns['RADIUS'])

# Exact cases from the article namespace
x_c, y_c, bad_c = ns['cases'][1][1]
w_c = fit(x_c, y_c)
keep_c = robust_keep(x_c, y_c)
w_cf = fit(x_c[keep_c], y_c[keep_c])

acc_clean = acc(w0, xte, yte)
acc_corner = acc(w_c, xte, yte)
acc_filt = acc(w_cf, xte, yte)
n_corner = int(bad_c.sum())
drop_corner = int((bad_c & ~keep_c).sum())

# Replay the exact RNG sequence up to the first targeted point (-0.4, 2.0)
ns['rng'] = np.random.default_rng(20)
_xtr, _ytr = make(ns['N_TRAIN'])
_xte, _yte = make(ns['N_TEST'])
for _rate in [0.0, 0.05, 0.10, 0.20, 0.30]:
    _k = int(round(_rate * len(_ytr)))
    flip_random(_xtr, _ytr, _k)
    inject(_xtr, _ytr, _k, ns['CORNER'], 1.0)
inject(_xtr, _ytr, 80, ns['CORNER'], 1.0)
inject(_xtr, _ytr, 120, ns['CORNER'], 1.0)
inject(_xtr, _ytr, 80, ns['edge'], 1.0)

target = np.array([-0.4, 2.0])
k_targ = None
for _k in range(1, 81):
    x_t, y_t, bad_t = inject(_xtr, _ytr, _k, target, 1.0)
    w_t = fit(x_t, y_t)
    if predict(w_t, target[None])[0] > 0:
        keep_t = robust_keep(x_t, y_t)
        k_targ = _k
        drop_targ = int((bad_t & ~keep_t).sum())
        acc_targ = acc(w_t, _xte, _yte)
        break

assert k_targ == 8 and drop_corner == 80 and drop_targ == 0

OUT = R / 'public' / 'anim' / 'data-poisoning'
dims = {}


def clip_line(w, xlim, ylim):
    """Clip w[0]*x + w[1]*y + w[2] = 0 to box (xlim, ylim)."""
    a, b, c = float(w[0]), float(w[1]), float(w[2])
    pts = []
    for x in xlim:
        if abs(b) > 1e-9:
            y = -(a * x + c) / b
            if ylim[0] - 1e-6 <= y <= ylim[1] + 1e-6:
                pts.append((x, min(max(y, ylim[0]), ylim[1])))
    for y in ylim:
        if abs(a) > 1e-9:
            x = -(b * y + c) / a
            if xlim[0] - 1e-6 <= x <= xlim[1] + 1e-6:
                pts.append((min(max(x, xlim[0]), xlim[1]), y))
    uniq = []
    for p in pts:
        if all( hypot := ((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2) > 1e-6 for q in uniq):
            uniq.append(p)
    uniq.sort()
    return uniq[0], uniq[-1]


def ellipse_path(ax, x, y, c_label=1.0, n_pts=48):
    m = y == c_label
    med = np.median(x[m], axis=0)
    mad = 1.4826 * np.median(np.abs(x[m] - med), axis=0)
    rx, ry = RADIUS * float(mad[0]), RADIUS * float(mad[1])
    cmds = []
    for i in range(n_pts + 1):
        ang = 2 * np.pi * i / n_pts
        px = ax.X(float(med[0]) + rx * np.cos(ang))
        py = ax.Y(float(med[1]) + ry * np.sin(ang))
        cmds.append(f"{'M' if i == 0 else 'L'}{px:.2f} {py:.2f}")
    return ' '.join(cmds)


def scene_poisoning_and_filter():
    sc = Scene(bi('How bad training data steers a model',
                  '坏训练数据怎样带偏模型'), h=296)

    ax = Axes(sc, 'ax', x=42, y=28, w=230, h=190,
              xlim=(-5.6, 5.9), ylim=(-4.2, 5.3),
              xticks=[-4, 0, 4], yticks=[-4, 0, 4],
              equal=True, shown=False)

    # Representative clean samples from xtr inside clear region (leaving y < -2.4 free for group labels)
    neg_pts = [p for p in xtr[ytr == -1] if -3.8 <= p[0] <= -0.3 and -2.1 <= p[1] <= 2.2][:18]
    pos_pts = [p for p in xtr[ytr == 1] if 0.4 <= p[0] <= 3.9 and -2.1 <= p[1] <= 2.2][:18]

    clean_ids = []
    for i, p in enumerate(neg_pts):
        clean_ids.append(sc.circle(f'cn-{i}', ax.X(p[0]), ax.Y(p[1]), 2.8, fill=BLUE, o=0))
    for i, p in enumerate(pos_pts):
        clean_ids.append(sc.circle(f'cp-{i}', ax.X(p[0]), ax.Y(p[1]), 2.8, fill=TEAL, o=0))

    sc.text('lbl-neg', ax.X(-3.6), ax.Y(-3.3), bi('−1 group', '−1 组'), size=13, fill=BLUE, weight=700, o=0)
    sc.text('lbl-pos', ax.X(3.8), ax.Y(3.9), bi('+1 group', '+1 组'), size=13, fill=TEAL, weight=700, o=0)

    # Outlier check ring (path so smooth morphing works and lines don't collide)
    d_ell_c = ellipse_path(ax, x_c, y_c, 1.0)
    d_ell_t = ellipse_path(ax, x_t, y_t, 1.0)
    sc.path('ell', d_ell_c, stroke=TEAL, width=1.8, dash='4 3', o=0)

    # Corner poisons (representative 8 of the 80 injected points at (-4, 4))
    c_pts = x_c[bad_c][:8]
    corner_ids = []
    for i, p in enumerate(c_pts):
        corner_ids.append(sc.circle(f'badc-{i}', ax.X(p[0]), ax.Y(p[1]), 3.3, fill=RED, o=0))
    sc.text('lbl-corner', ax.X(-4.0), 16,
            bi(f'✗ {drop_corner}/{n_corner} dropped', f'✗ 过滤 {drop_corner}/{n_corner}'),
            size=13, fill=RED, weight=700, o=0)

    # Targeted point and 8 close poisons at (-0.4, 2.0)
    sc.circle('targ-ring', ax.X(target[0]), ax.Y(target[1]), 6.2, fill='none', stroke=YELLOW, stroke_width=2.0, o=0)
    t_pts = x_t[bad_t]
    targ_ids = []
    for i, p in enumerate(t_pts):
        targ_ids.append(sc.circle(f'badt-{i}', ax.X(p[0]), ax.Y(p[1]), 3.1, fill=RED, o=0))

    # Decision boundary line
    box_x, box_y = (-5.3, 5.5), (-3.8, 4.9)
    p0a, p0b = clip_line(w0, box_x, box_y)
    pca, pcb = clip_line(w_c, box_x, box_y)
    pfa, pfb = clip_line(w_cf, box_x, box_y)
    pta, ptb = clip_line(w_t, box_x, box_y)
    sc.line('bdry', ax.X(p0a[0]), ax.Y(p0a[1]), ax.X(p0b[0]), ax.Y(p0b[1]), stroke=WHITE, width=2.4, o=0)

    # Right side: live test-accuracy bar + status label (numbers directly attached to the bar)
    bar_x, bar_w, bar_bot, bar_max_h = 314, 44, 198, 120
    def acc_y_h(val):
        # map accuracy [0.50, 1.00] to bar height [0, bar_max_h]
        h = max(6.0, (val - 0.50) / 0.50 * bar_max_h)
        return bar_bot - h, h

    y0, h0 = acc_y_h(acc_clean)
    yc, hc = acc_y_h(acc_corner)
    yf, hf = acc_y_h(acc_filt)
    yt, ht = acc_y_h(acc_targ)

    sc.text('acc-hd', 336, 44, bi('Test accuracy', '测试准确率'), size=13, fill=GREY, weight=600, o=0)
    sc.rect('acc-bg', bar_x, bar_bot - bar_max_h, bar_w, bar_max_h, fill='#172136', stroke=DIM, sw=1.2, rx=5, o=0)
    sc.rect('acc-bar', bar_x, y0, bar_w, h0, fill=TEAL, rx=5, o=0)
    sc.text('acc-val', 336, y0 - 8, f'{acc_clean:.3f}', size=14, fill=TEAL, weight=700, o=0)
    sc.text('chk-lbl', 336, 222, bi(f'radius {RADIUS:.1f}', f'检查半径 {RADIUS:.1f}'), size=13, fill=TEAL, o=0)

    # Bottom takeaway banner
    sc.rect('take-bg', 14, 250, 372, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('take-txt', 200, 250 + 17 + 5,
            bi('Outlier checks miss close targeted shifts',
               '离群检查能拦远处脏数据，难防正常范围内的定向偏移'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Step 1: Clean data and clean boundary
    s1 = ax.show(1)
    for cid in clean_ids:
        s1[cid] = {'o': 0.7}
    s1.update({
        'lbl-neg': {'o': 1}, 'lbl-pos': {'o': 1},
        'bdry': {'o': 1, 'stroke': YELLOW},
        'acc-hd': {'o': 1}, 'acc-bg': {'o': 1},
        'acc-bar': {'o': 1, 'fill': YELLOW},
        'acc-val': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this synthetic example, clean data sit in two groups, −1 and +1. The model learns a dividing line with {acc_clean:.3f} test accuracy.',
                 f'在这个合成例子里，干净数据分成 −1 和 +1 两组。模型学出一条分界线，测试准确率为 {acc_clean:.3f}。'), s1)

    # Step 2: 80 distant corner poisons pull the dividing line
    s2 = {
        'bdry': {'x1': ax.X(pca[0]), 'y1': ax.Y(pca[1]), 'x2': ax.X(pcb[0]), 'y2': ax.Y(pcb[1]), 'stroke': YELLOW},
        'acc-bar': {'y': yc, 'height': hc, 'fill': RED},
        'acc-val': {'y': yc - 8, 'text': f'{acc_corner:.3f}', 'fill': YELLOW},
        'lbl-corner': {'o': 1, 'fill': YELLOW,
                       'text': bi(f'+1 fake ({n_corner})', f'+1 假点 ({n_corner})')},
    }
    for cid in corner_ids:
        s2[cid] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Adding {n_corner} fake +1 points in the far corner pulls the line off course, dropping accuracy to {acc_corner:.3f}.',
                 f'在远角塞进 {n_corner} 个假 +1 点，会把分界线拉偏，准确率跌到 {acc_corner:.3f}。'), s2)

    # Step 3: Outlier check drops all 80 corner points and restores 0.939
    s3 = {
        'ell': {'o': 1, 'stroke': YELLOW},
        'chk-lbl': {'o': 1, 'fill': YELLOW},
        'lbl-corner': {'fill': RED,
                       'text': bi(f'✗ {drop_corner}/{n_corner} dropped', f'✗ 过滤 {drop_corner}/{n_corner}')},
        'bdry': {'x1': ax.X(pfa[0]), 'y1': ax.Y(pfa[1]), 'x2': ax.X(pfb[0]), 'y2': ax.Y(pfb[1]), 'stroke': WHITE},
        'acc-bar': {'y': yf, 'height': hf, 'fill': TEAL},
        'acc-val': {'y': yf - 8, 'text': f'{acc_filt:.3f}', 'fill': TEAL},
    }
    for cid in corner_ids:
        s3[cid] = {'o': 0.3, 'fill': RED}
    sc.change(bi(f'An outlier check drops points beyond {RADIUS:.1f} spread units from their group centre, removing all {drop_corner} and restoring {acc_filt:.3f}.',
                 f'离群检查删掉离本组中心超过 {RADIUS:.1f} 倍离散度的点，清除全部 {drop_corner} 个假点并恢复 {acc_filt:.3f}。'), s3)

    # Step 4: 8 close targeted copies stay inside the check, flip the target, accuracy 0.940
    s4 = {
        'ell': {'d': d_ell_t, 'stroke': TEAL},
        'targ-ring': {'o': 1, 'stroke': YELLOW},
        'bdry': {'x1': ax.X(pta[0]), 'y1': ax.Y(pta[1]), 'x2': ax.X(ptb[0]), 'y2': ax.Y(ptb[1]), 'stroke': YELLOW},
        'acc-bar': {'y': yt, 'height': ht, 'fill': TEAL},
        'acc-val': {'y': yt - 8, 'text': f'{acc_targ:.3f}', 'fill': YELLOW},
        'chk-lbl': {'fill': YELLOW,
                    'text': bi(f'{k_targ}/{k_targ} kept inside', f'{k_targ}/{k_targ} 留在圈内')},
    }
    for tid in targ_ids:
        s4[tid] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Adding {k_targ} copies of one −1 point near the line, labelled +1, stays inside the check, flips that target, and leaves accuracy at {acc_targ:.3f}.',
                 f'把分界线旁一个 −1 点复制 {k_targ} 份并标成 +1，副本留在圈内、翻转该点，准确率仍达 {acc_targ:.3f}。'), s4)

    # Step 5: Takeaway
    s5 = {
        'targ-ring': {'stroke': RED},
        'bdry': {'stroke': WHITE},
        'acc-val': {'fill': TEAL},
        'chk-lbl': {'fill': RED},
        'take-bg': {'o': 1},
        'take-txt': {'o': 1},
    }
    for tid in targ_ids:
        s5[tid] = {'fill': RED}
    sc.change(bi('Outlier filters catch distant junk, but targeted bad data inside a normal group can steer one answer while overall accuracy looks fine.',
                 '离群过滤能拦住远处脏数据，但藏在正常范围内的定向坏数据能在不伤整体准确率下改掉特定结果。'), s5)

    return sc


dims['poisoning-and-filter'] = scene_poisoning_and_filter().write(OUT, 'poisoning-and-filter')
print(json.dumps(dims))
