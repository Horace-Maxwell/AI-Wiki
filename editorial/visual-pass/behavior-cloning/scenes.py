import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('behavior-cloning')
NB = int(ns['NB'])
total_cells = NB * NB
table = ns['table']
seen = ns['seen']
n_seen = int(seen.sum())
rollout = ns['rollout']
ACTIONS = ns['ACTIONS']
cell_fn = ns['cell']

# Evaluate across horizons using the article's exact seeds (100 + T)
ts = [25, 50, 100, 200]
j_bc = {}
eps_e = {}
eps_own = {}
for t in ts:
    je, ce, le, _ = rollout(None, 2000, t, 100 + t)
    eps_e[t] = float(np.mean(table[ce] != le))
    jb, _, _, eo = rollout(table, 2000, t, 100 + t)
    j_bc[t] = float(jb)
    eps_own[t] = float(eo)

pct_e100 = 100.0 * eps_e[100]
pct_own100 = 100.0 * eps_own[100]
err_ratio100 = eps_own[100] / eps_e[100]
train_err = int(round(float(np.mean(table[ns['C']] != ns['L']))))
n_demos = 5

# Extract one real crashed trajectory from the T=100 test batch (seed = 200)
rng = np.random.default_rng(100 + 100)
n_ep = 2000
y_arr = rng.normal(0.0, 0.1, n_ep)
v_arr = np.zeros(n_ep)
crashed = np.zeros(n_ep, dtype=bool)
ys_hist = [y_arr.copy()]
vs_hist = [v_arr.copy()]
for _ in range(100):
    a = table[cell_fn(y_arr, v_arr)]
    y_next = y_arr + v_arr
    v_next = v_arr + ACTIONS[a] + rng.normal(0.0, 0.02, n_ep)
    y_arr = np.where(crashed, y_arr, y_next)
    v_arr = np.where(crashed, v_arr, v_next)
    crashed |= np.abs(y_arr) > 1.0
    ys_hist.append(y_arr.copy())
    vs_hist.append(v_arr.copy())

crash_idx = int(np.where(crashed)[0][0])
path_yv = []
for step_y, step_v in zip(ys_hist, vs_hist):
    yv, vv = float(step_y[crash_idx]), float(step_v[crash_idx])
    path_yv.append((max(-1.0, min(1.0, yv)), max(-0.48, min(0.48, vv))))
    if abs(yv) > 1.0:
        break

OUT = R / 'public' / 'anim' / 'behavior-cloning'


def scene_compounding_drift():
    sc = Scene(bi('Why a perfect copy still drifts and crashes',
                  '为什么零训练误差的模仿者仍会撞车'), h=256)

    # Left panel: 20x20 state map (offset y in [-1, 1], speed v in [-0.5, 0.5])
    gx, gy, gw, gh = 22, 42, 160, 148
    cw, ch = gw / NB, gh / NB

    sc.text('grid-hdr', gx + gw / 2, 24,
            bi(f'{total_cells} lane states', f'{total_cells} 个车道状态格'),
            size=13, color=GREY, weight=700, o=0)
    sc.rect('grid-bg', gx, gy, gw, gh, fill='#151f33', stroke=DIM, sw=1.2, rx=4, o=0)
    sc.line('wall-l', gx, gy, gx, gy + gh, stroke=RED, width=2.4, o=0)
    sc.line('wall-r', gx + gw, gy, gx + gw, gy + gh, stroke=RED, width=2.4, o=0)

    seen_ids = []
    for idx in np.where(seen)[0]:
        iy, iv = int(idx // NB), int(idx % NB)
        cx = gx + iy * cw + 0.5
        cy = gy + (NB - 1 - iv) * ch + 0.5
        cid = f'c-{idx}'
        sc.rect(cid, cx, cy, cw - 1.0, ch - 1.0, fill=BLUE, rx=1.2, o=0)
        seen_ids.append(cid)

    def map_pt(yv, vv):
        px = gx + (yv + 1.0) / 2.0 * gw
        py = gy + (1.0 - (vv + 0.5) / 1.0) * gh
        return (px, py)

    pts = [map_pt(yv, vv) for yv, vv in path_yv]
    sc.polyline('drift-line', pts, stroke=RED, width=2.2, o=0)
    end_x, end_y = pts[-1]
    sc.circle('crash-dot', end_x, end_y, 4.8, fill=RED, o=0)

    sc.text('seen-lbl', gx + gw / 2, gy + gh + 20,
            bi(f'{n_seen} seen cells (0 err)', f'仅见过 {n_seen} 格（0 误差）'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('err-lbl', gx + gw / 2, gy + gh + 41,
            bi(f'own error: {pct_own100:.2f}% (✗)', f'自驾误差：{pct_own100:.2f}% (✗)'),
            size=13, color=RED, weight=700, o=0)

    # Right panel: average crash steps J vs trip length T
    ax = Axes(sc, 'ax', x=232, y=42, w=144, h=148,
              xlim=(0, 215), ylim=(0, 35),
              xticks=[0, 100, 200], yticks=[0, 10, 20, 30],
              xlabel=bi('trip steps', '行程步数'),
              ylabel=bi('crash steps', '撞车步数'), shown=False)

    curve_pts = ax.pts(ts, [j_bc[t] for t in ts])
    sc.polyline('j-line', curve_pts, stroke=RED, width=2.4, o=0)
    for t in ts:
        sc.circle(f'jp-{t}', ax.X(t), ax.Y(j_bc[t]), 4.2, fill=RED, o=0)

    sc.text('j100-lbl', ax.X(100) - 10, ax.Y(j_bc[100]) - 11,
            f'{j_bc[100]:.2f}', size=13, color=RED, anchor='end', weight=700, o=0)
    sc.text('j200-lbl', ax.X(200) - 10, ax.Y(j_bc[200]) + 4,
            f'{j_bc[200]:.2f}', size=13, color=RED, anchor='end', weight=700, o=0)

    # Step 1: 5 expert runs visit only 14 of 400 cells near center, 0 training error
    s1 = {
        'grid-hdr': {'o': 1}, 'grid-bg': {'o': 1},
        'wall-l': {'o': 0.5}, 'wall-r': {'o': 0.5},
        'seen-lbl': {'o': 1, 'fill': YELLOW},
    }
    for cid in seen_ids:
        s1[cid] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Made-up lane example: a copycat studies {n_demos} expert drives. They cover only {n_seen} of {total_cells} situations (cells), and it copies them perfectly.',
                 f'虚构车道例子：一个模仿者学习了 {n_demos} 次专家驾驶。这些驾驶只覆盖 {total_cells} 种情形（格子）中的 {n_seen} 种，它抄得一个错都没有。'), s1)

    # Step 2: Small push sends learner into unseen cells -> drifts to crash wall
    s2 = {cid: {'fill': BLUE} for cid in seen_ids}
    s2.update({
        'seen-lbl': {'fill': BLUE},
        'wall-l': {'o': 1}, 'wall-r': {'o': 1},
        'drift-line': {'o': 1, 'stroke': YELLOW},
        'crash-dot': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('Driving alone, a small push can send the copycat into a situation it never saw. With no advice there, mistakes pile up until it crashes.',
                 '独自驾驶时，一点随机扰动就可能把模仿者推进一个没见过的情形。那里没有可抄的示范，错误越积越多，直到撞车。'), s2)

    # Step 3: Error rate on own states vs expert states (4.19% vs 0.54%, ~8x)
    sc.change(bi(f'The copycat errs on {pct_e100:.2f}% of the expert\'s situations but {pct_own100:.2f}% of its own: nearly {err_ratio100:.0f} times more (100-step drives).',
                 f'在 100 步的驾驶里，模仿者在专家常遇到的情形下出错 {pct_e100:.2f}%，在自己开进去的情形下出错 {pct_own100:.2f}%，高出近 {err_ratio100:.0f} 倍。'), {
        'drift-line': {'stroke': RED}, 'crash-dot': {'fill': RED},
        'err-lbl': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Crash steps grow faster than trip length (9.21 at T=100 -> 32.71 at T=200)
    s4 = ax.show(1)
    s4.update({
        'err-lbl': {'fill': RED},
        'j-line': {'o': 1, 'stroke': YELLOW},
        'j100-lbl': {'o': 1, 'fill': YELLOW},
        'j200-lbl': {'o': 1, 'fill': YELLOW},
    })
    for t in ts:
        s4[f'jp-{t}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Doubling the trip from 100 to 200 steps raises the average steps spent crashed from {j_bc[100]:.2f} to {j_bc[200]:.2f}: more than double.',
                 f'行程从 100 步加倍到 200 步，平均撞车后度过的步数从 {j_bc[100]:.2f} 升到 {j_bc[200]:.2f}，增加了不止一倍。'), s4)

    # Step 5: Takeaway
    s5 = {
        'j-line': {'stroke': RED},
        'j100-lbl': {'fill': RED},
        'j200-lbl': {'fill': RED},
    }
    for t in ts:
        s5[f'jp-{t}'] = {'fill': RED}
    sc.change(bi('In this small run, copying only what experts did leaves unseen situations unguarded, so one small drift can snowball into a crash.',
                 '在这个小例子里，只抄专家做过的，就管不到没见过的情形，一次小偏离就可能滚雪球般变成撞车。'), s5)

    return sc


dims = {'compounding-drift': scene_compounding_drift().write(OUT, 'compounding-drift')}
print(json.dumps(dims))
