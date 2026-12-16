import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('reservoir-computing')
N = int(ns['N'])
LAM = float(ns['LAM'])
WASH = int(ns['WASH'])
T = int(ns['T'])
u = ns['u']
y = ns['y']
tr = ns['tr']
te = ns['te']
make_reservoir = ns['make_reservoir']
run = ns['run']
features = ns['features']
ridge = ns['ridge']
nrmse = ns['nrmse']

D30 = np.column_stack([np.ones(T)] + [np.roll(u, j) for j in range(30)])
D30[:30] = 0.0
base30 = float(nrmse(y[te], D30[te] @ ridge(D30[tr], y[tr], LAM)))

rhos = [0.10, 0.50, 0.80, 0.90, 0.95, 1.00, 1.10, 1.30]
means = []
for rho in rhos:
    errs = []
    for s in range(3):
        W_r, W_in, b_r = make_reservoir(N, rho, seed=s)
        F_r = features(run(W_r, W_in, b_r, u), u)
        w_r = ridge(F_r[tr], y[tr], LAM)
        errs.append(float(nrmse(y[te], F_r[te] @ w_r)))
    means.append(float(np.mean(errs)))

e_01 = means[0]
e_08 = means[2]
e_09 = means[3]
e_13 = means[7]

W09, Win09, b09 = make_reservoir(N, 0.9, seed=0)
F09 = features(run(W09, Win09, b09, u), u)
s_short = slice(WASH, WASH + 250)
w_ols250 = np.linalg.lstsq(F09[s_short], y[s_short], rcond=None)[0]
w_rdg250 = ridge(F09[s_short], y[s_short], LAM)
e_ols250 = float(nrmse(y[te], F09[te] @ w_ols250))
e_rdg250 = float(nrmse(y[te], F09[te] @ w_rdg250))

rng7 = np.random.default_rng(7)
dist_13 = 0.0
for r_tmp in (0.9, 1.1, 1.3):
    W_t, Wi_t, b_t = make_reservoir(N, r_tmp, seed=0)
    xa_t = rng7.uniform(-1, 1, N)
    xb_t = rng7.uniform(-1, 1, N)
    if r_tmp == 1.3:
        Xa_t = run(W_t, Wi_t, b_t, u[:300], xa_t)
        Xb_t = run(W_t, Wi_t, b_t, u[:300], xb_t)
        dist_13 = float(np.linalg.norm(Xa_t[-1] - Xb_t[-1]))

assert (round(base30, 3), round(e_01, 3), round(e_08, 3), round(e_09, 3), round(e_13, 3)) == (0.371, 0.809, 0.191, 0.192, 0.449)
assert (round(e_ols250, 3), round(e_rdg250, 3), round(dist_13, 2)) == (0.380, 0.295, 5.41)

OUT = R / 'public' / 'anim' / 'reservoir-computing'


def scene_spectral_radius_memory_and_stability():
    sc = Scene(bi('Why a reservoir needs the right scale',
                  '储层的缩放为什么要刚刚好'), h=264)

    # Left panel: test NRMSE across spectral radius 0.1..1.3
    sc.text('ax-hdr', 105, 20, bi('test error vs scale', '测试误差与谱半径'),
            size=13, fill=WHITE, weight=700, o=0)
    ax = Axes(sc, 'ax', 40, 34, 130, 134, (0.05, 1.35), (0.0, 1.0),
              xticks=[0.1, 0.5, 0.9, 1.3], yticks=[0.0, 0.5, 1.0])

    sc.line('bl-ln', ax.X(0.05), ax.Y(base30), ax.X(1.35), ax.Y(base30),
            stroke=DIM, width=1.2, dash='3 3', o=0)
    sc.polyline('cv-esn', ax.pts(rhos, means), stroke=TEAL, width=2.1, o=0)

    for idx, (rho, err) in enumerate(zip(rhos, means)):
        col = RED if idx == 0 else (PURPLE if idx == 7 else TEAL)
        sc.circle(f'pt-{idx}', ax.X(rho), ax.Y(err), 3.6, fill=col, o=0)

    sc.text('ax-sub', 105, 206, bi('spectral radius (0.1 to 1.3)', '谱半径（0.1 至 1.3）'),
            size=13, fill=GREY, weight=600, o=0)

    # Right panel: 4 cards (rects drawn before text)
    cards = [
        ('low', 34, bi(f'scale 0.10: {e_01:.3f} ✗',
                       f'谱半径 0.10：{e_01:.3f} ✗'), RED),
        ('opt', 74, bi(f'scale 0.80: {e_08:.3f} ✓',
                       f'谱半径 0.80：{e_08:.3f} ✓'), TEAL),
        ('hi', 114, bi(f'scale 1.30: {e_13:.3f} ✗',
                       f'谱半径 1.30：{e_13:.3f} ✗'), PURPLE),
        ('rdg', 154, bi(f'250-step ridge: {e_rdg250:.3f} ✓',
                        f'短序列岭回归：{e_rdg250:.3f} ✓'), BLUE),
    ]
    for key, yb, lbl, col in cards:
        sc.rect(f'bx-{key}', 182, yb, 204, 32, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
        sc.text(f'tx-{key}', 190, yb + 21, lbl, size=13, fill=col, anchor='start', weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 224, 368, 30, fill='#172136', stroke=TEAL, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 244,
            bi('Fixed reservoir + linear readout needs fade',
               '固定随机储层配线性读出需兼顾记忆与遗忘'),
            size=13, fill=TEAL, weight=700, o=0)

    # Step 1: Too small spectral radius (0.10 -> 0.809) forgets history too fast
    s1 = ax.show()
    s1.update({
        'ax-hdr': {'o': 1}, 'ax-sub': {'o': 1}, 'bl-ln': {'o': 1},
        'cv-esn': {'o': 1},
        'pt-0': {'o': 1, 'fill': YELLOW, 'r': 5.0},
        'bx-low': {'o': 1, 'stroke': YELLOW}, 'tx-low': {'o': 1, 'fill': YELLOW},
    })
    for idx in range(1, len(rhos)):
        s1[f'pt-{idx}'] = {'o': 1}
    sc.change(bi(f'In this synthetic series, a reservoir scaled down to 0.10 forgets the past too fast, and the error is high ({e_01:.3f}).',
                 f'在这条合成序列上，把储层缩到 0.10，它忘得太快，误差很高（{e_01:.3f}）。'), s1)

    # Step 2: Broad optimum around 0.80..0.95 (0.191, 0.192)
    sc.change(bi(f'With the scale near 0.80 to 0.90, the memory lasts long enough, and the error falls to about {e_08:.2f}.',
                 f'缩放在 0.80 到 0.90 附近时，记忆刚好够长，误差降到约 {e_08:.2f}。'), {
        'pt-0': {'fill': RED, 'r': 3.6},
        'bx-low': {'stroke': DIM}, 'tx-low': {'fill': RED},
        'pt-2': {'fill': YELLOW, 'r': 5.0}, 'pt-3': {'fill': YELLOW, 'r': 5.0},
        'bx-opt': {'o': 1, 'stroke': YELLOW}, 'tx-opt': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Pushing scale to 1.30 breaks fading memory -> start states stay 5.41 apart, error rises to 0.449
    sc.change(bi(f'At 1.30, old effects never fade, and the error rises again to {e_13:.3f}.',
                 f'到 1.30，旧的影响不再消退，误差又升到 {e_13:.3f}。'), {
        'pt-2': {'fill': TEAL, 'r': 3.6}, 'pt-3': {'fill': TEAL, 'r': 3.6},
        'bx-opt': {'stroke': DIM}, 'tx-opt': {'fill': TEAL},
        'pt-7': {'fill': YELLOW, 'r': 5.0},
        'bx-hi': {'o': 1, 'stroke': YELLOW}, 'tx-hi': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Short 250-step training needs ridge penalty on linear readout (0.380 -> 0.295)
    sc.change(bi(f'Training on only 250 steps overfits (error {e_ols250:.3f}). A small penalty on the weights lowers it to {e_rdg250:.3f}.',
                 f'只用 250 步训练会过拟合（误差 {e_ols250:.3f}）。给权重加一点小惩罚，误差降到 {e_rdg250:.3f}。'), {
        'pt-7': {'fill': PURPLE, 'r': 3.6},
        'bx-hi': {'stroke': DIM}, 'tx-hi': {'fill': PURPLE},
        'bx-rdg': {'o': 1, 'stroke': YELLOW}, 'tx-rdg': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('In this small test, a middle scale works best: too small forgets, too large never lets go.',
                 '在这个小测试里，中等的缩放最好：太小会忘，太大又放不下旧的影响。'), {
        'bx-rdg': {'stroke': DIM}, 'tx-rdg': {'fill': BLUE},
        'bx-opt': {'stroke': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims = {'spectral-radius-memory-and-stability': scene_spectral_radius_memory_and_stability().write(OUT, 'spectral-radius-memory-and-stability')}
print(json.dumps(dims))
