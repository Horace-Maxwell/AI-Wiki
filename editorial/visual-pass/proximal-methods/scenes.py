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
    sc = Scene(bi('Soft thresholding snaps small values to 0', '软阈值把阈值内的数精确归零'), h=308)
    ax = Axes(sc, 'ax', x=56, y=50, w=312, h=148,
              xlim=(-2.6, 2.6), ylim=(-1.7, 1.7),
              xticks=[-2, -1, 0, 1, 2], yticks=[-1, 0, 1],
              xlabel='v', ylabel='S₁(v)', shown=False)

    sc.line('ax-x0', ax.X(-2.6), ax.Y(0), ax.X(2.6), ax.Y(0), color=DIM, sw=1.1, o=0)
    sc.line('ax-y0', ax.X(0), ax.Y(-1.7), ax.X(0), ax.Y(1.7), color=DIM, sw=1.1, o=0)

    # Identity reference y = v (clipped to ylim)
    sc.line('id-line', ax.X(-1.6), ax.Y(-1.6), ax.X(1.6), ax.Y(1.6), color=GREY, sw=1.6, dash='5 4', o=0)
    sc.text('l-id', ax.X(0.88), ax.Y(1.42), 'y = v', size=13, color=GREY, anchor='end', o=0)

    # Soft-thresholding piecewise curve with threshold t*lambda = 1
    sc.line('st-neg', ax.X(-2.5), ax.Y(-1.5), ax.X(-1.0), ax.Y(0.0), color=TEAL, sw=2.8, o=0)
    sc.line('st-zero', ax.X(-1.0), ax.Y(0.0), ax.X(1.0), ax.Y(0.0), color=YELLOW, sw=3.6, o=0)
    sc.line('st-pos', ax.X(1.0), ax.Y(0.0), ax.X(2.5), ax.Y(1.5), color=TEAL, sw=2.8, o=0)

    # Threshold boundary guides at v = -1 and v = 1
    sc.line('g-l', ax.X(-1), ax.Y(-1.6), ax.X(-1), ax.Y(1.6), color=GREY, sw=1.1, dash='3 3', o=0)
    sc.line('g-r', ax.X(1), ax.Y(-1.6), ax.X(1), ax.Y(1.6), color=GREY, sw=1.1, dash='3 3', o=0)

    # Sample points from Exercise 2: -2 -> -1, -1/2 -> 0, 1/2 -> 0, 2 -> 1
    sc.circle('pt-m2', ax.X(-2), ax.Y(-1), 4.8, fill=YELLOW, o=0)
    sc.text('l-m2', ax.X(-2.52), ax.Y(-0.52), '−2→−1', size=13, color=YELLOW, weight=700, anchor='start', o=0)
    sc.circle('pt-p2', ax.X(2), ax.Y(1), 4.8, fill=YELLOW, o=0)
    sc.text('l-p2', ax.X(2), ax.Y(1) - 12, '2→1', size=13, color=YELLOW, weight=700, o=0)
    sc.circle('pt-m5', ax.X(-0.5), ax.Y(0), 4.2, fill=YELLOW, o=0)
    sc.circle('pt-p5', ax.X(0.5), ax.Y(0), 4.2, fill=YELLOW, o=0)
    sc.text('l-dz', ax.X(0.07), ax.Y(-0.38), '|v|≤1→0', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Bottom bar
    sc.rect('bar', 20, 250, 360, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bar-t', 200, 250 + 17 + 5,
            bi('S_{tλ}(v) = sign(v)·max(|v| − tλ, 0)',
               'S_{tλ}(v) = sign(v)·max(|v| − tλ, 0)'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Identity line y = v and threshold band [-1, 1]
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'ax-y0': {'o': 1},
               'id-line': {'o': 1, 'stroke': YELLOW}, 'l-id': {'o': 1, 'fill': YELLOW},
               'g-l': {'o': 1, 'stroke': YELLOW}, 'g-r': {'o': 1, 'stroke': YELLOW}})
    sc.change(bi('Start with the identity y = v (dashed) and mark the threshold band [−1, 1] for tλ = 1.',
                 '先画出恒等线 y = v（虚线），标出阈值 tλ = 1 对应的区间 [−1, 1]。'), s1)

    # Step 2: Dead zone [-1, 1] maps to exact 0
    sc.change(bi('Any v inside [−1, 1]—including −1/2, 0, and 1/2—snaps to exact 0 without rounding the corner.',
                 '落在 [−1, 1] 内的任意 v（如 −1/2、0、1/2）都精确归零，无需磨圆零点尖角。'), {
        'id-line': {'stroke': GREY}, 'l-id': {'fill': GREY}, 'g-l': {'stroke': GREY}, 'g-r': {'stroke': GREY},
        'st-zero': {'o': 1}, 'pt-m5': {'o': 1}, 'pt-p5': {'o': 1}, 'l-dz': {'o': 1},
    })

    # Step 3: Outside [-1, 1], shift toward 0 by 1
    sc.change(bi('Outside the band, values shrink toward 0 by tλ = 1: −2 becomes −1 and 2 becomes 1.',
                 '阈值之外的数向零收缩 tλ = 1：−2 变为 −1，2 变为 1。'), {
        'st-zero': {'stroke': TEAL}, 'pt-m5': {'fill': TEAL}, 'pt-p5': {'fill': TEAL}, 'l-dz': {'fill': TEAL},
        'st-neg': {'o': 1, 'stroke': YELLOW}, 'st-pos': {'o': 1, 'stroke': YELLOW},
        'pt-m2': {'o': 1}, 'l-m2': {'o': 1}, 'pt-p2': {'o': 1}, 'l-p2': {'o': 1},
    })

    # Step 4: Takeaway
    sc.change(bi('Soft thresholding is the exact proximal operator of tλ|z|—preserving exact zeros cleanly.',
                 '软阈值正是 tλ|z| 的精确近端算子，能干净地产生并保留精确零。'), {
        'st-neg': {'stroke': TEAL}, 'st-pos': {'stroke': TEAL},
        'pt-m2': {'fill': TEAL}, 'l-m2': {'fill': TEAL}, 'pt-p2': {'fill': TEAL}, 'l-p2': {'fill': TEAL},
        'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


def scene_proximal_gradient_sparsity():
    sc = Scene(bi('Proximal gradient hits y = 0 at step 3', '近端梯度在第 3 步令 y 精确归零'), h=308)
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
    sc.rect('bar', 20, 250, 360, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bar-t', 200, 250 + 17 + 5,
            bi(f't=1/3, tλ=1/6 → approaches (3/4, 0), F={opt_val}',
               f't=1/3、tλ=1/6 → 逼近 (3/4, 0)，F={opt_val}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Start at (0, 0) and first proximal-gradient step -> (1/2, 1/6)
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'ax-y0': {'o': 1},
               'd-0': {'o': 1, 'fill': YELLOW}, 'l-0': {'o': 1},
               'd-1': {'o': 1, 'fill': YELLOW}, 'l-1': {'o': 1},
               'p-opt': {'o': 1}, 'l-opt': {'o': 1}})
    sc.change(bi('With step t = 1/3 and threshold tλ = 1/6, step 1 moves from (0, 0) to (1/2, 1/6).',
                 '取步长 t = 1/3、阈值 tλ = 1/6，第 1 步从 (0, 0) 走到 (1/2, 1/6)。'), s1)

    # Step 2: Step 2 shrinks y to 1/18
    sc.change(bi('Step 2 lands at (11/18, 1/18): x grows toward 3/4 while soft thresholding pulls y closer to 0.',
                 '第 2 步落到 (11/18, 1/18)：x 继续靠近 3/4，软阈值把 y 进一步拉向 0。'), {
        'd-0': {'fill': BLUE}, 'l-0': {'fill': GREY},
        'd-1': {'fill': BLUE}, 'l-1': {'fill': BLUE},
        'd-2': {'o': 1, 'fill': YELLOW}, 'l-2': {'o': 1},
    })

    # Step 3: Step 3 snaps y to exact 0 at (37/54, 0)
    sc.change(bi('On step 3, the gradient proposal for y falls inside [−1/6, 1/6] and snaps to exact 0 at (37/54, 0).',
                 '第 3 步时，y 的梯度候选落入 [−1/6, 1/6] 内，软阈值令其精确归零，到达 (37/54, 0)。'), {
        'd-2': {'fill': BLUE}, 'l-2': {'fill': GREY},
        'path03': {'o': 1}, 'd-3': {'o': 1, 'fill': YELLOW}, 'l-3': {'o': 1},
    })

    # Step 4: Steps 4-6 slide along y=0 toward exact optimum (3/4, 0)
    sc.change(bi(f'Steps 4–6 slide along y = 0 toward the exact sparse optimum (3/4, 0) with F = {opt_val}.',
                 f'第 4–6 步始终保持 y = 0，沿横轴逼近精确稀疏最优解 (3/4, 0)（F = {opt_val}）。'), {
        'd-3': {'fill': TEAL}, 'l-3': {'fill': TEAL},
        'path36': {'o': 1}, 'd-4': {'o': 1, 'fill': TEAL}, 'd-5': {'o': 1, 'fill': TEAL}, 'd-6': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


for name, fn in [('soft-thresholding-prox', scene_soft_thresholding_prox),
                 ('proximal-gradient-sparsity', scene_proximal_gradient_sparsity)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
