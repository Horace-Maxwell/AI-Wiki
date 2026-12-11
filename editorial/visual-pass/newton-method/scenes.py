import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('newton-method')
loss = ns['loss']
damped_newton = ns['damped_newton']
start = ns['start']           # -4.0
full_step = ns['full_step']   # 49.598...
x_final, rows = damped_newton(start)

p_n = full_step - start       # 53.598...
f_start = loss(start)         # 3.0183...
g_start = math.exp(start) - 1.0
h_start = math.exp(start)     # ~0.0183
t0 = rows[0]['step']          # 0.0625 = 1/16
x1 = rows[0]['next_x']        # -0.6501...
n_iters = len(rows)           # 6

OUT = R / 'public' / 'anim' / 'newton-method'
dims = {}


def scene_flat_curvature_overshoot():
    sc = Scene(bi('Tiny curvature predicts a giant jump', '极小曲率会算出离谱的巨大步长'), h=308)
    ax = Axes(sc, 'ax', x=52, y=50, w=316, h=148,
              xlim=(-4.6, 2.6), ylim=(-0.6, 6.4),
              xticks=[-4, -2, 0, 2], yticks=[0, 2, 4, 6],
              xlabel='x', ylabel='f(x)', shown=False)

    sc.line('ax-x0', ax.X(-4.6), ax.Y(0), ax.X(2.6), ax.Y(0), color=DIM, sw=1.1, o=0)

    xs = [-4.5 + i * 6.8 / 68 for i in range(69)]
    sc.polyline('curve', ax.pts(xs, [min(6.3, loss(x)) for x in xs]), color=BLUE, sw=2.6, o=0)

    # Local quadratic model at x = -4
    q_vals = [f_start + g_start * (x - start) + 0.5 * h_start * (x - start) ** 2 for x in xs]
    keep = [i for i, q in enumerate(q_vals) if q >= -0.6]   # clip the model at the bottom of the plot
    sc.polyline('quad', ax.pts([xs[i] for i in keep], [q_vals[i] for i in keep]), color=YELLOW, sw=2.2, dash='6 3', o=0)

    # Start x = -4 and true minimum x = 0
    sc.circle('p-start', ax.X(start), ax.Y(f_start), 5.0, fill=YELLOW, o=0)
    sc.text('l-start', ax.X(start) + 6, ax.Y(f_start) - 10, f'x={start:g}', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    sc.circle('p-min', ax.X(0), ax.Y(0), 4.8, fill=TEAL, o=0)
    sc.text('l-min', ax.X(0), ax.Y(0.95), bi('min x=0', '最小点 x=0'), size=13, color=TEAL, weight=700, o=0)

    # Arrow shooting right toward x = 49.6 (off-scale)
    sc.arrow('a-jump', ax.X(start), ax.Y(f_start), ax.X(2.35), ax.Y(f_start), color=RED, sw=2.4, dash='5 3', o=0)
    sc.text('l-jump', ax.X(1.2), ax.Y(f_start) - 10, f'→ {full_step:.1f}', size=13, color=RED, weight=700, o=0)

    # Bottom bar
    sc.rect('bar', 20, 250, 360, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bar-t', 200, 250 + 17 + 5,
            bi(f'At x={start:g}: p_N ≈ {p_n:.1f} → lands near {full_step:.1f}',
               f'在 x={start:g}：p_N ≈ {p_n:.1f}，一步跳向 {full_step:.1f}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Plot f(x) = e^x - x - 1 and true min at 0
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'curve': {'o': 1}, 'p-min': {'o': 1}, 'l-min': {'o': 1},
               'p-start': {'o': 1}, 'l-start': {'o': 1}})
    sc.change(bi(f'Plot f(x) = eˣ − x − 1 (minimum at 0) and start far left at x = {start:g}, where the curve is nearly straight.',
                 f'画出 f(x) = eˣ − x − 1（最小点在 0），从左侧几乎笔直的 x = {start:g} 出发。'), s1)

    # Step 2: Fit local quadratic model
    sc.change(bi(f'Because f″({start:g}) = e⁻⁴ ≈ {h_start:.3f} is tiny, the local quadratic bowl is almost flat.',
                 f'由于 f″({start:g}) = e⁻⁴ ≈ {h_start:.3f} 极小，该点的局部二次碗几乎是一条直线。'), {
        'p-start': {'fill': BLUE}, 'l-start': {'fill': BLUE},
        'quad': {'o': 1},
    })

    # Step 3: Unit Newton step shoots to 49.6
    sc.change(bi(f'Jumping to that flat bowl’s bottom proposes p_N ≈ {p_n:.1f}, landing near {full_step:.1f} where eˣ explodes.',
                 f'直接跳到这个扁平碗的碗底会提议 p_N ≈ {p_n:.1f}，落到 {full_step:.1f} 附近，那里的 eˣ 极其庞大。'), {
        'quad': {'stroke': GREY},
        'a-jump': {'o': 1}, 'l-jump': {'o': 1},
    })

    # Step 4: Takeaway
    sc.change(bi('Local curvature only describes a small neighborhood—backtracking checks the real objective before accepting a step.',
                 '局部曲率只在近处可信，回溯会在接受步长前先检查真实目标值。'), {
        'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


def scene_backtracking_convergence():
    sc = Scene(bi('Backtracking tames step 1', '回溯压住第 1 步，随后快速收敛'), h=308)
    ax = Axes(sc, 'ax', x=52, y=50, w=316, h=148,
              xlim=(0, 6.2), ylim=(-4.4, 0.8),
              xticks=[0, 1, 2, 3, 4, 5, 6], yticks=[-4, -2, 0],
              xlabel=bi('iteration k', '迭代步 k'), ylabel='x_k', shown=False)

    sc.line('ax-x0', ax.X(0), ax.Y(0), ax.X(6.2), ax.Y(0), color=TEAL, sw=1.2, dash='4 3', o=0)

    ks = list(range(len(rows) + 1))
    xs_path = [start] + [r['next_x'] for r in rows]

    sc.polyline('path', ax.pts(ks, xs_path), color=BLUE, sw=2.6, o=0)
    dot_ids = []
    for k, xv in zip(ks, xs_path):
        did = f'd-{k}'
        sc.circle(did, ax.X(k), ax.Y(xv), 4.5, fill=BLUE, o=0)
        dot_ids.append(did)

    sc.text('l-x0', 62, ax.Y(start) + 4, f'x₀={start:g}', size=13, color=YELLOW, weight=700, anchor='start', o=0)
    sc.text('l-t1', ax.X(1.35), ax.Y(-1.85), f't=1/16 → x₁={x1:.2f}', size=13, color=YELLOW, weight=700, anchor='start', o=0)
    sc.text('l-xf', ax.X(5.85), ax.Y(0.45), f'x₆={x_final:.1e}', size=13, color=TEAL, weight=700, anchor='end', o=0)

    # Bottom bar
    sc.rect('bar', 20, 250, 360, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bar-t', 200, 250 + 17 + 5,
            bi(f'Step 1: t=1/16 ({t0:g}); steps 2–{n_iters}: full t=1',
               f'第 1 步用 t=1/16（{t0:g}），第 2–{n_iters} 步恢复 t=1'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Start at x0 = -4
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'd-0': {'o': 1, 'fill': YELLOW}, 'l-x0': {'o': 1}})
    sc.change(bi(f'Start at x₀ = {start:g}: the full step t = 1 raises loss, so backtracking halves t until the sufficient-decrease test holds.',
                 f'从 x₀ = {start:g} 出发：完整步 t = 1 会让损失上升，回溯不断将 t 减半直到满足充分下降条件。'), s1)

    # Step 2: Accept t = 1/16 -> x1 = -0.65
    sc.change(bi(f'The first accepted fraction is t = 1/16 ({t0:g}), landing safely at x₁ = {x1:.2f}.',
                 f'首次接受的步长比例是 t = 1/16（{t0:g}），稳妥落到 x₁ = {x1:.2f}。'), {
        'd-0': {'fill': BLUE}, 'l-x0': {'fill': BLUE},
        'd-1': {'o': 1, 'fill': YELLOW}, 'l-t1': {'o': 1},
    })

    # Step 3: Remaining steps take full t = 1 and converge in 6 steps
    s3 = {'path': {'o': 1}, 'd-1': {'fill': BLUE}, 'l-t1': {'fill': GREY}, 'l-xf': {'o': 1}}
    for k in range(2, n_iters + 1):
        s3[f'd-{k}'] = {'o': 1, 'fill': TEAL if k == n_iters else YELLOW}
    sc.change(bi(f'Near the minimum, every remaining step takes full t = 1 and hits |f′| ≤ 1e−10 in {n_iters} iterations.',
                 f'进入最小点附近后，后续每步都直接采用完整步 t = 1，仅 {n_iters} 步就达到 |f′| ≤ 1e−10。'), s3)

    # Step 4: Takeaway
    s4 = {'bar': {'o': 1}, 'bar-t': {'o': 1}}
    for k in range(2, n_iters):
        s4[f'd-{k}'] = {'fill': BLUE}
    sc.change(bi(f'In this run, damping cut step 1 to t = 1/{round(1/t0)}; full steps then took over near the minimum.',
                 f'在这次运行中，阻尼把第 1 步缩到 t = 1/{round(1/t0)}；靠近最小点后，完整步接管。'), s4)

    return sc


for name, fn in [('flat-curvature-overshoot', scene_flat_curvature_overshoot),
                 ('backtracking-convergence', scene_backtracking_convergence)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
