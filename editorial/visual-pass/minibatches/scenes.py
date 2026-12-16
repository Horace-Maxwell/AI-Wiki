import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('minibatches')
batch_step = ns['batch_step']
full_loss = ns['full_loss']
audit = ns['audit']
N_pop = len(ns['TARGETS'])
b_size = audit.__defaults__[1]

wr_n, wr_mean, wr_var, wr_loss = audit(theta=1, batch_size=b_size, replacement=True)
wor_n, wor_mean, wor_var, wor_loss = audit(theta=1, batch_size=b_size, replacement=False)
fpc = F(N_pop - b_size, N_pop - 1)
assert fpc == wor_var / wr_var
full_theta, full_g = batch_step(1, range(N_pop))
full_next_loss = full_loss(full_theta)

# Two-label reshuffle from article
theta0 = F(0)
g_first = theta0 - F(-1)          # +1
theta1 = theta0 - F(1, 2) * g_first  # -1/2
g_rem = theta1 - F(1)             # -3/2
g_full1 = theta1                  # -1/2


def fmt_frac(v):
    return str(v).replace('-', '−')


def fmt_f(v, n=3):
    return f'{float(v):.{n}f}'.replace('-', '−')


ORANGE = '#ffa657'
OUT = R / 'public' / 'anim' / 'minibatches'
dims = {}

# Shared colour convention across both scenes:
# BLUE = full batch / full gradient, PURPLE = with replacement (WR), TEAL = without replacement (WOR),
# WHITE = step 1 (neutral non-dim), ORANGE = reshuffle remaining grad


def scene_replacement_vs_subset_variance():
    sc = Scene(bi('Gradient variance and next loss (b = 2)',
                  'b = 2 时的梯度方差与一步期望损失'), h=320)

    # Legend
    sc.rect('lg1-b', 16, 30, 11, 11, fill=BLUE, stroke='none', rx=2, o=0)
    sc.text('lg1-t', 32, 40, bi('full (b=4)', '全批量'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('lg2-b', 112, 30, 11, 11, fill=PURPLE, stroke='none', rx=2, o=0)
    sc.text('lg2-t', 128, 40, bi('WR (16)', '放回 (16)'), size=13, color=PURPLE, weight=700, anchor='start', o=0)
    sc.rect('lg3-b', 204, 30, 11, 11, fill=TEAL, stroke='none', rx=2, o=0)
    sc.text('lg3-t', 220, 40, bi('WOR (6)', '不放回 (6)'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=72, w=162, h=124,
              xlim=(0.4, 3.6), ylim=(0.0, 3.0),
              xticks=[], yticks=[0, 1, 2, 3],
              xlabel='', ylabel='Var(ĝ)', shown=False)

    y0 = ax.Y(0.0)
    bw = 26
    cats = [
        ('1', 1, bi('full', '全批量')),
        ('2', 2, bi('WR', '放回')),
        ('3', 3, bi('WOR', '不放回')),
    ]
    for cid, xi, lbl in cats:
        cx = ax.X(xi)
        sc.line(f'xtk-{cid}', cx, y0, cx, y0 + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{cid}', cx, y0 + 17, lbl, size=13, color=GREY, weight=700, o=0)

    # Bar 1: full batch (var = 0, drawn right on y0 at zero height)
    sc.line('b-full', ax.X(1) - bw / 2, y0, ax.X(1) + bw / 2, y0, color=BLUE, sw=2.6, o=0)
    # Bar 2: WR (var = 5/2 = 2.5)
    y_wr = ax.Y(float(wr_var))
    sc.rect('b-wr', ax.X(2) - bw / 2, y_wr, bw, y0 - y_wr, fill=PURPLE, stroke=WHITE, sw=0.8, rx=2, o=0)
    # Bar 3: WOR (var = 5/3 ≈ 1.667)
    y_wor = ax.Y(float(wor_var))
    sc.rect('b-wor', ax.X(3) - bw / 2, y_wor, bw, y0 - y_wor, fill=TEAL, stroke=WHITE, sw=0.8, rx=2, o=0)

    # Right summary card
    sc.rect('card', 220, 54, 172, 168, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 306, 72, bi('θ=1, η=1/4, mean g=1', 'θ=1，η=1/4，均值 g=1'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 306, 96, bi(f'full: Var=0, L={fmt_frac(full_next_loss)}', f'全批量: 方差=0, L={fmt_frac(full_next_loss)}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 306, 122, bi(f'WR({wr_n}): Var={fmt_frac(wr_var)}', f'放回({wr_n}): 方差={fmt_frac(wr_var)}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 306, 141, f'E[L]={fmt_frac(wr_loss)}≈{fmt_f(wr_loss)}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 306, 168, bi(f'WOR({wor_n}): Var={fmt_frac(wor_var)}', f'不放回({wor_n}): 方差={fmt_frac(wor_var)}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 306, 187, f'E[L]={fmt_frac(wor_loss)}≈{fmt_f(wor_loss)}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r6', 306, 208, bi(f'FPC: (N−b)/(N−1)={fmt_frac(fpc)}', f'有限修正: {fmt_frac(fpc)}'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Unbiased ĝ still adds (η²/2)Var(ĝ) to E[L]',
               '梯度无偏仍给一步期望损失增加 (η²/2)Var(ĝ)'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Full-gradient step
    s1 = ax.show(1)
    s1.update({
        'lg1-b': {'o': 1}, 'lg1-t': {'o': 1},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'b-full': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'At θ = 1 on a = (−3, −1, 1, 3), full-batch gradient is {fmt_frac(full_g)} (Var = 0); stepping η = 1/4 gives θ′ = {fmt_frac(full_theta)} and loss {fmt_frac(full_next_loss)} ≈ {fmt_f(full_next_loss)}.',
                 f'在 a = (−3, −1, 1, 3)、θ = 1 处，全批量梯度为 {fmt_frac(full_g)}（方差 0）；η = 1/4 得 θ′ = {fmt_frac(full_theta)}，损失 {fmt_frac(full_next_loss)} ≈ {fmt_f(full_next_loss)}。'), s1)

    # Step 2: With replacement (16 draws)
    sc.change(bi(f'With replacement ({wr_n} draws, b = {b_size}), E[ĝ] = {fmt_frac(wr_mean)}, Var = V/b = {fmt_frac(wr_var)}, and expected next loss rises to {fmt_frac(wr_loss)} ≈ {fmt_f(wr_loss)}.',
                 f'放回抽样（{wr_n} 组，b = {b_size}）保持无偏 E[ĝ] = {fmt_frac(wr_mean)}，但方差为 {fmt_frac(wr_var)}，期望下步损失升至 {fmt_frac(wr_loss)} ≈ {fmt_f(wr_loss)}。'), {
        'b-full': {'stroke': BLUE}, 'r1': {'fill': BLUE},
        'lg2-b': {'o': 1}, 'lg2-t': {'o': 1},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'b-wr': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Without replacement (6 subsets)
    sc.change(bi(f'Without replacement ({wor_n} subsets) stays unbiased (E[ĝ] = {fmt_frac(wor_mean)}), scales Var by {fmt_frac(fpc)} to {fmt_frac(wor_var)}, and lowers expected loss to {fmt_frac(wor_loss)} ≈ {fmt_f(wor_loss)}.',
                 f'不放回子集（{wor_n} 组）同样无偏，有限总体修正 {fmt_frac(fpc)} 将方差降至 {fmt_frac(wor_var)}，期望损失降至 {fmt_frac(wor_loss)} ≈ {fmt_f(wor_loss)}。'), {
        'b-wr': {'fill': PURPLE}, 'r2': {'fill': PURPLE}, 'r3': {'fill': PURPLE},
        'lg3-b': {'o': 1}, 'lg3-t': {'o': 1},
        'xtk-3': {'o': 1}, 'xtl-3': {'o': 1},
        'b-wor': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW}, 'r6': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Noise adds (η²/2)Var(ĝ) to this one-step finite objective; this does not claim full-batch always wins on wall-clock time or generalization.',
                 '采样噪声给一步有限目标加上 (η²/2)Var(ĝ)；这只是单步结果，并未说明全批量在耗时或泛化上永远胜出。'), {
        'b-wor': {'fill': TEAL}, 'r4': {'fill': TEAL}, 'r5': {'fill': TEAL}, 'r6': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_reshuffling_conditional_bias():
    sc = Scene(bi('Two-label reshuffle at θ = −1/2',
                  '两标签随机重排在 θ = −1/2 处的条件梯度'), h=320)

    # Legend (WHITE for step 1 so it is distinct from dimmed-context GREY)
    sc.rect('lg1-b', 18, 30, 11, 11, fill=WHITE, stroke=GREY, sw=0.7, rx=2, o=0)
    sc.text('lg1-t', 34, 40, bi('step 1 (a=−1)', '首步 (a=−1)'), size=13, color=WHITE, weight=700, anchor='start', o=0)
    sc.rect('lg2-b', 142, 30, 11, 11, fill=BLUE, stroke='none', rx=2, o=0)
    sc.text('lg2-t', 158, 40, bi('full grad', '完整梯度'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('lg3-b', 246, 30, 11, 11, fill=ORANGE, stroke='none', rx=2, o=0)
    sc.text('lg3-t', 262, 40, bi('rem (a=1)', '剩余 (a=1)'), size=13, color=ORANGE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=72, w=162, h=124,
              xlim=(0.4, 3.6), ylim=(-1.8, 1.3),
              xticks=[], yticks=[-1.5, -1, -0.5, 0, 0.5, 1],
              xlabel='', ylabel='g', shown=False)

    y0 = ax.Y(0.0)
    sc.line('z0-h', ax.X(0.4), y0, ax.X(3.6), y0, color=DIM, sw=1.1, dash='3 3', o=0)

    y_bot = ax.Y(-1.8)
    cats = [
        ('1', 1, bi('step 1', '首步')),
        ('2', 2, bi('full', '完整')),
        ('3', 3, bi('rem', '剩余')),
    ]
    for cid, xi, lbl in cats:
        cx = ax.X(xi)
        sc.line(f'xtk-{cid}', cx, y_bot, cx, y_bot + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{cid}', cx, y_bot + 17, lbl, size=13, color=GREY, weight=700, o=0)

    bw = 26
    # Bar 1: first label -1 at theta=0 -> grad = +1
    y_g1 = ax.Y(float(g_first))
    sc.rect('b-g1', ax.X(1) - bw / 2, y_g1, bw, y0 - y_g1, fill=WHITE, stroke=GREY, sw=0.8, rx=2, o=0)
    # Bar 2: full grad at theta=-1/2 -> -1/2
    y_gf = ax.Y(float(g_full1))
    sc.rect('b-gf', ax.X(2) - bw / 2, y0, bw, y_gf - y0, fill=BLUE, stroke=WHITE, sw=0.8, rx=2, o=0)
    # Bar 3: remaining label 1 at theta=-1/2 -> -3/2
    y_gr = ax.Y(float(g_rem))
    sc.rect('b-gr', ax.X(3) - bw / 2, y0, bw, y_gr - y0, fill=ORANGE, stroke=WHITE, sw=0.8, rx=2, o=0)

    # Right summary card
    sc.rect('card', 220, 54, 172, 168, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 306, 72, bi('a = (−1, 1), η = 1/2', 'a = (−1, 1)，η = 1/2'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 306, 98, f'θ₀=0, a=−1 → g={fmt_frac(g_first)}', size=13, color=WHITE, weight=700, o=0)
    sc.text('r2', 306, 118, f'θ₁ = {fmt_frac(theta1)}', size=13, color=WHITE, weight=700, o=0)
    sc.text('r3', 306, 144, bi(f'full g(θ₁) = {fmt_frac(g_full1)}', f'完整梯度 = {fmt_frac(g_full1)}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 306, 170, bi(f'rem a=1: g = {fmt_frac(g_rem)}', f'剩余 a=1: g = {fmt_frac(g_rem)}'), size=13, color=ORANGE, weight=700, o=0)
    sc.text('r5', 306, 196, bi('Not fresh-uniform', '给定历史非新鲜均匀'), size=13, color=ORANGE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Fixed-θ unbiasedness ≠ reshuffled trajectory',
               '固定参数无偏性 ≠ 参数变化中的重排轨迹'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: First shuffled label -1 moves theta from 0 to -1/2
    s1 = ax.show(1)
    s1.update({
        'lg1-b': {'o': 1}, 'lg1-t': {'o': 1},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'z0-h': {'o': 1},
        'b-g1': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'On a = (−1, 1) starting at θ = 0 (η = 1/2), seeing shuffled label −1 first gives gradient {fmt_frac(g_first)} and moves θ to {fmt_frac(theta1)}.',
                 f'在两标签数据 a = (−1, 1) 上从 θ = 0（η = 1/2）起步，先看到标签 −1 得梯度 {fmt_frac(g_first)}，参数变为 {fmt_frac(theta1)}。'), s1)

    # Step 2: Full gradient at theta = -1/2 is -1/2
    sc.change(bi(f'At the new parameter θ = {fmt_frac(theta1)}, the full-dataset gradient over both labels (−1 and 1) is {fmt_frac(g_full1)}.',
                 f'在更新后的位置 θ = {fmt_frac(theta1)} 处，整个数据集上的完整梯度是 {fmt_frac(g_full1)}。'), {
        'b-g1': {'fill': WHITE}, 'r1': {'fill': WHITE}, 'r2': {'fill': WHITE},
        'lg2-b': {'o': 1}, 'lg2-t': {'o': 1},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'b-gf': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Remaining label is known to be 1, gradient = -3/2
    sc.change(bi(f'Conditional on having seen −1, the remaining label is known to be 1, so its gradient is {fmt_frac(g_rem)}, not a fresh uniform estimate of {fmt_frac(g_full1)}.',
                 f'给定已看过 −1 的历史，剩余标签已确定为 1，梯度为 {fmt_frac(g_rem)}，不再是完整梯度 {fmt_frac(g_full1)} 的新鲜均匀估计。'), {
        'b-gf': {'fill': BLUE}, 'r3': {'fill': BLUE},
        'lg3-b': {'o': 1}, 'lg3-t': {'o': 1},
        'xtk-3': {'o': 1}, 'xtl-3': {'o': 1},
        'b-gr': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Reshuffling is not invalid; it just means theorems assuming conditionally independent draws cannot be applied unchanged.',
                 '这不表示随机重排无效，而是不能把假设条件独立抽样的定理原封不动地套用到重排轨迹上。'), {
        'b-gr': {'fill': ORANGE}, 'r4': {'fill': ORANGE}, 'r5': {'fill': ORANGE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('replacement-vs-subset-variance', scene_replacement_vs_subset_variance),
                 ('reshuffling-conditional-bias', scene_reshuffling_conditional_bias)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
