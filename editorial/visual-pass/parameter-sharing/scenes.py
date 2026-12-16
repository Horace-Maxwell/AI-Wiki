import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('parameter-sharing')
chain_loss = ns['chain_loss']
tied_step = ns['tied_step']
conflict_loss = ns['conflict_loss']

before = ns['before']
w_tied = ns['w']
grad_shared = ns['gradient']
u_copy = ns['u']
v_copy = ns['v']

pred_init = before['prediction']
loss_init = before['loss']
du0, dv0 = before['du'], before['dv']
w0 = F(int(round(float(pred_init) ** 0.5)))
lr = (w0 - w_tied) / grad_shared
loss_tied = chain_loss(w_tied, w_tied)['loss']
loss_copy = chain_loss(u_copy, v_copy)['loss']
avg_copy = (u_copy + v_copy) / 2

u_opt, v_opt = F(1), F(-1)
w_opt = F(0)
loss_untied_opt = conflict_loss(u_opt, v_opt)
loss_tied_opt = conflict_loss(w_opt, w_opt)
du_opt = w_opt - u_opt
dv_opt = w_opt - v_opt
sum_opt = du_opt + dv_opt


def fmt_frac(v):
    return str(v).replace('-', '−')


def fmt_f(v, n=3):
    return f'{float(v):.{n}f}'.replace('-', '−')


OUT = R / 'public' / 'anim' / 'parameter-sharing'
dims = {}


def scene_tied_vs_independent_step():
    lrs = fmt_frac(lr)
    loss_init_dec = f'{float(loss_init):g}'
    sc = Scene(bi('One update: two copies vs one shared weight',
                  '一次更新：两份副本与一个共享权重'), h=320)

    # Legend clear of title
    sc.rect('lg1-b', 16, 33, 11, 11, fill=WHITE, stroke=GREY, sw=0.7, rx=2, o=0)
    sc.text('lg1-t', 32, 43, bi(f'start (w={fmt_frac(w0)})', f'起点 (w={fmt_frac(w0)})'), size=13, color=WHITE, weight=700, anchor='start', o=0)
    sc.rect('lg2-b', 126, 33, 11, 11, fill=PURPLE, stroke='none', rx=2, o=0)
    sc.text('lg2-t', 142, 43, bi(f'copies ({fmt_frac(u_copy)})', f'副本 ({fmt_frac(u_copy)})'), size=13, color=PURPLE, weight=700, anchor='start', o=0)
    sc.rect('lg3-b', 252, 33, 11, 11, fill=BLUE, stroke='none', rx=2, o=0)
    sc.text('lg3-t', 268, 43, bi(f'shared ({fmt_frac(w_tied)})', f'共享 ({fmt_frac(w_tied)})'), size=13, color=BLUE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=74, w=162, h=122,
              xlim=(0.4, 3.6), ylim=(0.0, 5.0),
              xticks=[], yticks=[0, 1, 2, 3, 4, 5],
              xlabel=bi('update rule', '更新方式'), ylabel=bi('loss L', '损失 L'), shown=False)

    y0 = ax.Y(0.0)
    bw = 26
    cats = [
        ('1', 1, bi('start', '起点'), float(loss_init), WHITE, GREY),
        ('2', 2, bi('copies', '副本'), float(loss_copy), PURPLE, WHITE),
        ('3', 3, bi('shared', '共享'), float(loss_tied), BLUE, WHITE),
    ]
    for cid, xi, lbl, val, col, scol in cats:
        cx = ax.X(xi)
        yv = ax.Y(val)
        sc.line(f'xtk-{cid}', cx, y0, cx, y0 + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{cid}', cx, y0 + 16, lbl, size=13, color=GREY, weight=700, o=0)
        sc.rect(f'b-{cid}', cx - bw / 2, yv, bw, y0 - yv, fill=col, stroke=scol, sw=0.8, rx=2, o=0)

    # Right summary card
    sc.rect('card', 220, 56, 172, 168, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 306, 74, bi('output = v·u, target 1', '输出 = v·u，目标 1'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 306, 97, bi(f'start: loss {fmt_frac(loss_init)}, slopes {du0}+{dv0}',
                              f'起点：损失 {fmt_frac(loss_init)}，斜率 {du0}+{dv0}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r2', 306, 122, bi(f'copies: u=v={fmt_frac(u_copy)}', f'副本: u=v={fmt_frac(u_copy)}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 306, 141, bi(f'loss ≈ {fmt_f(loss_copy)}', f'损失 ≈ {fmt_f(loss_copy)}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 306, 168, bi(f'shared: w={fmt_frac(w_tied)} (slope {grad_shared})',
                               f'共享: w={fmt_frac(w_tied)}（斜率 {grad_shared}）'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r5', 306, 187, bi(f'loss ≈ {fmt_f(loss_tied)}', f'损失 ≈ {fmt_f(loss_tied)}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r6', 306, 210, bi(f'copies avg {fmt_frac(avg_copy)} ≠ {fmt_frac(w_tied)}',
                               f'副本平均 {fmt_frac(avg_copy)} ≠ {fmt_frac(w_tied)}'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 250, 368, 46, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 269,
            bi('A shared weight adds the slopes of every use',
               '共享权重把每处使用的斜率全部相加，'),
            size=13, color=WHITE, weight=700, o=0)
    sc.text('bt2', 200, 287,
            bi('into one update; equal separate copies do not',
               '再做一次更新；初值相同的独立副本不会这样'),
            size=13, color=WHITE, weight=700, o=0)

    # Step 1: Initial state
    s1 = ax.show(1)
    s1.update({
        'lg1-b': {'o': 1}, 'lg1-t': {'o': 1},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'b-1': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Made-up example: weight {fmt_frac(w0)} is used twice in a row. Loss is {loss_init_dec}; each use has slope {du0}.',
                 f'虚构例子：权重 {fmt_frac(w0)} 连用两次，损失为 {loss_init_dec}，每次使用的斜率都是 {du0}。'), s1)

    # Step 2: Independent equal copies
    sc.change(bi(f'Two separate copies each follow only their own slope {du0}, step {lrs}, and land at {fmt_frac(u_copy)}. The loss falls to {fmt_f(loss_copy)}.',
                 f'两个独立副本各只按自己的斜率 {du0} 走一步，步长 {lrs}，到 {fmt_frac(u_copy)}，损失降到 {fmt_f(loss_copy)}。'), {
        'b-1': {'fill': WHITE}, 'r1': {'fill': WHITE},
        'lg2-b': {'o': 1}, 'lg2-t': {'o': 1},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'b-2': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Shared parameter
    sc.change(bi(f'One shared weight adds both slopes to {grad_shared} and steps to {fmt_frac(w_tied)} (loss {fmt_f(loss_tied)}); averaging the copies ({fmt_frac(avg_copy)}) does not match it.',
                 f'真正共享的单一权重会把两处斜率累加为 {grad_shared}，一步走到 {fmt_frac(w_tied)}（损失约 {fmt_f(loss_tied)}），与平均独立副本（{fmt_frac(avg_copy)}）不同。'), {
        'b-2': {'fill': PURPLE}, 'r2': {'fill': PURPLE}, 'r3': {'fill': PURPLE},
        'lg3-b': {'o': 1}, 'lg3-t': {'o': 1},
        'xtk-3': {'o': 1}, 'xtl-3': {'o': 1},
        'b-3': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW}, 'r6': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this example, sharing adds up the slopes from every use of the weight, then makes one update.',
                 '在这个例子里，共享权重先把每处使用的斜率加起来，再做一次更新。'), {
        'b-3': {'fill': BLUE}, 'r4': {'fill': BLUE}, 'r5': {'fill': BLUE}, 'r6': {'fill': GREY},
        'bar': {'o': 1}, 'bt1': {'o': 1, 'fill': YELLOW}, 'bt2': {'o': 1, 'fill': YELLOW},
    })

    return sc


def scene_conflicting_targets_constraint():
    uv_tight = f'({fmt_frac(u_opt)},{fmt_frac(v_opt)})'
    grad_sum_str = f'{fmt_frac(du_opt)} + {fmt_frac(dv_opt)} = {fmt_frac(sum_opt)}'

    sc = Scene(bi('When two uses want opposite values',
                  '两处使用想要相反的值时'), h=320)

    sc.line('lg1-l', 16, 39, 34, 39, color=PURPLE, sw=2.0, dash='4 3', o=0)
    sc.text('lg1-t', 40, 43, bi(f'separate: best {loss_untied_opt}', f'分开：最低 {loss_untied_opt}'), size=13, color=PURPLE, weight=700, anchor='start', o=0)
    sc.line('lg2-l', 164, 39, 182, 39, color=BLUE, sw=2.4, o=0)
    sc.text('lg2-t', 188, 43, bi('shared w² + 1', '共享损失 w² + 1'), size=13, color=BLUE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=74, w=162, h=122,
              xlim=(-2.0, 2.0), ylim=(-0.3, 5.2),
              xticks=[-2, -1, 0, 1, 2], yticks=[0, 1, 2, 3, 4, 5],
              xlabel='w', ylabel=bi('loss', '损失'), shown=False)

    sc.line('ln-untied', ax.X(-2.0), ax.Y(float(loss_untied_opt)), ax.X(2.0), ax.Y(float(loss_untied_opt)),
            color=PURPLE, sw=2.0, dash='4 3', o=0)

    ws = [-2.0 + 4.0 * k / 48 for k in range(49)]
    ls = [float(conflict_loss(F(int(round(w * 24)), 24), F(int(round(w * 24)), 24))) for w in ws]
    sc.polyline('c-tied', ax.pts(ws, ls), color=BLUE, sw=2.4, o=0)
    sc.circle('d-opt', ax.X(float(w_opt)), ax.Y(float(loss_tied_opt)), 4.6, fill=BLUE, stroke=WHITE, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 220, 56, 172, 168, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 306, 74, bi('wants +1 and −1', '分别想要 1 和 −1'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 306, 100, bi(f'separate {uv_tight}: loss {loss_untied_opt}', f'分开 {uv_tight}：损失 {loss_untied_opt}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2', 306, 128, bi(f'shared w={w_opt}: loss {loss_tied_opt}', f'共享 w={w_opt}：损失 {loss_tied_opt}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 306, 154, bi(f'slopes at w={w_opt}: {grad_sum_str}', f'w={w_opt} 处斜率：{grad_sum_str}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r4', 306, 180, bi('best this model can do', '这个模型能做到的最好'), size=13, color=GREY, weight=700, o=0)
    sc.text('r5', 306, 204, bi('Not a software bug', '不是程序出错'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 250, 368, 46, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 269,
            bi('Sharing is a limit: it helps if uses are alike,',
               '共享是一种限制：各处相似时有帮助，'),
            size=13, color=WHITE, weight=700, o=0)
    sc.text('bt2', 200, 287,
            bi('but blocks the fit if they need different values',
               '各处需要不同的值时就会挡住拟合'),
            size=13, color=WHITE, weight=700, o=0)

    # Step 1: Untied optimum
    s1 = ax.show(1)
    s1.update({
        'lg1-l': {'o': 1}, 'lg1-t': {'o': 1},
        'ln-untied': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Made-up example: one use wants the value 1, the other wants −1. Two separate weights can each get their wish: loss {loss_untied_opt}.',
                 f'虚构例子：一处使用想要 1，另一处想要 −1。两个独立权重各取所需，损失为 {loss_untied_opt}。'), s1)

    # Step 2: Tied constraint
    sc.change(bi(f'Forcing both uses to share one weight w turns the curve into w² + 1, whose lowest loss is {loss_tied_opt} at w = {w_opt} (above {loss_untied_opt}).',
                 f'强制两处共用同一个权重 w 后，损失曲线变成 w² + 1，最低点在 w = {w_opt} 处停在 {loss_tied_opt}，高于 {loss_untied_opt}。'), {
        'ln-untied': {'stroke': PURPLE}, 'r1': {'fill': PURPLE},
        'lg2-l': {'o': 1}, 'lg2-t': {'o': 1},
        'c-tied': {'o': 1, 'stroke': YELLOW}, 'd-opt': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Gradient cancellation at w = 0
    sc.change(bi(f'At w = {w_opt}, one use has slope −1 and the other +1, so they cancel to {sum_opt}. The maths is right; the model is just limited.',
                 f'在 w = {w_opt} 处，一处斜率 −1、另一处 +1，相互抵消为 {sum_opt}。求导没有错，是模型被限制住了。'), {
        'c-tied': {'stroke': BLUE}, 'd-opt': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Sharing is a limit: it helps when the uses really are alike, and blocks the fit when they need different weights.',
                 '共享是一种限制：各处确实相似时有帮助，各处需要不同权重时就拟合不好。'), {
        'r3': {'fill': GREY}, 'r4': {'fill': GREY}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt1': {'o': 1, 'fill': YELLOW}, 'bt2': {'o': 1, 'fill': YELLOW},
    })

    return sc


for name, fn in [('tied-vs-independent-step', scene_tied_vs_independent_step),
                 ('conflicting-targets-constraint', scene_conflicting_targets_constraint)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
