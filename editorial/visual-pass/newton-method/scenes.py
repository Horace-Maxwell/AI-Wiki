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
ORANGE = '#ffa657'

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
    sc = Scene(bi('Nearly flat curve triggers a huge jump',
                  '近乎平坦的曲线会算出离谱大跳步'), h=308)
    ax = Axes(sc, 'ax', x=52, y=50, w=316, h=148,
              xlim=(-4.6, 2.6), ylim=(-0.6, 6.4),
              xticks=[-4, -2, 0, 2], yticks=[0, 2, 4, 6],
              xlabel='x', ylabel='f(x)', shown=False)

    sc.line('ax-x0', ax.X(-4.6), ax.Y(0), ax.X(2.6), ax.Y(0), color=DIM, sw=1.1, o=0)

    xs = [-4.5 + i * 6.8 / 68 for i in range(69)]
    sc.polyline('curve', ax.pts(xs, [min(6.3, loss(x)) for x in xs]), color=BLUE, sw=2.6, o=0)

    q_vals = [f_start + g_start * (x - start) + 0.5 * h_start * (x - start) ** 2 for x in xs]
    keep = [i for i, q in enumerate(q_vals) if q >= -0.6]
    sc.polyline('quad', ax.pts([xs[i] for i in keep], [q_vals[i] for i in keep]), color=GREY, sw=2.2, dash='6 3', o=0)

    sc.circle('p-start', ax.X(start), ax.Y(f_start), 5.0, fill=BLUE, stroke=BLUE, sw=1.4, o=0)
    sc.text('l-start', ax.X(start) + 6, ax.Y(f_start) - 10, f'x = {start:g}',
            size=13, color=BLUE, weight=700, anchor='start', o=0)

    sc.circle('p-min', ax.X(0), ax.Y(0), 4.8, fill=TEAL, o=0)
    sc.text('l-min', ax.X(0), ax.Y(0.95), bi('min at 0', '最低点 0'), size=13, color=TEAL, weight=700, o=0)

    sc.arrow('a-jump', ax.X(start), ax.Y(f_start), ax.X(2.35), ax.Y(f_start), color=ORANGE, sw=2.4, dash='5 3', o=0)
    sc.text('l-jump', ax.X(-0.2), ax.Y(f_start) - 10, bi(f'jump → {full_step:.1f}', f'直冲 → {full_step:.1f}'),
            size=13, color=ORANGE, weight=700, o=0)

    sc.rect('bar', 16, 248, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bar-t', 200, 248 + 18 + 5,
            bi(f'At x = {start:g}: full jump +{p_n:.1f} → lands at {full_step:.1f}',
               f'在 x = {start:g}：全步向右跳 +{p_n:.1f} → 落到 {full_step:.1f}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Plot f(x) = e^x - x - 1 and start at x = -4
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'curve': {'o': 1}, 'p-min': {'o': 1}, 'l-min': {'o': 1},
               'p-start': {'o': 1, 'fill': YELLOW, 'stroke': YELLOW},
               'l-start': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'On test curve f(x) = eˣ − x − 1 (lowest point at 0), start at x = {start:g} on the left, where the curve bends very little.',
                 f'在测试曲线 f(x) = eˣ − x − 1（最低点在 0）上，从左侧几乎不弯曲的 x = {start:g} 出发。'), s1)

    # Step 2: Fit local quadratic parabola
    sc.change(bi(f'Newton’s method fits a local parabola using slope and bend; because bend e⁻⁴ ≈ {h_start:.3f} at x = {start:g} is tiny, that bowl is almost flat.',
                 f'牛顿法用当前斜率与弯曲度拟合局部抛物线碗；因 x = {start:g} 处弯曲度 e⁻⁴ ≈ {h_start:.3f} 极小，这个碗几乎扁平。'), {
        'p-start': {'fill': BLUE, 'stroke': BLUE}, 'l-start': {'fill': BLUE},
        'quad': {'o': 1, 'stroke': YELLOW},
    })

    # Step 3: Unit Newton step shoots to 49.6
    sc.change(bi(f'Jumping straight to that flat bowl’s bottom leaps +{p_n:.1f} units right to {full_step:.1f}, far into the steep wall where eˣ explodes.',
                 f'直接跳向这个扁平碗的碗底会向右猛跨 +{p_n:.1f} 到 {full_step:.1f}，一头撞进右侧 eˣ 暴涨的陡壁。'), {
        'quad': {'stroke': GREY},
        'p-start': {'stroke': YELLOW},
        'a-jump': {'o': 1}, 'l-jump': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway & scope
    sc.change(bi('In this single-variable example, local bend only holds nearby, so backtracking tests whether the real loss drops before taking the step.',
                 '在这个单变量例子里，局部弯曲度只在近处可信；回溯线搜索会在迈步前先检查真实损失有没有下降。'), {
        'p-start': {'stroke': BLUE}, 'l-jump': {'fill': ORANGE},
        'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


def scene_backtracking_convergence():
    sc = Scene(bi('Halving step 1, then fast full steps',
                  '回溯缩减首步后恢复全步快速收敛'), h=308)
    ax = Axes(sc, 'ax', x=52, y=50, w=316, h=148,
              xlim=(0, 6.2), ylim=(-4.4, 0.8),
              xticks=[0, 1, 2, 3, 4, 5, 6], yticks=[-4, -2, 0],
              xlabel=bi('step k', '步数 k'), ylabel='xₖ', shown=False)

    sc.line('ax-x0', ax.X(0), ax.Y(0), ax.X(6.2), ax.Y(0), color=TEAL, sw=1.2, dash='4 3', o=0)

    ks = list(range(len(rows) + 1))
    xs_path = [start] + [r['next_x'] for r in rows]

    sc.polyline('path', ax.pts(ks, xs_path), color=BLUE, sw=2.6, o=0)
    for k, xv in zip(ks, xs_path):
        sc.circle(f'd-{k}', ax.X(k), ax.Y(xv), 4.5, fill=BLUE, o=0)

    sc.text('l-x0', 62, ax.Y(start) + 4, f'x₀ = {start:g}', size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.text('l-t1', ax.X(1.35), ax.Y(-1.85), bi(f'step 1/16 → x₁ = {x1:.2f}', f'步长 1/16 → x₁ = {x1:.2f}'),
            size=13, color=GREY, weight=700, anchor='start', o=0)
    sc.text('l-xf', ax.X(5.85), ax.Y(0.45), f'x₆ = {x_final:.1e}', size=13, color=TEAL, weight=700, anchor='end', o=0)

    sc.rect('bar', 16, 248, 368, 36, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bar-t', 200, 248 + 18 + 5,
            bi(f'Step 1: 1/16 ({t0:g}); steps 2–{n_iters}: full size 1',
               f'第 1 步缩为 1/16（{t0:g}），第 2–{n_iters} 步均取完整步 1'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Start at x0 = -4
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'd-0': {'o': 1, 'fill': YELLOW}, 'l-x0': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'Starting at x₀ = {start:g}, a full step (size 1) makes the real loss shoot up, so backtracking repeatedly cuts the step size in half.',
                 f'从 x₀ = {start:g} 出发，迈出完整步（比例 1）反而让真实损失暴增，因此回溯把步长比例一次次减半。'), s1)

    # Step 2: Accept t = 1/16 -> x1 = -0.65
    sc.change(bi(f'After four halvings, step fraction 1/16 ({t0:g}) passes the loss-drop check and lands safely at x₁ = {x1:.2f}.',
                 f'连减四次后，步长比例 1/16（{t0:g}）通过充分下降检查，稳妥落到 x₁ = {x1:.2f}。'), {
        'd-0': {'fill': BLUE}, 'l-x0': {'fill': BLUE},
        'd-1': {'o': 1, 'fill': YELLOW}, 'l-t1': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Remaining steps take full size 1 and converge in 6 steps
    s3 = {'path': {'o': 1}, 'd-1': {'fill': BLUE}, 'l-t1': {'fill': GREY}, 'l-xf': {'o': 1, 'fill': YELLOW}}
    for k in range(2, n_iters + 1):
        s3[f'd-{k}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Once inside the bowl near zero, every later step accepts full size 1 and shrinks slope below 1e−10 in {n_iters} steps total.',
                 f'进入零点附近的碗底区域后，后续每步都直接接受完整步 1，总共 {n_iters} 步就把斜率压到 1e−10 以下。'), s3)

    # Step 4: Takeaway & scope
    s4 = {'l-xf': {'fill': TEAL}, 'd-6': {'fill': TEAL}, 'bar': {'o': 1}, 'bar-t': {'o': 1}}
    for k in range(2, n_iters):
        s4[f'd-{k}'] = {'fill': BLUE}
    sc.change(bi(f'In this smooth convex run, shrinking step one to 1/{round(1/t0)} prevents overshoot before fast local steps take over—not a fixed step-count rule.',
                 f'在这次光滑凸函数运行里，首步缩至 1/{round(1/t0)} 挡住了过冲，随后局部全步接管；步数并非通用保证。'), s4)

    return sc


for name, fn in [('flat-curvature-overshoot', scene_flat_curvature_overshoot),
                 ('backtracking-convergence', scene_backtracking_convergence)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
