import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('proximal-methods')
F = ns['F']
soft = ns['soft']
objective = ns['objective']
update = ns['update']

# Exercise 2 soft-thresholding examples with threshold = 1
thr_ex = F(1)
ex_in = [F(-2), F(-1, 2), F(0), F(1, 2), F(2)]
ex_out = [soft(v, thr_ex) for v in ex_in]   # [-1, 0, 0, 0, 1]

# Exact proximal-gradient trajectory from (0, 0) for 6 steps
traj = [(F(0), F(0))]
for _ in range(6):
    traj.append(update(traj[-1]))
opt = (F(3, 4), F(0))
opt_val = objective(opt)  # -9/16

OUT = R / 'public' / 'anim' / 'proximal-methods'
dims = {}


def scene_soft_thresholding_prox():
    sc = Scene(bi('Snap small values to zero, shrink larger ones',
                  '阈值内的数直接归零，更大的数向零缩一步'), h=308)
    ax = Axes(sc, 'ax', x=56, y=50, w=312, h=148,
              xlim=(-2.6, 2.6), ylim=(-1.7, 1.7),
              xticks=[-2, -1, 0, 1, 2], yticks=[-1, 0, 1],
              xlabel=bi('input v', '输入 v'), ylabel=bi('after shrink', '收缩后'), shown=False)

    sc.line('ax-x0', ax.X(-2.6), ax.Y(0), ax.X(2.6), ax.Y(0), color=DIM, sw=1.1, o=0)
    sc.line('ax-y0', ax.X(0), ax.Y(-1.7), ax.X(0), ax.Y(1.7), color=DIM, sw=1.1, o=0)

    # Identity reference y = v (clipped to ylim)
    sc.line('id-line', ax.X(-1.6), ax.Y(-1.6), ax.X(1.6), ax.Y(1.6), color=GREY, sw=1.6, dash='5 4', o=0)
    sc.text('l-id', ax.X(0.88), ax.Y(1.42), 'y = v', size=13, color=GREY, anchor='end', o=0)

    # Soft-thresholding piecewise curve with threshold t*lambda = 1
    sc.line('st-neg', ax.X(-2.5), ax.Y(-1.5), ax.X(-1.0), ax.Y(0.0), color=TEAL, sw=2.8, o=0)
    sc.line('st-zero', ax.X(-1.0), ax.Y(0.0), ax.X(1.0), ax.Y(0.0), color=TEAL, sw=3.6, o=0)
    sc.line('st-pos', ax.X(1.0), ax.Y(0.0), ax.X(2.5), ax.Y(1.5), color=TEAL, sw=2.8, o=0)

    # Threshold boundary guides at v = -1 and v = 1
    sc.line('g-l', ax.X(-1), ax.Y(-1.6), ax.X(-1), ax.Y(1.6), color=GREY, sw=1.1, dash='3 3', o=0)
    sc.line('g-r', ax.X(1), ax.Y(-1.6), ax.X(1), ax.Y(1.6), color=GREY, sw=1.1, dash='3 3', o=0)

    # Sample points from Exercise 2: -2 -> -1, -1/2 -> 0, 1/2 -> 0, 2 -> 1
    sc.circle('pt-m2', ax.X(-2), ax.Y(-1), 4.8, fill=TEAL, o=0)
    sc.text('l-m2', ax.X(-2.52), ax.Y(-0.52), '−2→−1', size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.circle('pt-p2', ax.X(2), ax.Y(1), 4.8, fill=TEAL, o=0)
    sc.text('l-p2', ax.X(2), ax.Y(1) - 12, '2→1', size=13, color=TEAL, weight=700, o=0)
    sc.circle('pt-m5', ax.X(-0.5), ax.Y(0), 4.2, fill=TEAL, o=0)
    sc.circle('pt-p5', ax.X(0.5), ax.Y(0), 4.2, fill=TEAL, o=0)
    sc.text('l-dz', ax.X(0.07), ax.Y(-0.38), '|v|≤1→0', size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Bottom bar
    sc.rect('bar', 16, 250, 368, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bar-t', 200, 250 + 17 + 5,
            bi('Inside [−1, 1] → 0; outside → pull toward 0 by 1',
               '落在 [−1, 1] 内归零；落在外面则向零拉近 1'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Identity line y = v and threshold band [-1, 1]
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'ax-y0': {'o': 1},
               'id-line': {'o': 1, 'stroke': YELLOW}, 'l-id': {'o': 1, 'fill': YELLOW},
               'g-l': {'o': 1, 'stroke': YELLOW}, 'g-r': {'o': 1, 'stroke': YELLOW}})
    sc.change(bi('Start with the dashed no-change line y = v and mark the cutoff band from −1 to 1 (cutoff size 1).',
                 '先画出虚线原值线 y = v，再标出宽度为 1 的截断带 [−1, 1]。'), s1)

    # Step 2: Dead zone [-1, 1] maps to exact 0
    sc.change(bi('Every input inside the cutoff band—such as −1/2, 0, and 1/2—snaps flat to exact 0 without rounding away the sharp corner.',
                 '凡是落在截断带里的数（如 −1/2、0、1/2），都会直接落到精确的 0，不用磨平尖角。'), {
        'id-line': {'stroke': GREY}, 'l-id': {'fill': GREY}, 'g-l': {'stroke': GREY}, 'g-r': {'stroke': GREY},
        'st-zero': {'o': 1, 'stroke': YELLOW},
        'pt-m5': {'o': 1, 'fill': YELLOW}, 'pt-p5': {'o': 1, 'fill': YELLOW}, 'l-dz': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Outside [-1, 1], shift toward 0 by 1
    sc.change(bi('Outside the band, values pull toward zero by that cutoff: −2 moves to −1, and 2 moves to 1.',
                 '落在截断带外面的数，则统一向零拉近一格：−2 变成 −1，2 变成 1。'), {
        'st-zero': {'stroke': TEAL}, 'pt-m5': {'fill': TEAL}, 'pt-p5': {'fill': TEAL}, 'l-dz': {'fill': TEAL},
        'st-neg': {'o': 1, 'stroke': YELLOW}, 'st-pos': {'o': 1, 'stroke': YELLOW},
        'pt-m2': {'o': 1, 'fill': YELLOW}, 'l-m2': {'o': 1, 'fill': YELLOW},
        'pt-p2': {'o': 1, 'fill': YELLOW}, 'l-p2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('This "soft-threshold" cleanup solves the absolute-value penalty step cleanly and creates true zeros instead of tiny leftovers.',
                 '这步“软阈值”清理专门处理绝对值惩罚，能干净地给出真正的零，而不是留下微小尾数。'), {
        'st-neg': {'stroke': TEAL}, 'st-pos': {'stroke': TEAL},
        'pt-m2': {'fill': TEAL}, 'l-m2': {'fill': TEAL}, 'pt-p2': {'fill': TEAL}, 'l-p2': {'fill': TEAL},
        'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


def scene_proximal_gradient_sparsity():
    sc = Scene(bi('Two-part updates hit exact y = 0 on step 3',
                  '每步先顺坡再收缩，第 3 步令 y 归零'), h=308)
    ax = Axes(sc, 'ax', x=54, y=50, w=314, h=148,
              xlim=(-0.05, 0.85), ylim=(-0.05, 0.25),
              xticks=[0, 0.25, 0.5, 0.75], yticks=[0, 0.1, 0.2],
              xlabel='x', ylabel='y', shown=False)

    sc.line('ax-x0', ax.X(-0.05), ax.Y(0), ax.X(0.85), ax.Y(0), color=GREY, sw=1.2, o=0)
    sc.line('ax-y0', ax.X(0), ax.Y(-0.05), ax.X(0), ax.Y(0.25), color=DIM, sw=1.1, o=0)

    pts_all = [(ax.X(float(a)), ax.Y(float(b))) for a, b in traj]
    sc.polyline('path03', pts_all[:4], color=BLUE, sw=2.5, o=0)
    sc.polyline('path36', pts_all[3:], color=TEAL, sw=2.8, o=0)

    for k, (px, py) in enumerate(pts_all):
        sc.circle(f'd-{k}', px, py, 4.4, fill=BLUE, o=0)

    sc.circle('p-opt', ax.X(float(opt[0])), ax.Y(float(opt[1])), 5.5, fill='none', stroke=TEAL, sw=2.2, o=0)
    sc.text('l-opt', ax.X(float(opt[0])), ax.Y(float(opt[1])) - 14, '(3/4, 0)', size=13, color=TEAL, weight=700, o=0)

    sc.text('l-0', pts_all[0][0] + 8, pts_all[0][1] + 16, '(0, 0)', size=13, color=YELLOW, weight=700, anchor='start', o=0)
    sc.text('l-1', pts_all[1][0], pts_all[1][1] - 12, '(1/2, 1/6)', size=13, color=YELLOW, weight=700, o=0)
    sc.text('l-2', pts_all[2][0] + 8, pts_all[2][1] - 10, '(11/18, 1/18)', size=13, color=YELLOW, weight=700, anchor='start', o=0)
    sc.text('l-3', pts_all[3][0] - 8, pts_all[3][1] + 18, bi('step 3: y=0', '第 3 步: y=0'), size=13, color=YELLOW, weight=700, anchor='end', o=0)

    # Bottom bar
    sc.rect('bar', 16, 250, 368, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bar-t', 200, 250 + 17 + 5,
            bi(f'Step 1/3, cutoff 1/6 → heads to (3/4, 0), cost {opt_val}',
               f'步长 1/3、截断 1/6 → 逼近 (3/4, 0)，目标值 {opt_val}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Start at (0, 0) and first proximal-gradient step -> (1/2, 1/6)
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'ax-y0': {'o': 1},
               'd-0': {'o': 1, 'fill': YELLOW}, 'l-0': {'o': 1, 'fill': YELLOW},
               'd-1': {'o': 1, 'fill': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
               'p-opt': {'o': 1}, 'l-opt': {'o': 1}})
    sc.change(bi('Each update takes a smooth downhill step (size 1/3), then shrinks toward zero by 1/6. From the origin, update one lands at (1/2, 1/6).',
                 '每次先按步长 1/3 顺坡走，再按 1/6 向零收缩：从原点出发，第一步走到 (1/2, 1/6)。'), s1)

    # Step 2: Step 2 shrinks y to 1/18
    sc.change(bi('The second update reaches (11/18, 1/18): x moves closer to 3/4 while the shrink step pulls y down toward 0.',
                 '第二步落到 (11/18, 1/18)：x 继续靠近 3/4，收缩步骤则把 y 进一步拉向 0。'), {
        'd-0': {'fill': BLUE}, 'l-0': {'fill': GREY},
        'd-1': {'fill': BLUE}, 'l-1': {'fill': BLUE},
        'd-2': {'o': 1, 'fill': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Step 3 snaps y to exact 0 at (37/54, 0)
    sc.change(bi('On the third update, y falls inside the 1/6 cutoff band and snaps to exact 0 at (37/54, 0)—no floating-point rounding needed.',
                 '到第三步时，y 落进 1/6 的截断带内，在 (37/54, 0) 处直接归为精确的 0。'), {
        'd-2': {'fill': BLUE}, 'l-2': {'fill': GREY},
        'path03': {'o': 1}, 'd-3': {'o': 1, 'fill': YELLOW}, 'l-3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Steps 4-6 slide along y=0 toward exact optimum (3/4, 0)
    sc.change(bi(f'Later updates stay right on y = 0 and slide along the axis toward the true minimum (3/4, 0), where the cost is {opt_val}.',
                 f'后续几步一直贴着 y = 0 往前滑，逼近真正的最优点 (3/4, 0)（最优点处目标值为 {opt_val}）。'), {
        'd-3': {'fill': TEAL}, 'l-3': {'fill': TEAL},
        'path36': {'o': 1}, 'd-4': {'o': 1, 'fill': TEAL}, 'd-5': {'o': 1, 'fill': TEAL}, 'd-6': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


for name, fn in [('soft-thresholding-prox', scene_soft_thresholding_prox),
                 ('proximal-gradient-sparsity', scene_proximal_gradient_sparsity)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
