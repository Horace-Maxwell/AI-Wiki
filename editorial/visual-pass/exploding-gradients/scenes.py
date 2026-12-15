import json, math, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('exploding-gradients')
recurrent_objective = ns['recurrent_objective']
transient_gradient = ns['transient_gradient']

w0 = F(3, 2)
rec = {d: recurrent_objective(w0, d) for d in (2, 4, 8)}
_, loss8, g8 = rec[8]
w_raw = w0 - F(1, 100) * g8
loss_raw = recurrent_objective(w_raw, 8)[1]
w_cap = w0 - F(1, 100) * min(F(1), max(F(-1), g8))
loss_cap = recurrent_objective(w_cap, 8)[1]

ts = list(range(13))
tr = [transient_gradient(t, 16) for t in ts]
p_vals = [float(p) for p, _ in tr]
q_vals = [float(q) for _, q in tr]
tr1 = transient_gradient(1, 16)
tr2 = transient_gradient(2, 16)
tr8 = transient_gradient(8, 16)
tr32 = transient_gradient(32, 16)

ORANGE = '#ffa657'
OUT = R / 'public' / 'anim' / 'exploding-gradients'
dims = {}


def sminus(s):
    return str(s).replace('-', '−')


def scene_shared_weight_growth_and_overshoot():
    sc = Scene(bi('Shared-weight growth & finite overshoot',
                  '共享权重梯度增长与有限步过冲'), h=318)

    # Legend at top: ORANGE = raw gradient, RED = overshoot, TEAL = capped at 1 (revealed per step)
    sc.rect('leg-r', 22, 20, 10, 10, fill=ORANGE, rx=2, o=0)
    sc.text('leg-rt', 36, 29, bi('raw gradient', '原始梯度'), size=13, color=ORANGE, weight=700, anchor='start', o=0)
    sc.rect('leg-c', 208, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-ct', 222, 29, bi('capped at 1', '限幅为 1 后更新'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=168, h=124,
              xlim=(-0.6, 2.6), ylim=(0.0, 4.3),
              xticks=[], yticks=[0, 2, 4],
              xlabel='', ylabel=bi('log10 dL/dw', 'log10 dL/dw '), shown=False)
    sc.text('xl-t', 132, ax.Y(0) + 36, bi('depth T (w = 3/2)', '深度 T（w = 3/2）'), size=13, color=GREY, o=0)

    gbars = [
        (0, 'T=2', math.log10(float(rec[2][2])), f'{float(rec[2][2]):.2f}'),
        (1, 'T=4', math.log10(float(rec[4][2])), f'≈{float(rec[4][2]):.1f}'),
        (2, 'T=8', math.log10(float(rec[8][2])), f'≈{float(rec[8][2]):.0f}'),
    ]
    for i, (xp, lbl, lval, txt) in enumerate(gbars):
        cx = ax.X(xp)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 17, lbl, size=13, color=GREY, o=0)
        yv = ax.Y(lval)
        sc.rect(f'b-{i}', cx - 18, yv, 36, ax.Y(0) - yv,
                fill=ORANGE, fill_opacity=0.82, stroke=ORANGE, sw=1.2, rx=2, o=0)
        sc.text(f'l-{i}', cx, yv - 7, txt, size=13, color=ORANGE, weight=700, o=0)

    loss_raw_exp = int(math.floor(math.log10(float(loss_raw))))
    loss_raw_mant = float(loss_raw) / (10 ** loss_raw_exp)

    # Right summary card
    sc.rect('card', 224, 46, 168, 168, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 308, 64, bi('w = 3/2, T = 8, η = 0.01', 'w = 3/2, T = 8, η = 0.01 '), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 308, 86, f'T=8: g ≈ {float(g8):.0f}', size=13, color=ORANGE, weight=700, o=0)
    sc.text('r1b', 308, 108, f'L ≈ {float(loss8):.2f}', size=13, color=ORANGE, weight=700, o=0)
    sc.text('r2', 308, 130, bi(f'raw w′ ≈ {sminus(f"{float(w_raw):.2f}")}', f'原始 w′ ≈ {sminus(f"{float(w_raw):.2f}")}'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 308, 152, bi(f'raw L′ ≈ {loss_raw_mant:.2f}×10²⁴', f'原始 L′ ≈ {loss_raw_mant:.2f}×10²⁴'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 308, 176, bi(f'cap 1: w′ = {float(w_cap):.2f}', f'限幅 1: w′ = {float(w_cap):.2f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 308, 198, bi(f'cap 1: L′ ≈ {float(loss_cap):.2f}', f'限幅 1: L′ ≈ {float(loss_cap):.2f}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Large finite gradients can overshoot without any NaN',
               '还没溢出成 NaN，巨大有限梯度就足以让更新过冲'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Exponential gradient growth across T = 2, 4, 8 (reveal leg-r only)
    s1 = ax.show(1)
    s1.update({
        'leg-r': {'o': 1}, 'leg-rt': {'o': 1},
        'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1}, 'b-0': {'o': 1, 'stroke': YELLOW}, 'l-0': {'o': 1, 'fill': YELLOW},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1}, 'b-1': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1}, 'b-2': {'o': 1, 'stroke': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'With shared weight w = 3/2, dL/dw = T·w^(2T−1) jumps from {float(rec[2][2]):.2f} (T = 2) to ≈ {float(rec[4][2]):.2f} (T = 4) and ≈ {float(g8):.2f} (T = 8).',
                 f'共享权重 w=3/2 时，dL/dw = T·w^(2T−1) 从 {float(rec[2][2]):.2f}（T=2）升至约 {float(rec[4][2]):.2f}（T=4）和约 {float(g8):.2f}（T=8）。'), s1)

    # Step 2: Raw update overshoots
    sc.change(bi(f'At T = 8 with η = 0.01, the raw step moves w from 1.5 to ≈ {sminus(f"{float(w_raw):.2f}")}, raising the finite loss from ≈ {float(loss8):.2f} to ≈ {loss_raw_mant:.2f}×10²⁴.',
                 f'T = 8、η = 0.01 时，原始更新把 w 从 1.5 推到约 {sminus(f"{float(w_raw):.2f}")}，有限损失从约 {float(loss8):.2f} 暴涨至约 {loss_raw_mant:.2f}×10²⁴。'), {
        'b-0': {'stroke': ORANGE}, 'l-0': {'fill': ORANGE},
        'b-1': {'stroke': ORANGE}, 'l-1': {'fill': ORANGE},
        'b-2': {'stroke': ORANGE}, 'l-2': {'fill': ORANGE}, 'r1': {'fill': ORANGE},
        'r1b': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Capped at 1 lowers this loss (reveal leg-c here)
    sc.change(bi(f'Capping the scalar gradient magnitude at 1 before the same 0.01 step moves w to {float(w_cap):.2f} and lowers this particular loss to ≈ {float(loss_cap):.2f}.',
                 f'同样用 0.01 步长，先把梯度幅度限为 1，w 移至 {float(w_cap):.2f}，这个特定损失降至约 {float(loss_cap):.2f}。'), {
        'r1b': {'fill': ORANGE}, 'r2': {'fill': RED}, 'r3': {'fill': RED},
        'leg-c': {'o': 1}, 'leg-ct': {'o': 1},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Exact fractions show no overflow occurred in the raw step; a large finite gradient already overshoots, though capping is not a universal guarantee.',
                 '精确分数表明原始更新并未溢出；巨大有限梯度已足以过冲，但限幅也不保证总能降低任意目标。'), {
        'r4': {'fill': TEAL}, 'r5': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_transient_amplification_stable_eigenvalues():
    sc = Scene(bi('Transient amplification with eigenvalues 1/2',
                  '特征值均为 1/2 时的暂态放大'), h=318)

    # Legend at top: PURPLE = q_t (2nd comp), TEAL = p_t = (1/2)^t (revealed per step)
    sc.rect('leg-q', 22, 20, 10, 10, fill=PURPLE, rx=2, o=0)
    sc.text('leg-qt', 36, 29, bi('q_t (2nd comp)', '第二分量 q_t'), size=13, color=PURPLE, weight=700, anchor='start', o=0)
    sc.rect('leg-p', 194, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-pt', 208, 29, bi('p_t = (1/2)^t', '第一分量 p_t'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=156, h=124,
              xlim=(0, 12), ylim=(0.0, 18.5),
              xticks=[0, 4, 8, 12], yticks=[0, 8, 16],
              xlabel=bi('steps t', '步数 t'), ylabel=bi('component', '分量值'), shown=False)

    sc.polyline('c-q', ax.pts(ts, q_vals), color=PURPLE, sw=2.3, o=0)
    sc.polyline('c-p', ax.pts(ts, p_vals), color=TEAL, sw=2.1, dash='4 3', o=0)
    sc.circle('pt1', ax.X(1), ax.Y(q_vals[1]), 4.2, fill=PURPLE, stroke=WHITE, sw=1.0, o=0)
    sc.circle('pt2', ax.X(2), ax.Y(q_vals[2]), 4.2, fill=PURPLE, stroke=WHITE, sw=1.0, o=0)
    sc.circle('pt8', ax.X(8), ax.Y(q_vals[8]), 4.2, fill=PURPLE, stroke=WHITE, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 224, 48, 168, 158, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 308, 68, bi('λ₁ = λ₂ = 1/2, K = 16', 'λ₁ = λ₂ = 1/2, K = 16 '), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 308, 96, f't=1: ({tr1[0]}, {tr1[1]})', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2', 308, 122, f't=2: ({tr2[0]}, {tr2[1]})', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 308, 148, f't=8: ({tr8[0]}, {tr8[1]})', size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 308, 174, f't=32: q = {tr32[1]}', size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Eigenvalues < 1 ensure eventual decay, not step ≤ 1',
               '特征值小于 1 只保证最终衰减，不限制有限步放大'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Transient spike to 16 at t = 1 and t = 2 (reveal leg-q only)
    s1 = ax.show(1)
    s1.update({
        'leg-q': {'o': 1}, 'leg-qt': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1},
        'c-q': {'o': 1, 'stroke': YELLOW},
        'pt1': {'o': 1, 'fill': YELLOW}, 'pt2': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Both eigenvalues of A are 1/2, yet with K = 16 the second gradient component jumps to {tr1[1]} at t = 1 and stays {tr2[1]} at t = 2.',
                 f'A 的两个特征值均为 1/2，但 K = 16 使第二梯度分量在 t = 1 和 t = 2 都跃升到 {tr1[1]}。'), s1)

    # Step 2: p_t shrinks monotonically and q_t returns to 1 at t = 8 (reveal leg-p here)
    sc.change(bi(f'While p_t = (1/2)^t decays every step, q_t only drops back to {tr8[1]} at t = 8 (where p₈ = {tr8[0]}).',
                 f'第一分量 p_t = (1/2)^t 逐步衰减，而 q_t 直到 t = 8 才回到 {tr8[1]}（此时 p₈ = {tr8[0]}）。'), {
        'c-q': {'stroke': PURPLE}, 'pt1': {'fill': PURPLE}, 'pt2': {'fill': PURPLE},
        'r1': {'fill': PURPLE}, 'r2': {'fill': PURPLE},
        'leg-p': {'o': 1}, 'leg-pt': {'o': 1},
        'c-p': {'o': 1, 'stroke': YELLOW}, 'pt8': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Eventual decay by t = 32
    sc.change(bi(f'By t = 32, the transported gradient shrinks to ({tr32[0]}, {tr32[1]}), showing eventual decay after transient growth.',
                 f'到 t = 32 时，传递梯度缩为 ({tr32[0]}, {tr32[1]})，在暂态放大后最终趋于零。'), {
        'c-p': {'stroke': TEAL}, 'pt8': {'fill': PURPLE}, 'r3': {'fill': TEAL},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('For K ≠ 0, A is non-normal: an eigenvalue statement about eventual decay does not bound all finite-time amplification by 1.',
                 'K ≠ 0 时 A 不是正规矩阵：关于最终衰减的特征值结论，并没有把有限时间放大限制在 1 以内。'), {
        'r4': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('shared-weight-growth-and-overshoot', scene_shared_weight_growth_and_overshoot),
                 ('transient-amplification-stable-eigenvalues', scene_transient_amplification_stable_eigenvalues)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
