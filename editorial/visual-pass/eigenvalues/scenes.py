import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('eigenvalues')

power_iteration = ns['power_iteration']
A = [[2.0, 1.0], [1.0, 2.0]]

def matvec(m, v):
    return [sum(x * y for x, y in zip(row, v)) for row in m]

v_off = [1.0, 0.0]
av_off = matvec(A, v_off)    # [2.0, 1.0]
v1 = [1.0, 1.0]
av1 = matvec(A, v1)          # [3.0, 3.0]
v2 = [1.0, -1.0]
av2 = matvec(A, v2)          # [1.0, -1.0]

# Trace power iteration iterates from start = [1.0, 0.0]
iters = []
v = [1.0, 0.0]
for k in range(6):
    av = matvec(A, v)
    rq = sum(x * y for x, y in zip(v, av))
    res = math.hypot(*(x - rq * y for x, y in zip(av, v)))
    iters.append((k, list(v), rq, res))
    ln = math.hypot(*av)
    v = [x / ln for x in av]
val_final, vec_final, res_final = power_iteration(A, [1.0, 0.0])

OUT = R / 'public' / 'anim' / 'eigenvalues'
dims = {}


def scene_invariant_lines():
    sc = Scene(bi('Eigenvectors stay on their own lines', '特征向量变换后仍留在原直线上'), h=305)
    ax = Axes(sc, 'ax', x=105, y=46, w=190, h=190,
              xlim=(-1.4, 3.6), ylim=(-1.6, 3.4),
              xticks=[-1, 0, 1, 2, 3], yticks=[-1, 0, 1, 2, 3],
              xlabel='x₁', ylabel='x₂', equal=True, shown=False)

    ox, oy = ax.X(0), ax.Y(0)
    sc.line('ax-x0', ax.X(-1.4), oy, ax.X(3.6), oy, color=GREY, sw=1.2, o=0)
    sc.line('ax-y0', ox, ax.Y(-1.6), ox, ax.Y(3.4), color=GREY, sw=1.2, o=0)

    sc.line('line1', ax.X(-1.2), ax.Y(-1.2), ax.X(3.3), ax.Y(3.3), color=DIM, sw=1.4, dash='4 3', o=0)
    sc.line('line2', ax.X(-1.2), ax.Y(1.2), ax.X(1.5), ax.Y(-1.5), color=DIM, sw=1.4, dash='4 3', o=0)

    sc.arrow('voff-g', ox, oy, ax.X(v_off[0]), ax.Y(v_off[1]), color=BLUE, sw=2.0, dash='4 3', o=0)
    sc.arrow('voff', ox, oy, ax.X(v_off[0]), ax.Y(v_off[1]), color=YELLOW, sw=2.8, o=0)
    sc.text('loff', ax.X(av_off[0]) + 8, ax.Y(av_off[1]) + 4,
            f'A(1,0)=({av_off[0]:.0f},{av_off[1]:.0f})', size=13, color=YELLOW, weight=600, anchor='start', o=0)

    sc.arrow('v1-g', ox, oy, ax.X(v1[0]), ax.Y(v1[1]), color=BLUE, sw=2.2, o=0)
    sc.arrow('v1', ox, oy, ax.X(v1[0]), ax.Y(v1[1]), color=YELLOW, sw=3.0, o=0)
    sc.text('lv1', ax.X(av1[0]) - 8, ax.Y(av1[1]) - 14,
            f'({av1[0]:.0f},{av1[1]:.0f}) = 3·(1,1)', size=13, color=YELLOW, weight=700, anchor='end', o=0)

    sc.arrow('v2', ox, oy, ax.X(v2[0]), ax.Y(v2[1]), color=YELLOW, sw=3.0, o=0)
    sc.text('lv2', ax.X(v2[0]) + 10, ax.Y(v2[1]) - 2,
            f'({av2[0]:.0f},{av2[1]:.0f}) = 1·(1,−1)', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Step 1: non-eigenvector (1, 0)
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'ax-y0': {'o': 1}, 'voff-g': {'o': 0.55}, 'voff': {'o': 1}})
    sc.change(bi(f'Start with ({v_off[0]:.0f}, {v_off[1]:.0f}) on the horizontal axis before applying A = [[2, 1], [1, 2]].',
                 f'先看横轴上的向量 ({v_off[0]:.0f}, {v_off[1]:.0f})，准备乘上 A = [[2, 1], [1, 2]]。'), s1)

    sc.change(bi(f'A turns ({v_off[0]:.0f}, {v_off[1]:.0f}) off its line to ({av_off[0]:.0f}, {av_off[1]:.0f})—not an eigenvector.',
                 f'A 把 ({v_off[0]:.0f}, {v_off[1]:.0f}) 偏转到 ({av_off[0]:.0f}, {av_off[1]:.0f})，离开了原直线，不是特征向量。'), {
        'voff': {'x2': ax.X(av_off[0]), 'y2': ax.Y(av_off[1]), 'color': YELLOW},
        'loff': {'o': 1},
    })

    # Step 3: eigenvector (1, 1) stretches to (3, 3) along its line
    sc.change(bi(f'Eigenvector ({v1[0]:.0f}, {v1[1]:.0f}) stays on its line and stretches by λ₁ = 3 to ({av1[0]:.0f}, {av1[1]:.0f}).',
                 f'特征向量 ({v1[0]:.0f}, {v1[1]:.0f}) 留在原直线上，按 λ₁ = 3 拉长到 ({av1[0]:.0f}, {av1[1]:.0f})。'), {
        'voff': {'color': RED, 'o': 0.4}, 'loff': {'color': RED, 'o': 0.4}, 'voff-g': {'o': 0.25},
        'line1': {'o': 1}, 'v1-g': {'o': 0.65},
        'v1': {'o': 1, 'x2': ax.X(av1[0]), 'y2': ax.Y(av1[1])}, 'lv1': {'o': 1},
    })

    # Step 4: eigenvector (1, -1) stays fixed with lambda = 1
    sc.change(bi(f'Eigenvector ({v2[0]:.0f}, {v2[1]:.0f}) stays unchanged at ({av2[0]:.0f}, {av2[1]:.0f}), with eigenvalue λ₂ = 1.',
                 f'特征向量 ({v2[0]:.0f}, {v2[1]:.0f}) 留在原地 ({av2[0]:.0f}, {av2[1]:.0f})，对应特征值 λ₂ = 1。'), {
        'v1': {'color': TEAL}, 'lv1': {'color': TEAL},
        'line2': {'o': 1}, 'v2': {'o': 1}, 'lv2': {'o': 1},
    })

    # Step 5: takeaway
    sc.change(bi('Most vectors turn under A; eigenvectors only scale along their own lines by λ.',
                 '多数向量经 A 作用后会偏转；只有特征向量沿原直线缩放 λ 倍。'), {
        'v2': {'color': TEAL}, 'lv2': {'color': TEAL},
    })

    return sc


def scene_power_iteration():
    sc = Scene(bi('Power iteration finds the top eigenvector', '幂迭代找到主导特征向量'), h=305)
    ax = Axes(sc, 'ax', x=46, y=54, w=169, h=169,
              xlim=(-0.15, 1.15), ylim=(-0.15, 1.15),
              xticks=[0, 0.5, 1], yticks=[0, 0.5, 1],
              xlabel='v₁', ylabel='v₂', equal=True, shown=False)

    ox, oy = ax.X(0), ax.Y(0)
    sc.line('ax-x0', ax.X(-0.15), oy, ax.X(1.15), oy, color=GREY, sw=1.2, o=0)
    sc.line('ax-y0', ox, ax.Y(-0.15), ox, ax.Y(1.15), color=GREY, sw=1.2, o=0)

    arc = [(ax.X(math.cos(a)), ax.Y(math.sin(a))) for a in [i * (math.pi / 2) / 36 for i in range(37)]]
    sc.polyline('uarc', arc, color=DIM, sw=1.4, dash='4 3', o=0)

    sc.line('eline', ox, oy, ax.X(1.05), ax.Y(1.05), color=TEAL, sw=1.6, dash='4 3', o=0)
    sc.text('leline', ax.X(0.95), ax.Y(1.08), 'λ₁ = 3', size=13, color=TEAL, weight=600, o=0)

    k0, v0, rq0, r0 = iters[0]
    k1, v1, rq1, r1 = iters[1]
    k2, v2, rq2, r2 = iters[2]
    k4, v4, rq4, r4 = iters[4]

    sc.arrow('vk', ox, oy, ax.X(v0[0]), ax.Y(v0[1]), color=YELLOW, sw=2.8, o=0)
    sc.circle('dk', ax.X(v0[0]), ax.Y(v0[1]), 4.5, fill=YELLOW, o=0)

    sc.rect('card', 238, 60, 144, 158, fill='#172136', stroke=YELLOW, sw=1.4, rx=8, o=0)
    sc.text('c-step', 310, 86, bi(f'Step k = {k0}', f'第 {k0} 步'), size=13, color=YELLOW, weight=700, o=0)
    sc.text('c-v', 310, 118, f'v = ({v0[0]:.2f}, {v0[1]:.2f})', size=13, color=WHITE, weight=600, o=0)
    sc.text('c-rq', 310, 152, f'λ̂ = {rq0:.2f}', size=15, color=TEAL, weight=700, o=0)
    sc.text('c-res', 310, 186, f'‖Av−λ̂v‖ = {r0:.2f}', size=13, color=RED, weight=600, o=0)

    # Step 1: start k = 0 (do not reveal eigenline yet)
    s1 = ax.show(1)
    s1.update({'ax-x0': {'o': 1}, 'ax-y0': {'o': 1}, 'uarc': {'o': 1},
               'vk': {'o': 1}, 'dk': {'o': 1},
               'card': {'o': 1}, 'c-step': {'o': 1}, 'c-v': {'o': 1}, 'c-rq': {'o': 1}, 'c-res': {'o': 1}})
    sc.change(bi(f'Start at unit vector v₀ = ({v0[0]:.0f}, {v0[1]:.0f}): Rayleigh quotient λ̂ = {rq0:.2f}, residual = {r0:.2f}.',
                 f'从单位向量 v₀ = ({v0[0]:.0f}, {v0[1]:.0f}) 出发：Rayleigh 商 λ̂ = {rq0:.2f}，残差 {r0:.2f}。'), s1)

    # Step 2: k = 1
    sc.change(bi(f'Multiply by A and normalize (k = {k1}): v₁ = ({v1[0]:.2f}, {v1[1]:.2f}), λ̂ rises to {rq1:.2f}.',
                 f'乘一次 A 并归一化（k = {k1}）：v₁ = ({v1[0]:.2f}, {v1[1]:.2f})，λ̂ 升至 {rq1:.2f}。'), {
        'vk': {'x2': ax.X(v1[0]), 'y2': ax.Y(v1[1])},
        'dk': {'cx': ax.X(v1[0]), 'cy': ax.Y(v1[1])},
        'c-step': {'text': bi(f'Step k = {k1}', f'第 {k1} 步')},
        'c-v': {'text': f'v = ({v1[0]:.2f}, {v1[1]:.2f})'},
        'c-rq': {'text': f'λ̂ = {rq1:.2f}'},
        'c-res': {'text': f'‖Av−λ̂v‖ = {r1:.2f}'},
    })

    # Step 3: k = 2 (reveal eigenline and λ₁ = 3 here)
    sc.change(bi(f'After step {k2}, v₂ = ({v2[0]:.2f}, {v2[1]:.2f}) swings closer to the 45° eigenline; λ̂ = {rq2:.2f}.',
                 f'第 {k2} 步 v₂ = ({v2[0]:.2f}, {v2[1]:.2f}) 进一步贴近 45° 特征线，λ̂ = {rq2:.2f}。'), {
        'eline': {'o': 1}, 'leline': {'o': 1},
        'vk': {'x2': ax.X(v2[0]), 'y2': ax.Y(v2[1])},
        'dk': {'cx': ax.X(v2[0]), 'cy': ax.Y(v2[1])},
        'c-step': {'text': bi(f'Step k = {k2}', f'第 {k2} 步')},
        'c-v': {'text': f'v = ({v2[0]:.2f}, {v2[1]:.2f})'},
        'c-rq': {'text': f'λ̂ = {rq2:.2f}'},
        'c-res': {'text': f'‖Av−λ̂v‖ = {r2:.2f}'},
    })

    # Step 4: k = 4 -> nearly converged
    sc.change(bi(f'By step {k4}, v₄ = ({v4[0]:.2f}, {v4[1]:.2f}) aligns with the eigenline; λ̂ = {rq4:.2f}, residual = {r4:.2f}.',
                 f'到第 {k4} 步，v₄ = ({v4[0]:.2f}, {v4[1]:.2f}) 已对齐特征线，λ̂ = {rq4:.2f}，残差仅 {r4:.2f}。'), {
        'vk': {'x2': ax.X(v4[0]), 'y2': ax.Y(v4[1])},
        'dk': {'cx': ax.X(v4[0]), 'cy': ax.Y(v4[1])},
        'c-step': {'text': bi(f'Step k = {k4}', f'第 {k4} 步')},
        'c-v': {'text': f'v = ({v4[0]:.2f}, {v4[1]:.2f})'},
        'c-rq': {'text': f'λ̂ = {rq4:.2f}'},
        'c-res': {'text': f'‖Av−λ̂v‖ = {r4:.2f}', 'color': TEAL},
    })

    # Step 5: converged takeaway
    sc.change(bi(f'Repeated multiplication suppresses smaller modes by (1/3)ᵏ, converging to λ = {val_final:.0f}.',
                 f'反复相乘按 (1/3)ᵏ 压低次要分量，最终收敛到主导特征值 λ = {val_final:.0f}。'), {
        'vk': {'x2': ax.X(vec_final[0]), 'y2': ax.Y(vec_final[1]), 'color': TEAL},
        'dk': {'cx': ax.X(vec_final[0]), 'cy': ax.Y(vec_final[1]), 'fill': TEAL},
        'card': {'stroke': TEAL},
        'c-step': {'text': bi('Converged', '已收敛'), 'color': TEAL},
        'c-v': {'text': f'v = ({vec_final[0]:.2f}, {vec_final[1]:.2f})'},
        'c-rq': {'text': f'λ̂ = {val_final:.2f}'},
        'c-res': {'text': '‖Av−λ̂v‖ ≈ 0'},
    })

    return sc


for name, fn in [('invariant-lines', scene_invariant_lines), ('power-iteration', scene_power_iteration)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
