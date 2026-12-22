import json, sys
import numpy as np

sys.path.insert(0, __file__.rsplit('/editorial/', 1)[0] + '/scripts')
from animkit import *

ns = article_ns('gan-training')
traj_sim = ns['trajectory']('simultaneous', steps=100, rate=0.1)
traj_dmp = ns['trajectory']('damped', steps=100, rate=0.1, damping=1.0)

r_sim = [float(np.linalg.norm(traj_sim[k])) for k in (0, 20, 60, 100)]
r_dmp = [float(np.linalg.norm(traj_dmp[k])) for k in (0, 20, 60, 100)]

OUT = Path(__file__).resolve().parents[3] / 'public' / 'anim' / 'gan-training'
dims = {}


def scene_bilinear_damping():
    sc = Scene(bi('Why two players can circle away from balance',
                  '两个对手为何越转越偏离平衡点'), h=290)

    # Top banner
    sc.rect('hdr', 18, 10, 364, 28, fill='#172136', stroke=DIM, sw=1.2, rx=6, o=0)
    sc.text('htxt', 200, 29, bi('step 0: both start at (1, 0), distance 1.00',
                                '第 0 步：两者均从 (1, 0) 出发，距离 1.00'),
            size=13, fill=YELLOW, weight=700, o=0)

    # Equal-aspect phase plane on left (x=34..204, y=46..216 -> tick labels at ~232, clear of tbar at 250)
    ax = Axes(sc, 'ax', x=34, y=46, w=170, h=170,
              xlim=(-1.8, 1.8), ylim=(-1.8, 1.8),
              xticks=[-1, 0, 1], yticks=[-1, 0, 1],
              equal=True, shown=False)

    # Origin axes & equilibrium dot
    sc.line('ox', ax.X(-1.8), ax.Y(0), ax.X(1.8), ax.Y(0), stroke=DIM, width=1.1, dash='2 2', o=0)
    sc.line('oy', ax.X(0), ax.Y(-1.8), ax.X(0), ax.Y(1.8), stroke=DIM, width=1.1, dash='2 2', o=0)
    sc.circle('eq', ax.X(0), ax.Y(0), 3.8, fill=WHITE, o=0)

    # Full trajectories (faint guides revealed as dots travel)
    sc.polyline('tr-sim', ax.pts(traj_sim[:, 0], traj_sim[:, 1]), color=RED, sw=1.8, o=0)
    sc.polyline('tr-dmp', ax.pts(traj_dmp[:, 0], traj_dmp[:, 1]), color=TEAL, sw=2.0, o=0)

    # Moving dots
    sc.circle('p-sim', ax.X(1.0), ax.Y(0.0), 5.5, fill=RED, o=0)
    sc.circle('p-dmp', ax.X(1.0), ax.Y(0.0), 5.5, fill=TEAL, o=0)

    # Right summary card (x=226..384)
    sc.rect('card', 226, 46, 158, 174, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('c-step', 305, 72, bi('step 0', '第 0 步'), size=14, fill=YELLOW, weight=700, o=0)
    sc.text('c-sh', 305, 100, bi('both at once', '同时更新'), size=13, fill=RED, weight=700, o=0)
    sc.text('c-sr', 305, 122, bi(f'away {r_sim[0]:.2f}', f'距离 {r_sim[0]:.2f}'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('c-dh', 305, 156, bi('with a penalty', '加惩罚'), size=13, fill=TEAL, weight=700, o=0)
    sc.text('c-dr', 305, 178, bi(f'away {r_dmp[0]:.2f}', f'距离 {r_dmp[0]:.2f}'), size=13, fill=WHITE, weight=700, o=0)
    sc.text('c-eq', 305, 206, bi('white dot: balance', '白点 = 平衡点'), size=13, fill=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('tbar', 18, 250, 364, 28, fill='#172136', stroke=TEAL, sw=1.2, rx=6, o=0)
    sc.text('ttxt', 200, 269, bi('Plain: spirals out. Penalty: settles toward (0, 0)',
                                 '不加惩罚向外转圈；加惩罚收向原点'),
            size=13, fill=TEAL, weight=700, o=0)

    def move_step(idx, k):
        ps, pd = traj_sim[k], traj_dmp[k]
        return {
            'htxt': {'text': bi(f'step {k}: both at once {r_sim[idx]:.2f}, penalty {r_dmp[idx]:.2f}',
                                f'第 {k} 步：同时 {r_sim[idx]:.2f} 对比 加惩罚 {r_dmp[idx]:.2f}'), 'fill': YELLOW},
            'p-sim': {'cx': ax.X(ps[0]), 'cy': ax.Y(ps[1]), 'fill': RED},
            'p-dmp': {'cx': ax.X(pd[0]), 'cy': ax.Y(pd[1]), 'fill': TEAL},
            'c-step': {'text': bi(f'step {k}', f'第 {k} 步'), 'fill': YELLOW},
            'c-sr': {'text': bi(f'away {r_sim[idx]:.2f}', f'距离 {r_sim[idx]:.2f}'), 'fill': YELLOW},
            'c-dr': {'text': bi(f'away {r_dmp[idx]:.2f}', f'距离 {r_dmp[idx]:.2f}'), 'fill': YELLOW},
        }

    # Step 1: Step 0 at (1, 0)
    s1 = ax.show(1)
    s1.update({'hdr': {'o': 1, 'stroke': YELLOW}, 'htxt': {'o': 1},
               'ox': {'o': 1}, 'oy': {'o': 1}, 'eq': {'o': 1},
               'p-sim': {'o': 1, 'fill': YELLOW}, 'p-dmp': {'o': 1, 'fill': YELLOW},
               'card': {'o': 1, 'stroke': YELLOW},
               'c-step': {'o': 1}, 'c-sh': {'o': 1}, 'c-sr': {'o': 1},
               'c-dh': {'o': 1}, 'c-dr': {'o': 1}, 'c-eq': {'o': 1}})
    sc.change(bi('Two players each set one number: one wants their product small, the other large. The white dot is the balance point. Both runs start 1 away.',
                 '两个玩家各控制一个数：一个想让乘积变小，另一个想让它变大。白点是平衡点。两种做法都从距离 1 处出发。'), s1)

    # Step 2: Step 20 -> simultaneous drifts out to 1.10, damped shrinks to 0.37
    ch2 = move_step(1, 20)
    ch2.update({'tr-sim': {'o': 0.55}, 'tr-dmp': {'o': 0.55}})
    sc.change(bi(f'After 20 steps, moving both at once has drifted out to {r_sim[1]:.2f}. Adding a penalty on one number has pulled in to {r_dmp[1]:.2f}.',
                 f'走 20 步后，两边同时更新的那条外漂到 {r_sim[1]:.2f}；给其中一个数加惩罚的那条收近到 {r_dmp[1]:.2f}。'), ch2)

    # Step 3: Step 60 -> simultaneous 1.35, damped 0.05
    ch3 = move_step(2, 60)
    sc.change(bi(f'By step 60 the plain run has spiralled out to {r_sim[2]:.2f}, while the run with the penalty is down to {r_dmp[2]:.2f}.',
                 f'到第 60 步，不加惩罚的一路转圈外扩到 {r_sim[2]:.2f}，加惩罚的降到 {r_dmp[2]:.2f}。'), ch3)

    # Step 4: Step 100 -> simultaneous 1.64 (diverges ✗), damped 0.01 (converges ✓)
    ch4 = move_step(3, 100)
    ch4.update({'tr-sim': {'o': 1.0}, 'tr-dmp': {'o': 1.0},
                'c-sr': {'text': bi(f'away {r_sim[3]:.2f} ✗', f'距离 {r_sim[3]:.2f} ✗'), 'fill': YELLOW},
                'c-dr': {'text': bi(f'away {r_dmp[3]:.2f} ✓', f'距离 {r_dmp[3]:.2f} ✓'), 'fill': YELLOW}})
    sc.change(bi(f'At step 100 the plain run is {r_sim[3]:.2f} away and still moving out; the penalised run is only {r_dmp[3]:.2f} from balance.',
                 f'到第 100 步，不加惩罚的距离为 {r_sim[3]:.2f}，还在向外；加惩罚的离平衡点只有 {r_dmp[3]:.2f}。'), ch4)

    # Step 5: Takeaway
    sc.change(bi('In this small game, each player making a correct move can still circle outward. A penalty on one number can pull both back to balance.',
                 '在这个小游戏里，双方每步都走对，仍可能越转越远。给其中一个数加惩罚，可以把两者拉回平衡点。'), {
        'hdr': {'stroke': TEAL}, 'htxt': {'fill': WHITE},
        'card': {'stroke': TEAL}, 'c-step': {'fill': WHITE},
        'p-sim': {'fill': RED}, 'p-dmp': {'fill': TEAL},
        'c-sr': {'fill': RED}, 'c-dr': {'fill': TEAL},
        'tbar': {'o': 1}, 'ttxt': {'o': 1},
    })

    return sc


dims['bilinear-damping'] = scene_bilinear_damping().write(OUT, 'bilinear-damping')
print(json.dumps(dims))
