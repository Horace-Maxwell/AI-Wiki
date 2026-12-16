import json, sys
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('particle-filter')
Q, R_var, T = ns['Q'], ns['R'], ns['T']
f_dyn, h_obs = ns['f'], ns['h']
systematic = ns['systematic']
xs, ys = ns['xs'], ns['ys']
pf = ns['pf']
data = ns['data']
particle_filter = ns['particle_filter']
ekf = ns['ekf']
rmse = ns['rmse']

k_step = int(ns['k'])                           # 42
x_true = float(xs[k_step - 1])                  # -8.71
pos_w = float(pf['pos'][k_step - 1])            # 0.515
m_mean = float(pf['mean'][k_step - 1])          # 0.88
n_part = 500

# Replay exact bootstrap filter up to step k = 42 to capture predicted, weighted, resampled clouds
rng = np.random.default_rng(11)
xp = rng.normal(0.0, np.sqrt(2.0), n_part)
wp = np.full(n_part, 1.0 / n_part)
for step in range(1, k_step + 1):
    xp_pred = f_dyn(xp, step) + rng.normal(0.0, np.sqrt(Q), n_part)
    logl = -0.5 * (ys[step - 1] - h_obs(xp_pred)) ** 2 / R_var
    wp = wp * np.exp(logl - logl.max())
    wp = wp / wp.sum()
    idx = systematic(wp, rng.uniform(0.0, 1.0 / n_part))
    xp_res = xp_pred[idx]
    xp, wp = xp_res, np.full(n_part, 1.0 / n_part)
    if step == k_step:
        # Recompute weights right before resampling at step 42 for display
        w_pre = np.exp(logl - logl.max())
        w_pre /= w_pre.sum()

# 16 histogram bins across [-16, 16] for crystal-clear animated particle bars
edges = np.linspace(-16.0, 16.0, 17)
centers = 0.5 * (edges[:-1] + edges[1:])
h_pred, _ = np.histogram(np.clip(xp_pred, -15.99, 15.99), bins=edges)
h_pred = h_pred / float(n_part)
h_wgt, _ = np.histogram(np.clip(xp_pred, -15.99, 15.99), bins=edges, weights=w_pre)
h_res, _ = np.histogram(np.clip(xp_res, -15.99, 15.99), bins=edges)
h_res = h_res / float(n_part)

# 20-dataset mean RMSE for N=200 vs EKF (from Part 6)
pf200_rmse = float(np.mean([rmse(particle_filter(y, 200, 500 + s, 'always')['mean'], x)
                            for s, (x, y) in enumerate(data)]))
ekf_rmse = float(np.mean([rmse(ekf(y)[0], x) for x, y in data]))

OUT = R / 'public' / 'anim' / 'particle-filter'
dims = {}


def scene_particle_bimodal_cloud():
    sc = Scene(bi('Keeping two peaks when signs look alike',
                  '粒子滤波：正负难辨时同时保留两簇猜测'), h=308)

    ax = Axes(sc, 'ax', x=48, y=28, w=322, h=172,
              xlim=(-16, 16), ylim=(0, 0.34),
              xticks=[-15, -10, -5, 0, 5, 10, 15], yticks=[0, 0.15, 0.30],
              xlabel=bi('state x', '状态 x'), ylabel=bi('share', '权重占比'), shown=False)

    bw = (ax.X(edges[1]) - ax.X(edges[0])) - 2.5
    base_y = ax.Y(0)
    for i, c in enumerate(centers):
        hp = max(2.0, base_y - ax.Y(float(h_pred[i])))
        sc.rect(f'b-{i}', ax.X(edges[i]) + 1.25, base_y - hp, bw, hp,
                fill=BLUE, rx=2, o=0)

    # True state marker at x = -8.71 and misleading single-mean marker at x = 0.88
    sc.line('ln-tr', ax.X(x_true), ax.Y(0), ax.X(x_true), ax.Y(0.32),
            stroke=TEAL, width=2.0, dash='4 3', o=0)
    sc.text('l-tr', ax.X(x_true), ax.Y(0.33) - 2,
            bi(f'truth {x_true:.2f}', f'真值 {x_true:.2f}'),
            size=13, color=TEAL, weight=700, o=0)

    sc.line('ln-mn', ax.X(m_mean), ax.Y(0), ax.X(m_mean), ax.Y(0.24),
            stroke=RED, width=2.0, dash='3 3', o=0)
    sc.text('l-mn', ax.X(m_mean), ax.Y(0.255),
            bi(f'mean {m_mean:.2f} ✗', f'单点均值 {m_mean:.2f} ✗'),
            size=13, color=RED, weight=700, o=0)

    sc.text('l-pos', ax.X(9.2), ax.Y(0.30),
            bi(f'x>0: {pos_w:.3f}', f'正侧 {pos_w:.3f}'),
            size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 256, 376, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 279,
            bi('Particle clouds track multi-peak beliefs',
               '加权粒子云能同时保住多个峰值，不怕单条钟形曲线抓空'),
            size=13, color=YELLOW, weight=700, o=0)

    def set_hist(vals, col_fn):
        u = {}
        for i in range(len(centers)):
            hv = max(2.0, base_y - ax.Y(float(vals[i])))
            u[f'b-{i}'] = {'y': base_y - hv, 'height': hv, 'fill': col_fn(i)}
        return u

    # Step 1: Move 500 guesses through motion model at step 42 (truth -8.71)
    s1 = ax.show(1)
    for i in range(len(centers)):
        s1[f'b-{i}'] = {'o': 1, 'fill': YELLOW}
    s1['ln-tr'] = {'o': 1}
    s1['l-tr'] = {'o': 1}
    sc.change(bi(f'In a made-up tracking run, at step {k_step} the true position is {x_true:.2f}. We start with {n_part} random guesses (particles).',
                 f'在一次虚构的跟踪里，第 {k_step} 步真实位置是 {x_true:.2f}。先放出 {n_part} 个随机猜测（粒子）。'), s1)

    # Step 2: Sensor y = x^2/20 weights both -x and +x peaks high (0.515 on x > 0)
    s2 = set_hist(h_wgt, lambda i: YELLOW if abs(centers[i]) > 5.0 else DIM)
    s2['l-pos'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'The sensor cannot tell plus from minus, so guesses on both sides score high. {pos_w:.3f} of the weight is above 0.',
                 f'传感器分不清正负，所以两边的猜测得分都高，{pos_w:.3f} 的权重在 0 的右边。'), s2)

    # Step 3: Resampling copies strong guesses in both clumps, drops middle guesses
    s3 = set_hist(h_res, lambda i: YELLOW if h_res[i] > 0.05 else BLUE)
    s3['l-pos'] = {'fill': PURPLE}
    sc.change(bi('Then we copy the high-scoring guesses and drop the weak ones in between. Both clumps survive.',
                 '然后复制得分高的猜测，丢掉中间得分低的。左右两簇都保留下来。'), s3)

    # Step 4: Single mean (0.88) falls into empty gap; 20-run EKF averages RMSE 19.51 vs 4.78
    s4 = set_hist(h_res, lambda i: TEAL if centers[i] < 0 else PURPLE)
    s4['ln-mn'] = {'o': 1, 'stroke': YELLOW}
    s4['l-mn'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'One average ({m_mean:.2f}) lands in the empty gap. Over many made-up runs, a one-bell filter (EKF) errs by {ekf_rmse:.2f}; the particles by {pf200_rmse:.2f}.',
                 f'平均成一个数（{m_mean:.2f}）会落在空白处。多次虚构跟踪里，单峰滤波器（EKF）误差 {ekf_rmse:.2f}，粒子只有 {pf200_rmse:.2f}。'), s4)

    # Step 5: Takeaway
    sc.change(bi('In this example, a cloud of weighted guesses kept both possibilities, which a single bell curve cannot.',
                 '在这个例子里，一团带权重的猜测同时保住了两种可能，这是单条钟形曲线做不到的。'), {
        'ln-mn': {'stroke': RED}, 'l-mn': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


dims['particle-bimodal-cloud'] = scene_particle_bimodal_cloud().write(
    OUT, 'particle-bimodal-cloud'
)
print(json.dumps(dims))
