import json, sys
sys.path.insert(0, '/Users/horacedong/Desktop/Github/AI-Wiki-interactive/scripts')
from animkit import *
import numpy as np

R = Path(__file__).resolve().parents[3]
ns = article_ns('rectified-flow')
field = ns['field']
exact = ns['exact']
euler = ns['euler']

probes = np.array([-2.0, 0.0, 2.0])
targets = exact(probes, 1.0, reflow=False)   # [0.8, 2.0, 3.2]

# 1-step original Euler (all collapse to 2.0!)
e1_orig = euler(probes, 1, reflow=False)
err1_orig = float(np.max(np.abs(e1_orig - targets)))

# 4-step original Euler trajectory (t = 0, 0.25, 0.5, 0.75, 1.0)
ts4 = [0.0, 0.25, 0.5, 0.75, 1.0]
traj4 = [probes.copy()]
cur = probes.copy()
for i in range(4):
    cur = cur + field(cur, i / 4.0, reflow=False) / 4.0
    traj4.append(cur.copy())
err4_orig = float(np.max(np.abs(traj4[-1] - targets)))

# 1-step reflow Euler (exact!)
e1_ref = euler(probes, 1, reflow=True)
err1_ref = float(np.max(np.abs(e1_ref - targets)))

# Exact curved original paths and straight reflow paths for plotting (5 points each so polyline tweens!)
orig_curves = [[float(exact(p, t, reflow=False)) for t in ts4] for p in probes]
ref_lines = [[float(exact(p, t, reflow=True)) for t in ts4] for p in probes]
e1_orig_lines = [[float((1 - t) * p + t * e1_orig[k]) for t in ts4] for k, p in enumerate(probes)]
e4_orig_lines = [[float(traj4[s][k]) for s in range(5)] for k in range(3)]

OUT = R / 'public' / 'anim' / 'rectified-flow'
dims = {}


def scene_reflow_straight_step():
    sc = Scene(bi('Why a straight path needs only one step',
                  '路径拉直了，一步就能走到'), h=304)

    ax = Axes(sc, 'ax', x=48, y=34, w=206, h=162,
              xlim=(0.0, 1.05), ylim=(-2.4, 3.6),
              xticks=[0, 0.5, 1], yticks=[-2, 0, 2],
              xlabel=bi('time t', '时间 t'), ylabel=bi('position', '位置'), shown=False)

    # Target rings at t = 1: 0.8, 2.0, 3.2
    for k, y_tgt in enumerate(targets):
        sc.circle(f'tgt-{k}', ax.X(1.0), ax.Y(y_tgt), 7.0, fill='none', stroke=TEAL, sw=1.8, o=0)

    # 3 animated trajectory polylines (each has 5 points so they tween smoothly!)
    for k in range(3):
        sc.polyline(f'path-{k}', ax.pts(ts4, e1_orig_lines[k]), color=RED, sw=2.4, o=0)
        sc.circle(f'dot-{k}', ax.X(0.0), ax.Y(probes[k]), 5.0, fill=BLUE, o=0)

    # Right live readout card
    sc.rect('card', 266, 34, 120, 162, fill='#172136', stroke=DIM, sw=1.2, rx=8, o=0)
    sc.text('m-hdr', 326, 58, bi('Original flow', '原始流'), size=13, color=YELLOW, weight=700, o=0)
    sc.text('m-st', 326, 84, bi('Start (t = 0)', '起点 (t = 0)'), size=13, color=GREY, o=0)
    sc.text('e-hdr', 326, 122, bi('Max error', '最大误差'), size=13, color=GREY, weight=700, o=0)
    sc.text('e-val', 326, 148, '—', size=16, color=YELLOW, weight=700, o=0)
    sc.text('v-val', 326, 178, bi('spread = 1.00', '方差 = 1.00'), size=13, color=BLUE, o=0)

    # Bottom takeaway bar
    sc.rect('tbar', 16, 250, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ttxt', 200, 250 + 19 + 5,
            bi('Here, straight paths make one step exact',
               '在这个例子里，路径变直后一步就精确'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 3 probes at t = 0 and targets at t = 1
    s1 = ax.show(1)
    s1.update({'card': {'o': 1}, 'm-hdr': {'o': 1}, 'm-st': {'o': 1},
               'e-hdr': {'o': 1}, 'e-val': {'o': 1}, 'v-val': {'o': 1}})
    for k in range(3):
        s1[f'tgt-{k}'] = {'o': 1}
        s1[f'dot-{k}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('In this small example, three points travel from time 0 to time 1. The rings mark where each should end up.',
                 '在这个小例子里，三个点从时间 0 走到时间 1，圆环标出各自应到的终点。'), s1)

    # Step 2: 1-step Euler on original flow -> ALL collapse to 2.0 (error 1.20, var 0)!
    s2 = {
        'm-hdr': {'text': bi('Original flow', '原始流'), 'fill': YELLOW},
        'm-st': {'text': bi('1 big step', '走 1 大步'), 'fill': YELLOW},
        'e-val': {'text': f'{err1_orig:.2f}', 'fill': YELLOW},
        'v-val': {'text': bi('spread = 0.00', '方差 = 0.00'), 'fill': RED},
    }
    for k in range(3):
        s2[f'path-{k}'] = {'o': 1, 'points': pts_str(ax.pts(ts4, e1_orig_lines[k])), 'stroke': YELLOW}
        s2[f'dot-{k}'] = {'cx': ax.X(1.0), 'cy': ax.Y(e1_orig[k]), 'fill': YELLOW}
    sc.change(bi(f'One big step, keeping the starting speed all the way (Euler’s method): all three land on 2.0. Biggest miss: {err1_orig:.2f}.',
                 f'一大步按出发时的速度走到底（欧拉法）：三个点全落在 2.0，最大偏差 {err1_orig:.2f}。'), s2)

    # Step 3: 4-step Euler on original flow -> curves closer, error drops to 0.36
    s3 = {
        'm-hdr': {'text': bi('Original flow', '原始流'), 'fill': BLUE},
        'm-st': {'text': bi('4 steps', '走 4 步'), 'fill': YELLOW},
        'e-val': {'text': f'{err4_orig:.2f}', 'fill': YELLOW},
        'v-val': {'text': bi('path bends', '路径弯曲'), 'fill': BLUE},
    }
    for k in range(3):
        s3[f'path-{k}'] = {'points': pts_str(ax.pts(ts4, e4_orig_lines[k])), 'stroke': YELLOW}
        s3[f'dot-{k}'] = {'cx': ax.X(1.0), 'cy': ax.Y(traj4[-1][k]), 'fill': YELLOW}
    sc.change(bi(f'Four smaller steps can turn along the way. The biggest miss drops from {err1_orig:.2f} to {err4_orig:.2f}.',
                 f'分 4 小步走，途中可以转向，最大偏差从 {err1_orig:.2f} 降到 {err4_orig:.2f}。'), s3)

    # Step 4: 1-step Euler AFTER reflow -> straight paths hit exact targets (error 0.00)!
    s4 = {
        'm-hdr': {'text': bi('After reflow', 'Reflow 之后'), 'fill': YELLOW},
        'm-st': {'text': bi('1 big step', '走 1 大步'), 'fill': YELLOW},
        'e-val': {'text': f'{err1_ref:.2f}', 'fill': YELLOW},
        'v-val': {'text': bi('spread = 0.36', '方差 = 0.36'), 'fill': TEAL},
    }
    for k in range(3):
        s4[f'path-{k}'] = {'points': pts_str(ax.pts(ts4, ref_lines[k])), 'stroke': YELLOW}
        s4[f'dot-{k}'] = {'cx': ax.X(1.0), 'cy': ax.Y(e1_ref[k]), 'fill': YELLOW}
    sc.change(bi(f'Reflow retrains on where the old flow takes each start. Paths become straight: one step hits all three, miss {err1_ref:.2f}.',
                 f'Reflow 按旧流把每个起点带到的终点重新训练。路径变直：一步命中三个点，偏差 {err1_ref:.2f}。'), s4)

    # Step 5: Takeaway
    s5 = {
        'm-hdr': {'fill': TEAL}, 'm-st': {'fill': WHITE}, 'e-val': {'fill': TEAL},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    }
    for k in range(3):
        s5[f'path-{k}'] = {'stroke': TEAL}
        s5[f'dot-{k}'] = {'fill': TEAL}
    sc.change(bi('In this example, reflow made the paths themselves straight, so extra steps are no longer needed.',
                 '在这个例子里，reflow 把路径本身拉直了，不必再靠增加步数。'), s5)

    return sc


dims['reflow-straight-step'] = scene_reflow_straight_step().write(OUT, 'reflow-straight-step')
print(json.dumps(dims))
