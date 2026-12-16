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


def scene_coupled_vs_decoupled_preconditioner():
    sc = Scene(bi('Direct shrink vs penalty in the slope',
                  '直接缩权重 vs 把惩罚混进梯度'), h=320)

    # Legend
    sc.rect('lg1-b', 16, 30, 11, 11, fill=BLUE, stroke='none', rx=2, o=0)
    sc.text('lg1-t', 32, 40, bi('direct / equal scale', '直接缩小 / 等比例'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('lg2-b', 184, 30, 11, 11, fill=PURPLE, stroke='none', rx=2, o=0)
    sc.text('lg2-t', 200, 40, bi('in-slope (4× scale)', '混入梯度（4 倍缩放）'), size=13, color=PURPLE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=46, y=72, w=162, h=124,
              xlim=(0.62, 3.38), ylim=(0.0, 0.10),
              xticks=[], yticks=[0, 0.02, 0.04, 0.06, 0.08, 0.1],
              xlabel='', ylabel=bi('2nd drop', '第 2 权重缩幅'), shown=False)

    y0 = ax.Y(0.0)
    cats = [
        ('1', 1, bi('equal', '等比')),
        ('2', 2, bi('direct', '直缩')),
        ('3', 3, bi('in-slope', '混入')),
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
    sc.rect('card', 228, 54, 164, 168, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 310, 72, bi('Start (2,−1), step 1/10', '起点 (2,−1)，步长 1/10'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 310, 96, bi(f'Equal: ({fmt_frac(res_i_d[0])}, {fmt_frac(res_i_d[1])})', f'等比：({fmt_frac(res_i_d[0])}, {fmt_frac(res_i_d[1])})'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 310, 116, bi(f'drop = {fmt_frac(shrink_i)} ({fmt_f(shrink_i, 2)})', f'缩幅 = {fmt_frac(shrink_i)}（{fmt_f(shrink_i, 2)}）'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 310, 142, bi(f'Direct (4×): {fmt_frac(res_p_d[1])}', f'直接缩（4×）：{fmt_frac(res_p_d[1])}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 310, 168, bi(f'In-slope (4×): {fmt_frac(res_p_c[1])}', f'混入梯度：{fmt_frac(res_p_c[1])}'),
            size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 310, 188, bi(f'drop {fmt_frac(shrink_pc)} (gap {fmt_frac(gap_2)})', f'缩幅 {fmt_frac(shrink_pc)}（差 {fmt_frac(gap_2)}）'),
            size=13, color=PURPLE, weight=700, o=0)
    sc.text('r6', 310, 208, bi('Fixed 4× toy check', '固定 4 倍缩放的演示'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Coordinate scaling boosts in-slope L2, not decay',
               '按坐标缩放会放大梯度内惩罚，却不影响直接衰减'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Equal scale -> coupled and decoupled match
    s1 = ax.show(1)
    s1.update({
        'lg1-b': {'o': 1}, 'lg1-t': {'o': 1},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'b1': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In this zero-slope counterexample from (2, −1), when both weights use scale 1, both decay rules shrink the second weight by {fmt_frac(shrink_i)}.',
                 f'在这个从 (2, −1) 出发的零梯度反例里，两坐标同用缩放 1 时，两种规则都把第二权重缩 {fmt_frac(shrink_i)}。'), s1)

    # Step 2: 4x scale on 2nd weight, direct decay bypasses it
    sc.change(bi(f'Now give the second weight a 4-times step multiplier: direct weight decay bypasses it and still shrinks by {fmt_frac(shrink_pd)}, to {fmt_frac(res_p_d[1])}.',
                 f'现在给第二权重配上 4 倍步长放大：直接权重衰减绕开它，依然只缩 {fmt_frac(shrink_pd)}，停在 {fmt_frac(res_p_d[1])}。'), {
        'b1': {'fill': BLUE}, 'r1': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'b2': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: 4x scale on 2nd weight, in-slope penalty quadruples shrink
    sc.change(bi(f'Adding the penalty inside the slope lets that 4-times multiplier quadruple the shrink to {fmt_frac(shrink_pc)} (reaching {fmt_frac(res_p_c[1])}, off by {fmt_frac(gap_2)}).',
                 f'若把惩罚先塞进梯度，就会被放大 4 倍而收缩 {fmt_frac(shrink_pc)}（到达 {fmt_frac(res_p_c[1])}，与直接衰减差出 {fmt_frac(gap_2)}）。'), {
        'b2': {'fill': BLUE}, 'r3': {'fill': BLUE},
        'lg2-b': {'o': 1}, 'lg2-t': {'o': 1},
        'xtk-3': {'o': 1}, 'xtl-3': {'o': 1},
        'b3': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this fixed-multiplier check (a simplified stand-in, not full Adam), scaling coordinates differently splits the two decay rules.',
                 '在这个固定缩放小例子里（简化演示而非完整 Adam），一旦各坐标步长不同，两种衰减就不再等价。'), {
        'b3': {'fill': PURPLE}, 'r4': {'fill': PURPLE}, 'r5': {'fill': PURPLE},
        'r6': {'o': 1, 'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_schedule_total_shrinkage():
    sc = Scene(bi('More update steps mean more total shrinkage',
                  '更新步数越多，累计保留的权重越少'), h=320)

    # Legend
    sc.line('lg1-l', 18, 36, 36, 36, color=BLUE, sw=2.4, o=0)
    sc.text('lg1-t', 42, 40, bi('kept share (49/50)ᵗ', '累计保留比例 (49/50)ᵗ'), size=13, color=BLUE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=44, y=72, w=152, h=124,
              xlim=(0.0, 20.0), ylim=(0.6, 1.05),
              xticks=[0, 5, 10, 15, 20], yticks=[0.6, 0.7, 0.8, 0.9, 1],
              xlabel=bi('update steps', '更新步数'), ylabel=bi('kept share', '保留比例'), shown=False)

    ts = list(range(21))
    sc.polyline('curve', ax.pts(ts, [float(r) for r in ret]), color=BLUE, sw=2.3, o=0)
    sc.circle('d0', ax.X(0), ax.Y(float(ret[0])), 4.4, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)
    sc.circle('d10', ax.X(10), ax.Y(float(ret[10])), 4.6, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)
    sc.circle('d20', ax.X(20), ax.Y(float(ret[20])), 4.6, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 222, 54, 170, 168, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 72, bi('Step 1/10, decay 1/5', '步长 1/10，衰减 1/5'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 98, bi(f'1 step: {fmt_frac(ret[1])} ({fmt_f(ret[1], 2)})', f'1 步：{fmt_frac(ret[1])}（{fmt_f(ret[1], 2)}）'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 307, 126, bi(f'10 steps: ≈ {fmt_f(ret[10])}', f'10 步：≈ {fmt_f(ret[10])}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 307, 154, bi(f'20 steps: ≈ {fmt_f(ret[20])}', f'20 步：≈ {fmt_f(ret[20])}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 307, 180, bi('20 steps = (10-step)²', '20 步比例 = 10 步的平方'), size=13, color=GREY, weight=700, o=0)
    sc.text('r5', 307, 204, bi('Zero data slope check', '零数据梯度下单独看衰减'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Same passes & decay ≠ same shrink if steps differ',
               '数据遍数与衰减率相同，步数不同时累计缩小仍不同'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Per-step factor 49/50 = 0.98
    s1 = ax.show(1)
    s1.update({
        'lg1-l': {'o': 1}, 'lg1-t': {'o': 1},
        'curve': {'o': 1, 'stroke': YELLOW}, 'd0': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'To watch decay by itself (zero data slope, step size 1/10, decay 1/5), each update multiplies the weight by {fmt_frac(ret[1])} ({fmt_f(ret[1], 2)}).',
                 f'为单独看衰减效果（零数据梯度、步长 1/10、衰减 1/5），每次更新都把权重乘以 {fmt_frac(ret[1])}（{fmt_f(ret[1], 2)}）。'), s1)

    # Step 2: 10 steps retain ~0.817
    sc.change(bi(f'Repeating that {fmt_f(ret[1], 2)} factor across 10 update steps leaves about {fmt_f(ret[10])} of the starting weight.',
                 f'连走 10 步更新，相当于连乘十次 {fmt_f(ret[1], 2)}，初始权重还剩约 {fmt_f(ret[10])}。'), {
        'curve': {'stroke': BLUE}, 'd0': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'd10': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: 20 steps square the 10-step factor -> ~0.668
    sc.change(bi(f'Doubling the run to 20 updates squares the 10-step share, dropping what remains to about {fmt_f(ret[20])}.',
                 f'把更新次数翻倍到 20 步，保留比例变成 10 步时的平方，降到约 {fmt_f(ret[20])}。'), {
        'd10': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'd20': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small zero-slope check, changing batch size changes the step count—so “same data passes and decay” still alters shrinkage.',
                 '在这个零梯度小检验里，改分批大小就会改更新步数；光让数据遍数和衰减率相同，总缩幅依然不同。'), {
        'd20': {'fill': BLUE}, 'r3': {'fill': BLUE}, 'r4': {'fill': GREY},
        'r5': {'o': 1, 'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('coupled-vs-decoupled-preconditioner', scene_coupled_vs_decoupled_preconditioner),
                 ('schedule-total-shrinkage', scene_schedule_total_shrinkage)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
