import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('weight-decay')
step_fn = ns['step']

theta0 = (2, -1)
g0 = (0, 0)
lr = F(1, 10)
lam = F(1, 5)

res_i_c = step_fn(theta0, g0, lr, lam, (1, 1), 'coupled')
res_i_d = step_fn(theta0, g0, lr, lam, (1, 1), 'decoupled')
res_p_c = step_fn(theta0, g0, lr, lam, (1, 4), 'coupled')
res_p_d = step_fn(theta0, g0, lr, lam, (1, 4), 'decoupled')

shrink_i = abs(res_i_d[1] - F(theta0[1]))      # 1/50 = 0.02
shrink_pd = abs(res_p_d[1] - F(theta0[1]))     # 1/50 = 0.02
shrink_pc = abs(res_p_c[1] - F(theta0[1]))     # 2/25 = 0.08
gap_2 = abs(res_p_c[1] - res_p_d[1])           # 3/50 = 0.06

# Zero-gradient decoupled retention curve t = 0..20
ret = [F(1)]
cur = (F(1),)
for _ in range(20):
    cur = step_fn(cur, (0,), lr, lam, (1,), 'decoupled')
    ret.append(cur[0])


def fmt_frac(v):
    return str(v).replace('-', '−')


def fmt_f(v, n=3):
    return f'{float(v):.{n}f}'.replace('-', '−')


OUT = R / 'public' / 'anim' / 'weight-decay'
dims = {}

# Shared colour convention across both scenes:
# BLUE = decoupled weight decay (and P=I shared result), PURPLE = coupled L2 under P=diag(1,4), GREY = neutral


def scene_coupled_vs_decoupled_preconditioner():
    sc = Scene(bi('Coordinate-2 shrinkage under P = diag(1, 4)',
                  '预条件 P = diag(1, 4) 下的第二坐标收缩幅度'), h=320)

    # Legend
    sc.rect('lg1-b', 16, 30, 11, 11, fill=BLUE, stroke='none', rx=2, o=0)
    sc.text('lg1-t', 32, 40, bi('decoupled / P=I', '解耦 / P=I'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('lg2-b', 162, 30, 11, 11, fill=PURPLE, stroke='none', rx=2, o=0)
    sc.text('lg2-t', 178, 40, bi('coupled diag(1,4)', '耦合 diag(1,4)'), size=13, color=PURPLE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=46, y=72, w=162, h=124,
              xlim=(0.62, 3.38), ylim=(0.0, 0.10),
              xticks=[], yticks=[0, 0.02, 0.04, 0.06, 0.08, 0.1],
              xlabel='', ylabel='|Δθ₂|', shown=False)

    y0 = ax.Y(0.0)
    cats = [
        ('1', 1, bi('P=I', '恒等')),
        ('2', 2, bi('decoupled', '解耦')),
        ('3', 3, bi('coupled', '耦合')),
    ]
    for cid, xi, lbl in cats:
        cx = ax.X(xi)
        sc.line(f'xtk-{cid}', cx, y0, cx, y0 + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{cid}', cx, y0 + 17, lbl, size=13, color=GREY, weight=700, o=0)

    bw = 24
    y_i = ax.Y(float(shrink_i))
    y_pd = ax.Y(float(shrink_pd))
    y_pc = ax.Y(float(shrink_pc))
    sc.rect('b1', ax.X(1) - bw / 2, y_i, bw, y0 - y_i, fill=BLUE, stroke=WHITE, sw=0.8, rx=2, o=0)
    sc.rect('b2', ax.X(2) - bw / 2, y_pd, bw, y0 - y_pd, fill=BLUE, stroke=WHITE, sw=0.8, rx=2, o=0)
    sc.rect('b3', ax.X(3) - bw / 2, y_pc, bw, y0 - y_pc, fill=PURPLE, stroke=WHITE, sw=0.8, rx=2, o=0)

    # Right summary card
    sc.rect('card', 232, 54, 160, 168, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 72, bi('θ=(2,−1), η=1/10, λ=1/5', 'θ=(2,−1), η=1/10, λ=1/5'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 96, f'P=I: ({fmt_frac(res_i_d[0])}, {fmt_frac(res_i_d[1])})', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 312, 116, f'|Δθ₂| = {fmt_frac(shrink_i)} = {fmt_f(shrink_i, 2)}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 312, 142, bi(f'dec: θ₂ = {fmt_frac(res_p_d[1])}', f'解耦: θ₂ = {fmt_frac(res_p_d[1])}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 312, 168, bi(f'cpl: θ₂ = {fmt_frac(res_p_c[1])}', f'耦合: θ₂ = {fmt_frac(res_p_c[1])}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 312, 188, bi(f'|Δθ₂|={fmt_frac(shrink_pc)}, gap={fmt_frac(gap_2)}', f'收缩 {fmt_frac(shrink_pc)}, 差 {fmt_frac(gap_2)}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r6', 312, 208, 'diff = ηλ(I − P)θ', size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Preconditioning scales coupled L2 only',
               '预条件只缩放耦合 L2，不作用于解耦衰减'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: P = I (plain SGD) -> coupled and decoupled match
    s1 = ax.show(1)
    s1.update({
        'lg1-b': {'o': 1}, 'lg1-t': {'o': 1},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'b1': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'With P = diag(1, 1) and g = (0, 0), coupled L2 and decoupled decay both give ({fmt_frac(res_i_d[0])}, {fmt_frac(res_i_d[1])}), shrinking θ₂ by {fmt_frac(shrink_i)} = {fmt_f(shrink_i, 2)}.',
                 f'P = diag(1, 1)、g = (0, 0) 时，耦合 L2 与解耦衰减同得 ({fmt_frac(res_i_d[0])}, {fmt_frac(res_i_d[1])})，第二坐标收缩 {fmt_frac(shrink_i)} = {fmt_f(shrink_i, 2)}。'), s1)

    # Step 2: P = diag(1, 4), decoupled decay bypasses P
    sc.change(bi(f'Under P = diag(1, 4), decoupled decay acts directly on θ via (1 − ηλ)θ, so θ₂ still shrinks by {fmt_frac(shrink_pd)} to {fmt_frac(res_p_d[1])} ({fmt_f(res_p_d[1], 2)}).',
                 f'换用 P = diag(1, 4) 后，解耦衰减直接按 (1 − ηλ)θ 缩放，θ₂ 仍只收缩 {fmt_frac(shrink_pd)}，到达 {fmt_frac(res_p_d[1])}（{fmt_f(res_p_d[1], 2)}）。'), {
        'b1': {'fill': BLUE}, 'r1': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'b2': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: P = diag(1, 4), coupled L2 scales penalty 4x
    sc.change(bi(f'Coupled L2 enters before P, amplifying θ₂ shrinkage fourfold to {fmt_frac(shrink_pc)} ({fmt_f(shrink_pc, 2)}) and reaching {fmt_frac(res_p_c[1])} ({fmt_f(res_p_c[1], 2)}), differing by {fmt_frac(gap_2)}.',
                 f'耦合 L2 在预条件前进入梯度，将 θ₂ 收缩放大四倍至 {fmt_frac(shrink_pc)}（{fmt_f(shrink_pc, 2)}），到达 {fmt_frac(res_p_c[1])}（{fmt_f(res_p_c[1], 2)}），相差 {fmt_frac(gap_2)}。'), {
        'b2': {'fill': BLUE}, 'r3': {'fill': BLUE},
        'lg2-b': {'o': 1}, 'lg2-t': {'o': 1},
        'xtk-3': {'o': 1}, 'xtl-3': {'o': 1},
        'b3': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('The gap ηλ(I − P)θ proves the two rules are not generally identical; this isolates fixed P and is not an implementation of Adam.',
                 '差值 ηλ(I − P)θ 说明两条规则一般不等价；该反例固定 P，并未实现完整 Adam。'), {
        'b3': {'fill': PURPLE}, 'r4': {'fill': PURPLE}, 'r5': {'fill': PURPLE},
        'r6': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_schedule_total_shrinkage():
    sc = Scene(bi('Zero-gradient retention (49/50)ᵗ over steps',
                  '零梯度下累计保留因子 (49/50)ᵗ 随步数衰减'), h=320)

    # Legend
    sc.line('lg1-l', 18, 36, 36, 36, color=BLUE, sw=2.4, o=0)
    sc.text('lg1-t', 42, 40, bi('(1 − ηλ)ᵗ = (49/50)ᵗ', '保留因子 (49/50)ᵗ'), size=13, color=BLUE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=44, y=72, w=152, h=124,
              xlim=(0.0, 20.0), ylim=(0.6, 1.05),
              xticks=[0, 5, 10, 15, 20], yticks=[0.6, 0.7, 0.8, 0.9, 1],
              xlabel=bi('steps t', '步数 t'), ylabel=bi('retained', '保留比例'), shown=False)

    ts = list(range(21))
    sc.polyline('curve', ax.pts(ts, [float(r) for r in ret]), color=BLUE, sw=2.3, o=0)
    sc.circle('d0', ax.X(0), ax.Y(float(ret[0])), 4.4, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)
    sc.circle('d10', ax.X(10), ax.Y(float(ret[10])), 4.6, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)
    sc.circle('d20', ax.X(20), ax.Y(float(ret[20])), 4.6, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 222, 54, 170, 168, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 72, bi('η=1/10, λ=1/5, g=0', 'η=1/10，λ=1/5，g=0'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 98, bi(f'1 step: {fmt_frac(ret[1])} = {fmt_f(ret[1], 2)}', f'1 步: {fmt_frac(ret[1])} = {fmt_f(ret[1], 2)}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 307, 126, bi(f'10 steps: ≈ {fmt_f(ret[10])}', f'10 步: ≈ {fmt_f(ret[10])}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 307, 154, bi(f'20 steps: ≈ {fmt_f(ret[20])}', f'20 步: ≈ {fmt_f(ret[20])}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 307, 180, bi('(49/50)²⁰ = ((49/50)¹⁰)²', '20 步因子 = 10 步平方'), size=13, color=GREY, weight=700, o=0)
    sc.text('r5', 307, 204, bi('Isolates decay (g = 0)', '仅孤立观察衰减项'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Same epochs & decay ≠ same shrinkage if steps differ',
               '步数不同，相同 epoch 与权重衰减的累计缩小也不同'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Per-step factor 49/50 = 0.98
    s1 = ax.show(1)
    s1.update({
        'lg1-l': {'o': 1}, 'lg1-t': {'o': 1},
        'curve': {'o': 1, 'stroke': YELLOW}, 'd0': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'With zero data gradients at η = 1/10 and λ = 1/5 (per-step δ = ηλ = 1/50), each decoupled update retains {fmt_frac(ret[1])} = {fmt_f(ret[1], 2)} of θ₀.',
                 f'零数据梯度、η = 1/10、λ = 1/5（逐步系数 δ = ηλ = 1/50）时，每次解耦更新保留 {fmt_frac(ret[1])} = {fmt_f(ret[1], 2)}。'), s1)

    # Step 2: 10 steps retain ~0.817
    sc.change(bi(f'Multiplying {fmt_frac(ret[1])} across 10 steps retains ({fmt_frac(ret[1])})¹⁰ ≈ {fmt_f(ret[10], 6)} of the starting parameter.',
                 f'连续执行 10 步后，累计保留因子为 ({fmt_frac(ret[1])})¹⁰ ≈ {fmt_f(ret[10], 6)}。'), {
        'curve': {'stroke': BLUE}, 'd0': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'd10': {'o': 1},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: 20 steps square the 10-step factor -> ~0.668
    sc.change(bi(f'Doubling the update count to 20 squares the 10-step factor, dropping retention to ({fmt_frac(ret[1])})²⁰ ≈ {fmt_f(ret[20], 6)}.',
                 f'将更新步数翻倍到 20 步，相当于把 10 步因子平方，保留比例降至 ≈ {fmt_f(ret[20], 6)}。'), {
        'd10': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'd20': {'o': 1},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('This product isolates decay when g = 0; “same epochs and same weight decay” is not enough if batch policy changes the number of updates.',
                 '该乘积在 g = 0 时单独观察衰减；若分批策略改变更新步数，“相同 epoch 与相同权重衰减”不足以保证可比。'), {
        'd20': {'fill': BLUE}, 'r3': {'fill': BLUE}, 'r4': {'fill': GREY},
        'r5': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('coupled-vs-decoupled-preconditioner', scene_coupled_vs_decoupled_preconditioner),
                 ('schedule-total-shrinkage', scene_schedule_total_shrinkage)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
