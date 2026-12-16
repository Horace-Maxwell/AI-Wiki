import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('diffusion-policy')
demos = ns['demos']
mus = ns['mus']
mse_action = float(ns['mse_action'])
K = int(ns['K'])
abar = ns['abar']
eps_hat = ns['eps_hat']
N_demos = int(ns['N'])

OUT = R / 'public' / 'anim' / 'diffusion-policy'


def trace_ddim(x_init, n_steps=10):
    ks = np.linspace(K, 0, n_steps + 1).round().astype(int)
    x = x_init[:, None].copy()
    mu_vec = mus[:, None]
    hist = [x[:, 0].copy()]
    for k, kp in zip(ks[:-1], ks[1:]):
        e = eps_hat(x, int(k), mu_vec)
        x0 = (x - np.sqrt(1.0 - abar[k]) * e) / np.sqrt(abar[k])
        x = np.sqrt(abar[kp]) * x0 + np.sqrt(1.0 - abar[kp]) * e
        hist.append(x[:, 0].copy())
    return np.array(hist)   # shape: (n_steps + 1, n_pts)


def scene_denoising_picks_a_side():
    n_demos = N_demos
    n_ddim = 10
    obs_edge = 0.5
    mu_left = float(mus[0])     # +0.990
    mu_right = float(mus[1])    # -1.011
    avg_act = mse_action        # +0.099

    # Draw the first 8 noise samples from the article's evaluation seed
    gen = np.random.default_rng(1)
    raw = gen.standard_normal(40)
    # Pick the first 8 within [-1.45, 1.45] so all start on stage
    x0s = raw[np.abs(raw) <= 1.45][:8]
    hist = trace_ddim(x0s, n_steps=n_ddim)   # (11, 8)
    mid_idx = 3                              # early-mid denoising step (3 of 10)

    sc = Scene(bi('Denoising picks a side; averaging crashes',
                  '去噪选定一边，取平均会撞上障碍'), h=258)

    def X(v):
        return 200.0 + float(v) * 102.0

    y_top = 52.0
    y_mid = 114.0
    y_act = 186.0
    y_axis = 204.0

    # Action number line and ticks
    sc.line('axis', X(-1.55), y_axis, X(1.55), y_axis, color=GREY, sw=1.5, o=0)
    for ti, tv in enumerate((-1, 0, 1)):
        tx = X(tv)
        sc.line(f'tk-{ti}', tx, y_axis, tx, y_axis + 5, color=GREY, sw=1.5, o=0)
        sc.text(f'tl-{ti}', tx, y_axis + 19, str(tv), size=13, color=GREY, o=0)

    # Central obstacle zone [-0.5, 0.5]
    ox0, ox1 = X(-obs_edge), X(obs_edge)
    sc.rect('obs-box', ox0, 152, ox1 - ox0, y_axis - 152,
            fill='#2a1720', stroke=RED, sw=1.5, rx=5, o=0)
    sc.text('obs-lbl', 200, 170, bi('obstacle', '障碍区'), size=13, color=RED, weight=600, o=0)

    # Demonstration dots (first 10 negative, first 10 positive from article demos)
    neg_d = demos[demos < 0][:7]
    pos_d = demos[demos > 0][:7]
    demo_ids = []
    for i, dv in enumerate(np.concatenate([neg_d, pos_d])):
        did = f'dm-{i}'
        row_off = (i % 2) * 7
        sc.circle(did, X(dv), y_axis - 7 - row_off, 3.2, fill=BLUE, o=0)
        demo_ids.append(did)

    sc.text('lbl-neg', X(mu_right) - 8, 244, f'✓ {mu_right:.2f}', size=13, color=BLUE, weight=600, o=0)
    sc.text('lbl-pos', X(mu_left) + 8, 244, f'✓ +{mu_left:.2f}', size=13, color=BLUE, weight=600, o=0)

    # Mean-regression action inside the obstacle
    sc.circle('avg-dot', X(avg_act), y_act + 6, 5.5, fill=RED, o=0)
    sc.text('lbl-avg', 200, 244,
            bi(f'✗ average {avg_act:.2f}', f'✗ 平均值 {avg_act:.2f}'),
            size=13, color=RED, weight=700, o=0)

    # Random start label and guide
    sc.line('top-guide', X(-1.48), y_top, X(1.48), y_top, color=DIM, sw=1.2, dash='3 3', o=0)
    sc.text('lbl-top', 200, 28,
            bi('start: random numbers', '起点：随机数'),
            size=13, color=GREY, weight=600, o=0)

    # Trails (as SVG path so tweening works cleanly) and moving sample dots
    sample_ids = []
    trail_ids = []
    ghost_ids = []
    for i in range(len(x0s)):
        x_s = X(hist[0, i])
        x_m = X(hist[mid_idx, i])
        x_f = X(hist[-1, i])
        gid = f'gh-{i}'
        tid = f'tr-{i}'
        sid = f'sp-{i}'
        sc.circle(gid, x_s, y_top, 3.2, fill=DIM, o=0)
        d_init = f'M {x_s:.2f} {y_top:.2f} L {x_s:.2f} {y_top:.2f} L {x_s:.2f} {y_top:.2f}'
        sc.path(tid, d_init, color=TEAL, sw=1.6, o=0)
        sc.circle(sid, x_s, y_top, 4.8, fill=YELLOW, o=0)
        ghost_ids.append(gid)
        trail_ids.append(tid)
        sample_ids.append((sid, tid, gid, x_s, x_m, x_f))

    # Step 1: Show obstacle and two demonstration clusters
    s1 = {
        'axis': {'o': 1}, 'tk-0': {'o': 1}, 'tk-1': {'o': 1}, 'tk-2': {'o': 1},
        'tl-0': {'o': 1}, 'tl-1': {'o': 1}, 'tl-2': {'o': 1},
        'obs-box': {'o': 1}, 'obs-lbl': {'o': 1},
        'lbl-neg': {'o': 1, 'fill': YELLOW}, 'lbl-pos': {'o': 1, 'fill': YELLOW},
    }
    for did in demo_ids:
        s1[did] = {'o': 0.85, 'fill': YELLOW}
    sc.change(bi(f'In this synthetic example, {n_demos} demonstrations pass an obstacle on two sides, near {mu_right:.2f} and +{mu_left:.2f}.',
                 f'在这个合成例子中，{n_demos} 条示范从障碍物两侧绕行，集中在 {mu_right:.2f} 和 +{mu_left:.2f} 附近。'), s1)

    # Step 2: Averaging crashes into the obstacle
    s2 = {'lbl-neg': {'fill': BLUE}, 'lbl-pos': {'fill': BLUE},
          'avg-dot': {'o': 1, 'fill': YELLOW}, 'lbl-avg': {'o': 1, 'fill': YELLOW}}
    for did in demo_ids:
        s2[did] = {'fill': BLUE, 'o': 0.45}
    sc.change(bi(f'A policy that predicts the average outputs {avg_act:.2f}, driving straight into the obstacle.',
                 f'预测平均值的策略输出 {avg_act:.2f}，正好撞进中间的障碍区。'), s2)

    # Step 3: Diffusion policy starts from random numbers
    s3 = {'avg-dot': {'fill': RED}, 'lbl-avg': {'fill': RED},
          'top-guide': {'o': 1}, 'lbl-top': {'o': 1, 'fill': YELLOW}}
    for sid, tid, gid, x_s, x_m, x_f in sample_ids:
        s3[sid] = {'o': 1, 'fill': YELLOW}
        s3[gid] = {'o': 0.7}
    sc.change(bi('A diffusion policy starts instead from random numbers scattered across the whole line.',
                 '扩散策略不取平均，而是从散落在整条线上的随机数出发。'), s3)

    # Step 4: Mid-denoising nudges samples away from the middle toward either side
    s4 = {'lbl-top': {'fill': GREY}}
    for sid, tid, gid, x_s, x_m, x_f in sample_ids:
        s4[sid] = {'cx': x_m, 'cy': y_mid, 'fill': YELLOW}
        s4[tid] = {'o': 0.75, 'stroke': YELLOW,
                   'd': f'M {x_s:.2f} {y_top:.2f} L {x_m:.2f} {y_mid:.2f} L {x_m:.2f} {y_mid:.2f}'}
    sc.change(bi('Each denoising step nudges a random value away from the middle toward one of the two sides.',
                 '每一步去噪都把随机数推离中间，移向两侧中的一侧。'), s4)

    # Step 5: After 10 denoising steps, every trial lands cleanly on one safe side
    s5 = {}
    for sid, tid, gid, x_s, x_m, x_f in sample_ids:
        s5[sid] = {'cx': x_f, 'cy': y_act - 6, 'fill': YELLOW}
        s5[tid] = {'o': 0.65, 'stroke': TEAL,
                   'd': f'M {x_s:.2f} {y_top:.2f} L {x_m:.2f} {y_mid:.2f} L {x_f:.2f} {y_act - 6:.2f}'}
    sc.change(bi(f'After {n_ddim} denoising steps, all eight drawn starts end near {mu_right:.2f} or +{mu_left:.2f}, away from the obstacle.',
                 f'经过 {n_ddim} 步去噪，画出的 8 个起点都落在 {mu_right:.2f} 或 +{mu_left:.2f} 附近，远离障碍。'), s5)

    # Step 6: Takeaway (settle colors so final frame stands alone)
    s6 = {'lbl-neg': {'fill': TEAL}, 'lbl-pos': {'fill': TEAL}}
    for sid, tid, gid, x_s, x_m, x_f in sample_ids:
        s6[sid] = {'fill': TEAL}
        s6[tid] = {'o': 0.45}
    sc.change(bi('In this small example, denoising picked one of the two good ways each time, instead of averaging them into a crash.',
                 '在这个小例子里，去噪每次选定两种好做法中的一种，而不是把它们平均成撞车。'), s6)

    return sc


dims = {'denoising-picks-a-side': scene_denoising_picks_a_side().write(OUT, 'denoising-picks-a-side')}
print(json.dumps(dims))
