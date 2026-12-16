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
    sc = Scene(bi('How a shared weight can make a huge update',
                  '共享权重如何导致一次巨大的更新'), h=318)

    # Legend at top: ORANGE = raw gradient, RED = overshoot, TEAL = capped at 1 (revealed per step)
    sc.rect('leg-r', 22, 20, 10, 10, fill=ORANGE, rx=2, o=0)
    sc.text('leg-rt', 36, 29, bi('raw gradient', '原始梯度'), size=13, color=ORANGE, weight=700, anchor='start', o=0)
    sc.rect('leg-c', 208, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-ct', 222, 29, bi('capped at 1', '梯度限幅为 1'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=168, h=124,
              xlim=(-0.6, 2.6), ylim=(0.0, 4.3),
              xticks=[], yticks=[0, 2, 4],
              xlabel='', ylabel=bi('log10 gradient', '梯度（10 的幂）'), shown=False)
    sc.text('xl-t', 132, ax.Y(0) + 36, bi('repeated steps (weight 3/2)', '重复步数（权重 3/2）'), size=13, color=GREY, o=0)

    gbars = [
        (0, '2', math.log10(float(rec[2][2])), f'{float(rec[2][2]):.2f}'),
        (1, '4', math.log10(float(rec[4][2])), f'≈{float(rec[4][2]):.1f}'),
        (2, '8', math.log10(float(rec[8][2])), f'≈{float(rec[8][2]):.0f}'),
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
    sc.text('ch', 308, 64, bi('8 steps, step size 0.01', '8 步，学习率 0.01'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 308, 86, bi(f'gradient ≈ {float(g8):.0f}', f'梯度 ≈ {float(g8):.0f}'), size=13, color=ORANGE, weight=700, o=0)
    sc.text('r1b', 308, 108, bi(f'start loss ≈ {float(loss8):.2f}', f'初始损失 ≈ {float(loss8):.2f}'), size=13, color=ORANGE, weight=700, o=0)
    sc.text('r2', 308, 130, bi(f'raw weight ≈ {sminus(f"{float(w_raw):.2f}")}', f'原始新权重 ≈ {sminus(f"{float(w_raw):.2f}")}'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 308, 152, bi(f'raw loss ≈ {loss_raw_mant:.2f}×10²⁴', f'原始新损失 ≈ {loss_raw_mant:.2f}×10²⁴'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 308, 176, bi(f'cap 1: weight {float(w_cap):.2f}', f'限幅 1：权重 {float(w_cap):.2f}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 308, 198, bi(f'cap 1: loss ≈ {float(loss_cap):.2f}', f'限幅 1：损失 ≈ {float(loss_cap):.2f}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Huge finite gradients can overshoot before any overflow',
               '不必等到数值溢出，巨大的有限梯度就足以跨过头'),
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
    sc.change(bi(f'Made-up example: multiplying by weight 3/2 at every step makes the gradient (slope) jump from {float(rec[2][2]):.2f} at two steps to about {float(g8):.0f} at 8.',
                 f'虚构例子：每步都乘权重 3/2 时，梯度（斜率）从两步时的 {float(rec[2][2]):.2f} 暴涨到 8 步时的约 {float(g8):.0f}。'), s1)

    # Step 2: Raw update overshoots
    sc.change(bi(f'Even with tiny step size 0.01, that huge slope throws the weight to {sminus(f"{float(w_raw):.2f}")}, blowing the loss up to about {loss_raw_mant:.2f}×10²⁴.',
                 f'哪怕步长只有 0.01，巨大的斜率仍把权重甩到 {sminus(f"{float(w_raw):.2f}")}，让损失暴涨到约 {loss_raw_mant:.2f}×10²⁴。'), {
        'b-0': {'stroke': ORANGE}, 'l-0': {'fill': ORANGE},
        'b-1': {'stroke': ORANGE}, 'l-1': {'fill': ORANGE},
        'b-2': {'stroke': ORANGE}, 'l-2': {'fill': ORANGE}, 'r1': {'fill': ORANGE},
        'r1b': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Capped at 1 lowers this loss (reveal leg-c here)
    sc.change(bi(f'Capping the gradient size at 1 before that 0.01 step nudges the weight to {float(w_cap):.2f} and lowers this loss to about {float(loss_cap):.2f}.',
                 f'在同样的 0.01 步长前先把梯度幅度封顶在 1，权重轻轻移到 {float(w_cap):.2f}，这个损失降到约 {float(loss_cap):.2f}。'), {
        'r1b': {'fill': ORANGE}, 'r2': {'fill': RED}, 'r3': {'fill': RED},
        'leg-c': {'o': 1}, 'leg-ct': {'o': 1},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this exact example no number overflowed: a huge finite slope already overshoots, and capping helps here (though not on every problem).',
                 '在这个精确计算的例子里并未发生数值溢出：巨大的有限斜率本身就会跨过头，限幅在此有效（但非万能保证）。'), {
        'r4': {'fill': TEAL}, 'r5': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_transient_amplification_stable_eigenvalues():
    sc = Scene(bi('Temporary spikes before eventual decay',
                  '最终会衰减，中途却可能先放大'), h=318)

    # Legend at top: PURPLE = coupled part, TEAL = halving part (revealed per step)
    sc.rect('leg-q', 22, 20, 10, 10, fill=PURPLE, rx=2, o=0)
    sc.text('leg-qt', 36, 29, bi('coupled part', '受耦合的第二项'), size=13, color=PURPLE, weight=700, anchor='start', o=0)
    sc.rect('leg-p', 194, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-pt', 208, 29, bi('halving part', '每步减半的第一项'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=156, h=124,
              xlim=(0, 12), ylim=(0.0, 18.5),
              xticks=[0, 4, 8, 12], yticks=[0, 8, 16],
              xlabel=bi('steps', '步数'), ylabel=bi('size', '分量大小'), shown=False)

    sc.polyline('c-q', ax.pts(ts, q_vals), color=PURPLE, sw=2.3, o=0)
    sc.polyline('c-p', ax.pts(ts, p_vals), color=TEAL, sw=2.1, dash='4 3', o=0)
    sc.circle('pt1', ax.X(1), ax.Y(q_vals[1]), 4.2, fill=PURPLE, stroke=WHITE, sw=1.0, o=0)
    sc.circle('pt2', ax.X(2), ax.Y(q_vals[2]), 4.2, fill=PURPLE, stroke=WHITE, sw=1.0, o=0)
    sc.circle('pt8', ax.X(8), ax.Y(q_vals[8]), 4.2, fill=PURPLE, stroke=WHITE, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 224, 48, 168, 158, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 308, 68, bi('decay 1/2, coupling 16', '衰减率 1/2，交叉项 16'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 308, 96, bi(f'step 1: ({tr1[0]}, {tr1[1]})', f'第 1 步：({tr1[0]}, {tr1[1]})'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2', 308, 122, bi(f'step 2: ({tr2[0]}, {tr2[1]})', f'第 2 步：({tr2[0]}, {tr2[1]})'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 308, 148, bi(f'step 8: ({tr8[0]}, {tr8[1]})', f'第 8 步：({tr8[0]}, {tr8[1]})'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 308, 174, bi(f'step 32: {tr32[1]}', f'32 步：{tr32[1]}'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Long-run decay (< 1) does not prevent short-run spikes',
               '长期衰减（特征值 < 1）并不能阻止短期放大'),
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
    sc.change(bi(f'Made-up example: both long-run scaling rates (eigenvalues) are 1/2, yet side coupling spikes the second part to {tr1[1]} at steps 1 and 2.',
                 f'虚构例子：两个长期缩放率（特征值）都是 1/2，交叉耦合却让第二分量在第 1 步和第 2 步跳升到 {tr1[1]}。'), s1)

    # Step 2: p_t shrinks monotonically and q_t returns to 1 at t = 8 (reveal leg-p here)
    sc.change(bi(f'While the first part halves every step (reaching {tr8[0]} at step 8), the second part only falls back to {tr8[1]} at step 8.',
                 f'第一分量每步减半（第 8 步缩至 {tr8[0]}），而第二分量直到第 8 步才回落到 {tr8[1]}。'), {
        'c-q': {'stroke': PURPLE}, 'pt1': {'fill': PURPLE}, 'pt2': {'fill': PURPLE},
        'r1': {'fill': PURPLE}, 'r2': {'fill': PURPLE},
        'leg-p': {'o': 1}, 'leg-pt': {'o': 1},
        'c-p': {'o': 1, 'stroke': YELLOW}, 'pt8': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Eventual decay by t = 32
    sc.change(bi(f'Keep going to step 32 and that second part finally shrinks to {tr32[1]} — decaying in the long run after its early surge.',
                 f'继续推进到第 32 步，第二分量终于缩到 {tr32[1]}，在短暂冲高后最终趋向于零。'), {
        'c-p': {'stroke': TEAL}, 'pt8': {'fill': PURPLE}, 'r3': {'fill': TEAL},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Long-run shrinkage does not cap early steps: in this small example, one-way coupling makes it jump to 16 before decay takes over.',
                 '长期收敛并不保证每一步都缩小：在这个小例子里，单向耦合先让第二分量冲到 16，随后才开始衰减。'), {
        'r4': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('shared-weight-growth-and-overshoot', scene_shared_weight_growth_and_overshoot),
                 ('transient-amplification-stable-eigenvalues', scene_transient_amplification_stable_eigenvalues)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
