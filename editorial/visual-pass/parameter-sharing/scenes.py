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

# Shared colour convention across both scenes (one colour per meaning):
# WHITE = initial w=2, PURPLE = untied / independent copies, BLUE = tied / shared parameter


def scene_tied_vs_independent_step():
    lrs = fmt_frac(lr)
    loss_init_dec = f'{float(loss_init):g}'
    sc = Scene(bi(f'One η = {lrs} step: copies vs tied parameter',
                  f'步长 η = {lrs} 更新一步：独立副本与共享参数'), h=320)

    # Legend
    sc.rect('lg1-b', 16, 30, 11, 11, fill=WHITE, stroke=GREY, sw=0.7, rx=2, o=0)
    sc.text('lg1-t', 32, 40, bi(f'start (w={fmt_frac(w0)})', f'初始 (w={fmt_frac(w0)})'), size=13, color=WHITE, weight=700, anchor='start', o=0)
    sc.rect('lg2-b', 124, 30, 11, 11, fill=PURPLE, stroke='none', rx=2, o=0)
    sc.text('lg2-t', 140, 40, bi(f'copies ({fmt_frac(u_copy)})', f'副本 ({fmt_frac(u_copy)})'), size=13, color=PURPLE, weight=700, anchor='start', o=0)
    sc.rect('lg3-b', 246, 30, 11, 11, fill=BLUE, stroke='none', rx=2, o=0)
    sc.text('lg3-t', 262, 40, bi(f'tied ({fmt_frac(w_tied)})', f'共享 ({fmt_frac(w_tied)})'), size=13, color=BLUE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=72, w=162, h=124,
              xlim=(0.4, 3.6), ylim=(0.0, 5.0),
              xticks=[], yticks=[0, 1, 2, 3, 4, 5],
              xlabel=bi('update rule', '更新方式'), ylabel=bi('loss L', '损失 L'), shown=False)

    y0 = ax.Y(0.0)
    bw = 26
    cats = [
        ('1', 1, bi('start', '初始'), float(loss_init), WHITE, GREY),
        ('2', 2, bi('copies', '副本'), float(loss_copy), PURPLE, WHITE),
        ('3', 3, bi('tied', '共享'), float(loss_tied), BLUE, WHITE),
    ]
    for cid, xi, lbl, val, col, scol in cats:
        cx = ax.X(xi)
        yv = ax.Y(val)
        sc.line(f'xtk-{cid}', cx, y0, cx, y0 + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{cid}', cx, y0 + 16, lbl, size=13, color=GREY, weight=700, o=0)
        sc.rect(f'b-{cid}', cx - bw / 2, yv, bw, y0 - yv, fill=col, stroke=scol, sw=0.8, rx=2, o=0)

    # Right summary card
    sc.rect('card', 220, 54, 172, 168, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 306, 72, bi('pred = vu, target = 1', '预测 vu，目标 = 1'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 306, 95, bi(f'w={fmt_frac(w0)}: L={fmt_frac(loss_init)}, g={du0}+{dv0}', f'初始 L={fmt_frac(loss_init)}, 梯度 {du0}+{dv0}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r2', 306, 120, bi(f'copies: u=v={fmt_frac(u_copy)}', f'副本: u=v={fmt_frac(u_copy)}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 306, 139, f'L={fmt_frac(loss_copy)}≈{fmt_f(loss_copy)}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 306, 166, bi(f'tied: w={fmt_frac(w_tied)} (g={grad_shared})', f'共享: w={fmt_frac(w_tied)} (g={grad_shared})'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r5', 306, 185, f'L={fmt_frac(loss_tied)}≈{fmt_f(loss_tied)}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r6', 306, 208, bi(f'Avg {fmt_frac(avg_copy)} ≠ {fmt_frac(w_tied)}', f'平均副本 {fmt_frac(avg_copy)} ≠ {fmt_frac(w_tied)}'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar (matches step 4 caption)
    sc.rect('bar', 16, 250, 368, 46, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 269,
            bi('Tied sharing sums all use gradients onto one',
               '共享参数把各次使用梯度累加到一个参数上；'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 287,
            bi('parameter; independent equal copies do not',
               '初始相等的独立副本不会这样做'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Initial state
    s1 = ax.show(1)
    s1.update({
        'lg1-b': {'o': 1}, 'lg1-t': {'o': 1},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'b-1': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'At u = v = w = {fmt_frac(w0)} (x = 1, target = 1), prediction is {fmt_frac(pred_init)}, loss is {fmt_frac(loss_init)} = {loss_init_dec}, and each use contributes gradient {du0}.',
                 f'在 u = v = w = {fmt_frac(w0)}（x = 1、目标 1）处，预测为 {fmt_frac(pred_init)}，损失为 {fmt_frac(loss_init)} = {loss_init_dec}，两次使用各贡献梯度 {du0}。'), s1)

    # Step 2: Independent equal copies
    sc.change(bi(f'Updating two independent copies with their own gradient {du0} at η = {lrs} gives u = v = {fmt_frac(u_copy)} and loss {fmt_frac(loss_copy)} ≈ {fmt_f(loss_copy)}.',
                 f'两个独立副本各按自身梯度 {du0} 以 η = {lrs} 更新，得 u = v = {fmt_frac(u_copy)}，损失 {fmt_frac(loss_copy)} ≈ {fmt_f(loss_copy)}。'), {
        'b-1': {'fill': WHITE}, 'r1': {'fill': WHITE},
        'lg2-b': {'o': 1}, 'lg2-t': {'o': 1},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'b-2': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Tied parameter
    sc.change(bi(f'One tied parameter sums both gradients to {grad_shared}, moving to w = {fmt_frac(w_tied)} with loss {fmt_frac(loss_tied)} ≈ {fmt_f(loss_tied)}; averaging copies ({fmt_frac(avg_copy)}) does not recover {fmt_frac(w_tied)}.',
                 f'共享参数把两项梯度相加得 {grad_shared}，更新至 w = {fmt_frac(w_tied)}、损失 {fmt_frac(loss_tied)} ≈ {fmt_f(loss_tied)}；事后平均副本 ({fmt_frac(avg_copy)}) 也得不到 {fmt_frac(w_tied)}。'), {
        'b-2': {'fill': PURPLE}, 'r2': {'fill': PURPLE}, 'r3': {'fill': PURPLE},
        'lg3-b': {'o': 1}, 'lg3-t': {'o': 1},
        'xtk-3': {'o': 1}, 'xtl-3': {'o': 1},
        'b-3': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW}, 'r6': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway (matches bar)
    sc.change(bi('Tied sharing sums all use gradients evaluated at the same forward state onto one parameter; independent equal copies do not.',
                 '共享参数在同一前向状态求值并把各次使用梯度累加到一个参数上；初始相等的独立副本不会这样做。'), {
        'b-3': {'fill': BLUE}, 'r4': {'fill': BLUE}, 'r5': {'fill': BLUE}, 'r6': {'fill': GREY},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


def scene_conflicting_targets_constraint():
    uv_str = f'({fmt_frac(u_opt)}, {fmt_frac(v_opt)})'
    uv_tight = f'({fmt_frac(u_opt)},{fmt_frac(v_opt)})'
    grad_sum_str = f'{fmt_frac(du_opt)} + {fmt_frac(dv_opt)} = {fmt_frac(sum_opt)}'

    sc = Scene(bi('Conflicting targets: tied L(w, w) vs untied min',
                  '冲突目标：绑定损失 L(w, w) 与未绑定最小值'), h=320)

    # Legend (BLUE = tied, PURPLE = untied)
    sc.line('lg1-l', 16, 36, 34, 36, color=PURPLE, sw=2.0, dash='4 3', o=0)
    sc.text('lg1-t', 40, 40, bi(f'untied min = {loss_untied_opt}', f'未绑定最小 = {loss_untied_opt}'), size=13, color=PURPLE, weight=700, anchor='start', o=0)
    sc.line('lg2-l', 164, 36, 182, 36, color=BLUE, sw=2.4, o=0)
    sc.text('lg2-t', 188, 40, bi('tied L(w,w) = w²+1', '绑定 L(w,w)=w²+1'), size=13, color=BLUE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=72, w=162, h=124,
              xlim=(-2.0, 2.0), ylim=(-0.3, 5.2),
              xticks=[-2, -1, 0, 1, 2], yticks=[0, 1, 2, 3, 4, 5],
              xlabel='w', ylabel=bi('loss', '损失'), shown=False)

    sc.line('ln-untied', ax.X(-2.0), ax.Y(float(loss_untied_opt)), ax.X(2.0), ax.Y(float(loss_untied_opt)),
            color=PURPLE, sw=2.0, dash='4 3', o=0)

    ws = [-2.0 + 4.0 * k / 48 for k in range(49)]
    ls = [float(conflict_loss(F(int(round(w * 24)), 24), F(int(round(w * 24)), 24))) for w in ws]
    sc.polyline('c-tied', ax.pts(ws, ls), color=BLUE, sw=2.4, o=0)
    sc.circle('d-opt', ax.X(float(w_opt)), ax.Y(float(loss_tied_opt)), 4.6, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 220, 54, 172, 168, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 306, 72, '½[(u−1)² + (v+1)²]', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 306, 98, bi(f'untied {uv_tight}: L={loss_untied_opt}', f'未绑定 {uv_tight}: L={loss_untied_opt}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2', 306, 126, bi(f'tied w={w_opt}: L={loss_tied_opt}', f'绑定 w={w_opt}: L={loss_tied_opt}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 306, 152, bi(f'at w={w_opt}: {grad_sum_str}', f'w={w_opt} 梯度: {grad_sum_str}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r4', 306, 178, bi('Constrained optimum', '受约束模型的正确最优'), size=13, color=GREY, weight=700, o=0)
    sc.text('r5', 306, 202, bi('Not a software failure', '不是软件故障'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar (matches step 4 caption)
    sc.rect('bar', 16, 250, 368, 46, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 269,
            bi('Sharing reduces degrees of freedom: it can encode',
               '共享减少自由度，既可表达有用的归纳假设，'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 287,
            bi('an assumption or block fitting distinct targets',
               '也可能阻止模型拟合需不同参数的关系'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Untied optimum
    s1 = ax.show(1)
    s1.update({
        'lg1-l': {'o': 1}, 'lg1-t': {'o': 1},
        'ln-untied': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'For conflicting targets L(u, v) = ½[(u − 1)² + (v + 1)²], two untied parameters choose {uv_str} and reach loss {loss_untied_opt}.',
                 f'面对冲突目标 L(u, v) = ½[(u − 1)² + (v + 1)²]，两个未绑定参数可选 {uv_str} 使损失降至 {loss_untied_opt}。'), s1)

    # Step 2: Tied constraint
    sc.change(bi(f'Tying u = v = w restricts the objective to L(w, w) = w² + 1, whose minimum is {loss_tied_opt} at w = {w_opt} — strictly above {loss_untied_opt}.',
                 f'将 u = v = w 绑定后，目标变为 L(w, w) = w² + 1，最小值在 w = {w_opt} 处为 {loss_tied_opt}，严格高于 {loss_untied_opt}。'), {
        'ln-untied': {'stroke': PURPLE}, 'r1': {'fill': PURPLE},
        'lg2-l': {'o': 1}, 'lg2-t': {'o': 1},
        'c-tied': {'o': 1, 'stroke': YELLOW}, 'd-opt': {'o': 1},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Gradient cancellation at w = 0
    sc.change(bi(f'At w = {w_opt}, the two use gradients {fmt_frac(du_opt)} and +{fmt_frac(dv_opt)} cancel ({grad_sum_str}): this is correct differentiation of a constrained model, not a software failure.',
                 f'在 w = {w_opt} 处两项贡献 {fmt_frac(du_opt)} 与 +{fmt_frac(dv_opt)} 抵消（{grad_sum_str}）；这是在正确求受约束模型的导数，不是软件故障。'), {
        'c-tied': {'stroke': BLUE}, 'd-opt': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway (matches bar)
    sc.change(bi('Sharing reduces degrees of freedom and can express a useful inductive assumption, or prevent fitting relationships that require different parameters.',
                 '共享减少自由度，既可以表达有用的归纳假设，也可能阻止模型拟合本来需要不同参数的关系。'), {
        'r3': {'fill': GREY}, 'r4': {'fill': GREY}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


for name, fn in [('tied-vs-independent-step', scene_tied_vs_independent_step),
                 ('conflicting-targets-constraint', scene_conflicting_targets_constraint)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
