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
g_first = theta0 - F(-1)             # +1
theta1 = theta0 - F(1, 2) * g_first  # -1/2
g_rem = theta1 - F(1)                # -3/2
g_full1 = theta1                     # -1/2


def fmt_frac(v):
    return str(v).replace('-', '−')


def fmt_f(v, n=2):
    return f'{float(v):.{n}f}'.replace('-', '−')


ORANGE = '#ffa657'
OUT = R / 'public' / 'anim' / 'minibatches'
dims = {}


def scene_replacement_vs_subset_variance():
    sc = Scene(bi('How batch sampling noise raises next loss',
                  '小批量抽样波动如何抬高下一步损失'), h=320)

    # Legend
    sc.rect('lg1-b', 16, 20, 11, 11, fill=BLUE, stroke='none', rx=2, o=0)
    sc.text('lg1-t', 31, 30, bi('all 4', '全量 4 个'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('lg2-b', 104, 20, 11, 11, fill=PURPLE, stroke='none', rx=2, o=0)
    sc.text('lg2-t', 119, 30, bi(f'with repeat ({wr_n})', f'放回抽 2 ({wr_n})'), size=13, color=PURPLE, weight=700, anchor='start', o=0)
    sc.rect('lg3-b', 244, 20, 11, 11, fill=TEAL, stroke='none', rx=2, o=0)
    sc.text('lg3-t', 259, 30, bi(f'no repeat ({wor_n})', f'不放回 ({wor_n})'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=72, w=162, h=124,
              xlim=(0.4, 3.6), ylim=(0.0, 3.0),
              xticks=[], yticks=[0, 1, 2, 3],
              xlabel='', ylabel=bi('slope spread', '斜率方差'), shown=False)

    y0 = ax.Y(0.0)
    bw = 26
    cats = [
        ('1', 1, bi('all 4', '全量')),
        ('2', 2, bi('repeat', '放回')),
        ('3', 3, bi('subset', '不放回')),
    ]
    for cid, xi, lbl in cats:
        cx = ax.X(xi)
        sc.line(f'xtk-{cid}', cx, y0, cx, y0 + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{cid}', cx, y0 + 17, lbl, size=13, color=GREY, weight=700, o=0)

    # Bar 1: full batch (var = 0)
    sc.line('b-full', ax.X(1) - bw / 2, y0, ax.X(1) + bw / 2, y0, color=BLUE, sw=2.6, o=0)
    # Bar 2: with replacement (var = 5/2 = 2.5)
    y_wr = ax.Y(float(wr_var))
    sc.rect('b-wr', ax.X(2) - bw / 2, y_wr, bw, y0 - y_wr, fill=PURPLE, stroke=WHITE, sw=0.8, rx=2, o=0)
    # Bar 3: without replacement (var = 5/3 ≈ 1.67)
    y_wor = ax.Y(float(wor_var))
    sc.rect('b-wor', ax.X(3) - bw / 2, y_wor, bw, y0 - y_wor, fill=TEAL, stroke=WHITE, sw=0.8, rx=2, o=0)

    # Right summary card
    sc.rect('card', 220, 54, 172, 168, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 306, 72, bi('θ = 1, step = 1/4', 'θ = 1，步长 = 1/4'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 306, 96, bi(f'all 4: 0, L = {fmt_frac(full_next_loss)}', f'全量: 方差 0, L = {fmt_frac(full_next_loss)}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 306, 122, bi(f'repeat ({wr_n}): spread {fmt_frac(wr_var)}', f'放回 ({wr_n} 组): 方差 {fmt_frac(wr_var)}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 306, 141, bi(f'avg L: {fmt_frac(wr_loss)} ≈ {fmt_f(wr_loss)}', f'期望损失 {fmt_frac(wr_loss)} ≈ {fmt_f(wr_loss)}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 306, 168, bi(f'no repeat ({wor_n}): spread {fmt_frac(wor_var)}', f'不放回 ({wor_n} 组): 方差 {fmt_frac(wor_var)}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 306, 187, bi(f'avg L: {fmt_frac(wor_loss)} ≈ {fmt_f(wor_loss)}', f'期望损失 {fmt_frac(wor_loss)} ≈ {fmt_f(wor_loss)}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r6', 306, 208, bi(f'no-repeat factor: {fmt_frac(fpc)}', f'不放回方差系数: {fmt_frac(fpc)}'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Unbiased batch slopes still add loss cost',
               '平均斜率无偏，抽样波动仍会增加下一步期望损失'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Full-batch step
    s1 = ax.show(1)
    s1.update({
        'lg1-b': {'o': 1}, 'lg1-t': {'o': 1},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'b-full': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'On four made-up targets at θ = 1, using all four items gives exact slope {fmt_frac(full_g)} (zero spread) and lowers loss to {fmt_frac(full_next_loss)} at step 1/4.',
                 f'在四个虚构目标、起点 θ = 1 处，全量更新斜率为 {fmt_frac(full_g)}（零波动），按步长 1/4 更新后损失降至 {fmt_frac(full_next_loss)}。'), s1)

    # Step 2: With replacement (16 ordered pairs)
    sc.change(bi(f'Drawing pairs where the same item may repeat ({wr_n} ways) keeps the average slope {fmt_frac(wr_mean)}, but spread {fmt_frac(wr_var)} lifts expected next loss to {fmt_frac(wr_loss)}.',
                 f'抽两个样本、同一个可以重复出现（共 {wr_n} 种）：平均斜率仍为 {fmt_frac(wr_mean)}，但方差 {fmt_frac(wr_var)} 使下一步期望损失升至 {fmt_frac(wr_loss)}。'), {
        'b-full': {'stroke': BLUE}, 'r1': {'fill': BLUE},
        'lg2-b': {'o': 1}, 'lg2-t': {'o': 1},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'b-wr': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Without replacement (6 subsets)
    sc.change(bi(f'Drawing pairs with no repeat ({wor_n} ways) scales the spread by {fmt_frac(fpc)}, down to {fmt_frac(wor_var)}, and expected next loss falls to {fmt_frac(wor_loss)}.',
                 f'抽两个样本、不重复（共 {wor_n} 种）：方差乘以 {fmt_frac(fpc)}，降到 {fmt_frac(wor_var)}，期望损失也随之降到 {fmt_frac(wor_loss)}。'), {
        'b-wr': {'fill': PURPLE}, 'r2': {'fill': PURPLE}, 'r3': {'fill': PURPLE},
        'lg3-b': {'o': 1}, 'lg3-t': {'o': 1},
        'xtk-3': {'o': 1}, 'xtl-3': {'o': 1},
        'b-wor': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW}, 'r6': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small one-step calculation, slope noise adds an extra loss penalty; this does not mean full batches always win in speed.',
                 '在这个单步小例子里，斜率波动会带来额外损失代价，但这并不代表全批量在训练速度或泛化上永远占优。'), {
        'b-wor': {'fill': TEAL}, 'r4': {'fill': TEAL}, 'r5': {'fill': TEAL}, 'r6': {'fill': GREY},
        'bar': {'o': 1, 'stroke': YELLOW}, 'bt': {'o': 1, 'fill': YELLOW},
    })

    return sc


def scene_reshuffling_conditional_bias():
    sc = Scene(bi('Why a shuffled second batch is not fresh',
                  '为什么随机洗牌后的下一步不再是全新抽样'), h=320)

    # Legend
    sc.rect('lg1-b', 16, 20, 11, 11, fill=WHITE, stroke=GREY, sw=0.7, rx=2, o=0)
    sc.text('lg1-t', 31, 30, bi('step 1 (−1)', '首步 (−1)'), size=13, color=WHITE, weight=700, anchor='start', o=0)
    sc.rect('lg2-b', 126, 20, 11, 11, fill=BLUE, stroke='none', rx=2, o=0)
    sc.text('lg2-t', 141, 30, bi('full slope', '全量斜率'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('lg3-b', 234, 20, 11, 11, fill=ORANGE, stroke='none', rx=2, o=0)
    sc.text('lg3-t', 249, 30, bi('leftover (+1)', '剩余 (+1)'), size=13, color=ORANGE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=72, w=162, h=124,
              xlim=(0.4, 3.6), ylim=(-1.8, 1.3),
              xticks=[], yticks=[-1.5, -1, -0.5, 0, 0.5, 1],
              xlabel='', ylabel=bi('slope', '斜率'), shown=False)

    y0 = ax.Y(0.0)
    sc.line('z0-h', ax.X(0.4), y0, ax.X(3.6), y0, color=DIM, sw=1.1, dash='3 3', o=0)

    y_bot = ax.Y(-1.8)
    cats = [
        ('1', 1, bi('step 1', '首步')),
        ('2', 2, bi('full', '全量')),
        ('3', 3, bi('left', '剩余')),
    ]
    for cid, xi, lbl in cats:
        cx = ax.X(xi)
        sc.line(f'xtk-{cid}', cx, y_bot, cx, y_bot + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{cid}', cx, y_bot + 17, lbl, size=13, color=GREY, weight=700, o=0)

    bw = 26
    # Bar 1: first label -1 at theta = 0 -> slope = +1
    y_g1 = ax.Y(float(g_first))
    sc.rect('b-g1', ax.X(1) - bw / 2, y_g1, bw, y0 - y_g1, fill=WHITE, stroke=GREY, sw=0.8, rx=2, o=0)
    # Bar 2: full slope at theta = -1/2 -> -1/2
    y_gf = ax.Y(float(g_full1))
    sc.rect('b-gf', ax.X(2) - bw / 2, y0, bw, y_gf - y0, fill=BLUE, stroke=WHITE, sw=0.8, rx=2, o=0)
    # Bar 3: leftover label +1 at theta = -1/2 -> -3/2
    y_gr = ax.Y(float(g_rem))
    sc.rect('b-gr', ax.X(3) - bw / 2, y0, bw, y_gr - y0, fill=ORANGE, stroke=WHITE, sw=0.8, rx=2, o=0)

    # Right summary card
    sc.rect('card', 220, 54, 172, 168, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 306, 72, bi('targets (−1, 1)', '两目标 (−1, 1)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 306, 98, bi(f'see −1 → slope +{fmt_frac(g_first)}', f'先看 −1 → 斜率 +{fmt_frac(g_first)}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r2', 306, 118, bi(f'moves θ to {fmt_frac(theta1)}', f'参数移至 θ = {fmt_frac(theta1)}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r3', 306, 144, bi(f'full slope: {fmt_frac(g_full1)}', f'全量斜率: {fmt_frac(g_full1)}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 306, 170, bi(f'leftover +1: {fmt_frac(g_rem)}', f'剩余 +1 斜率: {fmt_frac(g_rem)}'), size=13, color=ORANGE, weight=700, o=0)
    sc.text('r5', 306, 196, bi('fixed by history', '已被上一步锁定'), size=13, color=ORANGE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Shuffling works, yet steps are not fresh',
               '随机重排有效，但相邻步骤并非全新独立抽样'),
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
    sc.change(bi(f'Starting at θ = 0 on two made-up targets with step size one half, drawing −1 first gives slope +{fmt_frac(g_first)} and moves θ to {fmt_frac(theta1)}.',
                 f'在两个虚构目标上从 θ = 0 出发、步长取二分之一，洗牌后先遇到 −1 会算出斜率 +{fmt_frac(g_first)}，把 θ 移到 {fmt_frac(theta1)}。'), s1)

    # Step 2: Full slope at theta = -1/2 is -1/2
    sc.change(bi(f'At that updated position θ = {fmt_frac(theta1)}, averaging across both targets (−1 and +1) gives a true full-dataset slope of {fmt_frac(g_full1)}.',
                 f'在更新后的 θ = {fmt_frac(theta1)} 处，把 −1 与 +1 两个目标合起来算，真正的全量斜率是 {fmt_frac(g_full1)}。'), {
        'b-g1': {'fill': WHITE}, 'r1': {'fill': WHITE}, 'r2': {'fill': WHITE},
        'lg2-b': {'o': 1}, 'lg2-t': {'o': 1},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'b-gf': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Remaining label is forced to be +1, slope = -3/2
    sc.change(bi(f'Because −1 was already used, the leftover item must be +1, giving slope {fmt_frac(g_rem)} instead of a fresh random estimate of {fmt_frac(g_full1)}.',
                 f'由于 −1 已经用过，剩下的样本必然是 +1，其斜率固定为 {fmt_frac(g_rem)}，不再是对 {fmt_frac(g_full1)} 的全新均匀抽样。'), {
        'b-gf': {'fill': BLUE}, 'r3': {'fill': BLUE},
        'lg3-b': {'o': 1}, 'lg3-t': {'o': 1},
        'xtk-3': {'o': 1}, 'xtl-3': {'o': 1},
        'b-gr': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Shuffling is still valid, but a proof that assumes a fresh random draw at every step cannot be applied unchanged.',
                 '随机洗牌依然有效，只是不能把假设“每步都是全新随机抽样”的证明原封不动地套用。'), {
        'b-gr': {'fill': ORANGE}, 'r4': {'fill': ORANGE}, 'r5': {'fill': ORANGE},
        'bar': {'o': 1, 'stroke': YELLOW}, 'bt': {'o': 1, 'fill': YELLOW},
    })

    return sc


for name, fn in [('replacement-vs-subset-variance', scene_replacement_vs_subset_variance),
                 ('reshuffling-conditional-bias', scene_reshuffling_conditional_bias)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
