import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('multiview-learning')
fit_cca = ns['fit_cca']
data = ns['data']
correlation = ns['correlation']

x_tr, y_tr = data()
n_rows = len(x_tr)
mx, my, a_vec, b_vec, s_vals = fit_cca(x_tr, y_tr)
corr_cca = correlation((x_tr - mx) @ a_vec, (y_tr - my) @ b_vec)
sv_cca = float(s_vals[0])

vx = np.linalg.eigh(np.cov(x_tr, rowvar=False))[1][:, -1]
vy = np.linalg.eigh(np.cov(y_tr, rowvar=False))[1][:, -1]
corr_pca = abs(correlation(x_tr @ vx, y_tr @ vy)) + 0.0

n_hold = 1000
f_hold = np.random.default_rng(31).normal(size=(n_hold, 5))
s_h, e1_h, e2_h, e3_h, e4_h = f_hold.T
xt = np.c_[s_h + 0.2 * e1_h, 4.0 * e2_h]
yt = np.c_[-2.0 * s_h + 0.3 * e3_h, 5.0 * e4_h]
corr_hold = correlation((xt - mx) @ a_vec, (yt - my) @ b_vec)

perm = np.random.default_rng(11).permutation(len(y_tr))
sv_shuf = float(fit_cca(x_tr, y_tr[perm])[-1][0])

pca_dir = vx / np.linalg.norm(vx)
if pca_dir[1] < 0:
    pca_dir = -pca_dir
cca_dir = a_vec / np.linalg.norm(a_vec)
if cca_dir[0] < 0:
    cca_dir = -cca_dir

OUT = R / 'public' / 'anim' / 'multiview-learning'


def scene_paired_cca():
    sc = Scene(bi('Finding a quiet signal shared by two views',
                  '从两路强干扰中找回共享信号'), h=256)

    cx, cy, u = 96, 124, 12.0
    arr_len = 3.8
    bx, bmax, bh = 204, 168.0, 20
    y_b1, y_b2, y_b3 = 66, 118, 170

    def px(v):
        return cx + u * float(v)

    def py(v):
        return cy - u * float(v)

    # All rects first
    for k, yb in enumerate((y_b1, y_b2, y_b3)):
        sc.rect(f'bg-{k}', bx, yb, bmax, bh, fill='#172136', stroke=DIM, sw=1.0, rx=4, o=0)
    sc.rect('bar-0', bx, y_b1, max(3.0, bmax * corr_pca), bh, fill=RED, rx=4, o=0)
    sc.rect('bar-1', bx, y_b2, bmax * corr_hold, bh, fill=TEAL, rx=4, o=0)
    sc.rect('bar-2', bx, y_b3, bmax * sv_shuf, bh, fill=PURPLE, rx=4, o=0)

    # Equal-scale 2D scatter of Sensor X (narrow shared signal horizontally, ±4 noise vertically)
    sc.line('ax-h', cx - 54, cy, cx + 54, cy, stroke=DIM, width=1.2, o=0)
    sc.line('ax-v', cx, cy - 56, cx, cy + 56, stroke=DIM, width=1.2, o=0)

    pts_uniq = sorted({(round(float(r[0]), 4), round(float(r[1]), 4)) for r in x_tr})
    for idx, (xv, yv) in enumerate(pts_uniq):
        col = TEAL if xv > 0 else BLUE
        sc.circle(f'pt-{idx}', px(xv), py(yv), 4.0, fill=col, o=0)

    # Projection direction arrow (starts along vertical PCA noise axis, rotates to horizontal CCA axis)
    sc.arrow('proj', cx, cy, px(arr_len * pca_dir[0]), py(arr_len * pca_dir[1]),
             stroke=RED, width=2.6, o=0)

    # 6 short labels total, strictly clear of left plot [68..180] and bar rects
    sc.text('l-hdr', cx, 32, bi('Sensor X (equal scale)', '传感器 X（等比例）'), size=13, fill=GREY, weight=600, o=0)
    sc.text('r-hdr', 288, 32, bi('Cross-view agreement', '跨视图一致度'), size=14, fill=GREY, weight=600, o=0)
    sc.text('lbl-0', 288, y_b1 - 7,
            bi(f'separate PCA: {corr_pca:.2f} ✗', f'各自取主成分：{corr_pca:.2f} ✗'),
            size=13, fill=RED, weight=600, o=0)
    sc.text('lbl-1', 288, y_b2 - 7,
            bi(f'paired CCA ({n_hold} new): {corr_hold:.3f} ✓', f'配对 CCA（{n_hold} 新对）：{corr_hold:.3f} ✓'),
            size=13, fill=TEAL, weight=600, o=0)
    sc.text('lbl-2', 288, y_b3 - 7,
            bi(f'shuffled pairs: {sv_shuf:.3f} ✗', f'打乱配对奇异值：{sv_shuf:.3f} ✗'),
            size=13, fill=PURPLE, weight=600, o=0)
    sc.text('bot', 200, 236,
            bi(f'training CCA correlation {corr_cca:.3f} (singular value {sv_cca:.3f})',
               f'训练集投影相关 {corr_cca:.3f}（正则化奇异值 {sv_cca:.3f}）'),
            size=13, fill=GREY, weight=600, o=0)

    n_uniq = len(pts_uniq)

    # Step 1: Sensor X has tall vertical noise (±4) and narrow horizontal shared signal -> separate PCA gets 0
    s1 = {
        'ax-h': {'o': 1}, 'ax-v': {'o': 1},
        'l-hdr': {'o': 1}, 'r-hdr': {'o': 1},
        'proj': {'o': 1, 'stroke': YELLOW},
        'bg-0': {'o': 1}, 'bar-0': {'o': 1, 'fill': YELLOW},
        'lbl-0': {'o': 1, 'fill': YELLOW},
    }
    for idx in range(n_uniq):
        s1[f'pt-{idx}'] = {'o': 1}
    sc.change(bi(f'Made-up sensors: squeezing each one alone follows its widest spread, the tall noise. Agreement across sensors: {corr_pca:.2f}.',
                 f'虚构传感器：单独压缩时，箭头顺着最大的竖向干扰，两路相关系数为 {corr_pca:.2f}。'), s1)

    # Step 2: Paired CCA rotates arrow 90 degrees to horizontal shared signal -> correlation 0.970
    sc.change(bi(f'Using the {n_rows} paired rows, CCA swings the direction horizontal to the quiet shared signal (training correlation {corr_cca:.3f}).',
                 f'利用 {n_rows} 行配对关系，CCA 把投影转到横向的微弱共享信号上（训练相关达 {corr_cca:.3f}）。'), {
        'bar-0': {'fill': RED}, 'lbl-0': {'fill': RED},
        'proj': {
            'x2': px(arr_len * cca_dir[0]),
            'y2': py(arr_len * cca_dir[1]),
            'stroke': YELLOW,
        },
        'bot': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Held-out 1000 new pairs confirm 0.971 correlation
    sc.change(bi(f'On {n_hold} new held-out pairs, those frozen projections keep {corr_hold:.3f} correlation.',
                 f'把学到的投影直接用于 {n_hold} 对全新留出样本，跨视图相关依然高达 {corr_hold:.3f}。'), {
        'proj': {'stroke': TEAL},
        'bot': {'fill': GREY},
        'bg-1': {'o': 1}, 'bar-1': {'o': 1, 'fill': YELLOW},
        'lbl-1': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Shuffling row IDs breaks pairing -> singular value drops to 0.444
    sc.change(bi(f'Row pairing is essential: shuffling which rows match drops the fitted top singular value from {sv_cca:.3f} to {sv_shuf:.3f}.',
                 f'逐行配对必不可少：打乱两表的配对编号后，第一奇异值会从 {sv_cca:.3f} 跌到 {sv_shuf:.3f}。'), {
        'bar-1': {'fill': TEAL}, 'lbl-1': {'fill': TEAL},
        'bg-2': {'o': 1}, 'bar-2': {'o': 1, 'fill': YELLOW},
        'lbl-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Squeezing views separately can keep their loudest noise; using the pairing lets CCA pick out what both sensors share.',
                 '单独压缩各视图可能只留下最响的噪声；用上配对关系，CCA 才能找出两路共享的信号。'), {
        'bar-2': {'fill': PURPLE},
        'lbl-2': {'fill': PURPLE},
    })

    return sc


dims = {'paired-cca-shared-signal': scene_paired_cca().write(OUT, 'paired-cca-shared-signal')}
print(json.dumps(dims))
