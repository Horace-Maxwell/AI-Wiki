import json, math, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('skip-connections')
evaluate = ns['evaluate']
paths = ns['paths']
chain = ns['chain']

rows_pos = chain((2, 3))
p_pos = paths(rows_pos)
d_pos = evaluate(rows_pos, 2)['input_derivative']

rows_can = chain((-1, 3))
p_can = paths(rows_can)
d_can = evaluate(rows_can, 2)['input_derivative']

# 20-block curves from ns
ks = list(range(21))
d_zero = [F(1)] + [evaluate(chain([F(0)] * k))['input_derivative'] for k in range(1, 21)]
d_half = [F(1)] + [evaluate(chain([F(1, 2)] * k))['input_derivative'] for k in range(1, 21)]
d_mhalf = [F(1)] + [evaluate(chain([F(-1, 2)] * k))['input_derivative'] for k in range(1, 21)]
step_half = d_half[1]
log_half20 = math.log10(float(d_half[-1]))
mhalf20_f = float(d_mhalf[-1])


def fmt_frac(v):
    return str(v).replace('-', '−')


def fmt_list(vals, sep=', '):
    return sep.join(fmt_frac(v) for v in vals)


def fmt_f(v, n=3):
    return f'{float(v):.{n}f}'.replace('-', '−')


OUT = R / 'public' / 'anim' / 'skip-connections'
dims = {}


def scene_two_block_path_cancellation():
    pos_en = fmt_list(p_pos, ', ')
    can_en = fmt_list(p_can, ', ')
    id_val = fmt_frac(p_can[0])

    sc = Scene(bi('Two shortcut blocks: four routes can cancel',
                  '两个跳连块的四条路线：相加仍可抵消'), h=320)

    # Legend
    sc.rect('lg1-b', 18, 30, 11, 11, fill=BLUE, stroke='none', rx=2, o=0)
    sc.text('lg1-t', 34, 40, bi('a=2, b=3', '斜率 (2, 3)'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('lg2-b', 132, 30, 11, 11, fill=PURPLE, stroke='none', rx=2, o=0)
    sc.text('lg2-t', 148, 40, bi('a=−1, b=3', '斜率 (−1, 3)'), size=13, color=PURPLE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=72, w=164, h=124,
              xlim=(0.4, 4.6), ylim=(-4.0, 7.0),
              xticks=[], yticks=[-3, 0, 3, 6],
              xlabel=bi('route', '路线'), ylabel=bi('route slope', '路线斜率'), shown=False)

    y0 = ax.Y(0.0)
    y_bot = ax.Y(-4.0)
    sc.line('z0-h', ax.X(0.4), y0, ax.X(4.6), y0, color=DIM, sw=1.1, dash='3 3', o=0)

    plabels = ['1', 'a', 'b', 'ba']
    bw = 13
    for i, lbl in enumerate(plabels):
        cx = ax.X(i + 1)
        sc.line(f'xtk-{i}', cx, y_bot, cx, y_bot + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, y_bot + 16, lbl, size=13, color=GREY, weight=700, o=0)

        vp = float(p_pos[i])
        yp = ax.Y(vp)
        sc.rect(f'bp-{i}', cx - bw - 1, yp, bw, y0 - yp, fill=BLUE, stroke=WHITE, sw=0.8, rx=2, o=0)

        vc = float(p_can[i])
        yc = ax.Y(vc)
        if vc >= 0:
            sc.rect(f'bc-{i}', cx + 1, yc, bw, y0 - yc, fill=PURPLE, stroke=WHITE, sw=0.8, rx=2, o=0)
        else:
            sc.rect(f'bc-{i}', cx + 1, y0, bw, yc - y0, fill=PURPLE, stroke=WHITE, sw=0.8, rx=2, o=0)

    # Right summary card
    sc.rect('card', 222, 54, 170, 168, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 72, '(1+b)(1+a) = 1+a+b+ba', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 96, f'a=2, b=3: {pos_en}', size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 307, 116, bi(f'total slope = {fmt_frac(d_pos)}', f'总斜率 = {fmt_frac(d_pos)}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 307, 144, f'a=−1, b=3: {can_en}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 307, 164, bi(f'total slope = {fmt_frac(d_can)}', f'总斜率 = {fmt_frac(d_can)}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 307, 192, bi(f'Pure skip route = {id_val}', f'纯跳连路线仍为 {id_val}'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 250, 368, 46, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 269,
            bi('Shortcuts do not guarantee nonzero gradients:',
               '有直通跳连并不保证梯度绝不消失：'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 287,
            bi('the pure skip stays 1, yet routes can sum to 0',
               '纯跳连路线仍为 1，但各路线之和仍可抵消为 0'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Slopes (2, 3)
    s1 = ax.show(1)
    s1.update({
        'lg1-b': {'o': 1}, 'lg1-t': {'o': 1},
        'z0-h': {'o': 1},
        'xtk-0': {'o': 1}, 'xtl-0': {'o': 1},
        'xtk-1': {'o': 1}, 'xtl-1': {'o': 1},
        'xtk-2': {'o': 1}, 'xtl-2': {'o': 1},
        'xtk-3': {'o': 1}, 'xtl-3': {'o': 1},
        'bp-0': {'o': 1, 'fill': YELLOW}, 'bp-1': {'o': 1, 'fill': YELLOW},
        'bp-2': {'o': 1, 'fill': YELLOW}, 'bp-3': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In a controlled chain of two shortcut blocks with branch slopes a = 2 and b = 3, the four routes add up to total slope {fmt_frac(d_pos)}.',
                 f'在两个跳连块串联的受控例子里，分支斜率 a = 2、b = 3 时，四条路线相加得总斜率 {fmt_frac(d_pos)}。'), s1)

    # Step 2: Slopes (-1, 3)
    sc.change(bi(f'Flipping the first branch to a = −1 while keeping b = 3 turns two routes negative, so all four routes cancel to {fmt_frac(d_can)}.',
                 f'把第一块分支改成 a = −1、保留 b = 3 后，两条路线变负，四条路线相加恰好抵消为 {fmt_frac(d_can)}。'), {
        'bp-0': {'fill': BLUE}, 'bp-1': {'fill': BLUE}, 'bp-2': {'fill': BLUE}, 'bp-3': {'fill': BLUE},
        'r1': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'lg2-b': {'o': 1}, 'lg2-t': {'o': 1},
        'bc-0': {'o': 1, 'fill': YELLOW}, 'bc-1': {'o': 1, 'fill': YELLOW},
        'bc-2': {'o': 1, 'fill': YELLOW}, 'bc-3': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: All-identity path still contributes 1
    sc.change(bi(f'Notice the pure pass-through route still carries {id_val} on its own—what vanishes is the combined sum across all four routes.',
                 f'注意全程直通的那条路线本身仍贡献 {id_val}；真正变成零的是四条路线合在一起的总和。'), {
        'bc-0': {'fill': PURPLE}, 'bc-1': {'fill': PURPLE}, 'bc-2': {'fill': PURPLE}, 'bc-3': {'fill': PURPLE},
        'r3': {'fill': PURPLE}, 'r4': {'fill': PURPLE},
        'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Pass-through shortcuts do not make zero gradients impossible: even with an unbroken skip route, parallel branches can cancel it.',
                 '直通跳连并不能从数学上杜绝零梯度：就算直通路畅通无阻，并行分支仍可能把它抵消。'), {
        'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


def scene_twenty_block_growth_and_decay():
    half20_str = fmt_f(d_half[-1], 3)
    zero20_str = fmt_frac(d_zero[-1])
    step_str = fmt_frac(step_half)

    sc = Scene(bi('Twenty shortcut blocks: hold, grow, or shrink',
                  '二十个相同跳连块：持平、放大与衰减'), h=320)

    # Legend
    sc.line('lg1-l', 16, 36, 34, 36, color=GREY, sw=2.0, dash='4 3', o=0)
    sc.text('lg1-t', 40, 40, 'a = 0', size=13, color=GREY, weight=700, anchor='start', o=0)
    sc.line('lg2-l', 98, 36, 116, 36, color=TEAL, sw=2.4, o=0)
    sc.text('lg2-t', 122, 40, 'a = 1/2', size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.line('lg3-l', 194, 36, 212, 36, color=WHITE, sw=2.4, o=0)
    sc.text('lg3-t', 218, 40, 'a = −1/2', size=13, color=WHITE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=72, w=162, h=124,
              xlim=(0.0, 20.0), ylim=(-6.5, 4.0),
              xticks=[0, 5, 10, 15, 20], yticks=[-6, -3, 0, 3],
              xlabel=bi('blocks k', '块数 k'), ylabel=bi('log₁₀', '对数'), shown=False)

    sc.line('c-zero', ax.X(0), ax.Y(0.0), ax.X(20), ax.Y(0.0), color=GREY, sw=1.8, dash='4 3', o=0)
    sc.polyline('c-half', ax.pts(ks, [math.log10(float(v)) for v in d_half]), color=TEAL, sw=2.3, o=0)
    sc.polyline('c-mhalf', ax.pts(ks, [math.log10(float(v)) for v in d_mhalf]), color=WHITE, sw=2.3, o=0)

    sc.circle('dh20', ax.X(20), ax.Y(log_half20), 4.4, fill=YELLOW, stroke=WHITE, sw=1.0, o=0)
    sc.circle('dm20', ax.X(20), ax.Y(math.log10(mhalf20_f)), 4.4, fill=YELLOW, stroke=GREY, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 220, 54, 172, 168, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 306, 72, bi('Depth k = 20: (1+a)²⁰', '深度 k = 20：(1+a)²⁰'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 306, 98, f'a=0: {zero20_str}', size=13, color=GREY, weight=700, o=0)
    sc.text('r2', 306, 126, f'a=1/2: ≈{half20_str}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 306, 154, f'a=−1/2: {fmt_frac(d_mhalf[-1])}', size=13, color=WHITE, weight=700, o=0)
    sc.text('r4', 306, 174, f'≈ {mhalf20_f:.9f}', size=13, color=WHITE, weight=700, o=0)
    sc.text('r5', 306, 202, bi('Controlled linear chain', '受控线性链示例'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 250, 368, 46, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 269,
            bi('Controlled linear examples, not measurements',
               '这是受控线性例子，不测量训练后深层模型'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 287,
            bi('of how often trained deep models do this',
               '出现各情形的频率'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: a = 0 stays at 1
    s1 = ax.show(1)
    s1.update({
        'lg1-l': {'o': 1}, 'lg1-t': {'o': 1},
        'c-zero': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'Across twenty identical shortcut blocks, branch slope a = 0 keeps end-to-end slope at (1 + 0)²⁰ = {zero20_str} at every depth.',
                 f'在二十个相同跳连块中，分支斜率 a = 0 时总斜率 (1 + 0)²⁰ 在每一层深度都保持为 {zero20_str}。'), s1)

    # Step 2: a = 1/2 grows to ~3325.257
    sc.change(bi(f'Setting a = 1/2 multiplies total slope by {step_str} at every block, climbing to ({step_str})²⁰ ≈ {half20_str}.',
                 f'令 a = 1/2，每经过一块就乘上 {step_str}，二十块后总斜率放大到 ({step_str})²⁰ ≈ {half20_str}。'), {
        'c-zero': {'stroke': GREY}, 'r1': {'fill': GREY},
        'lg2-l': {'o': 1}, 'lg2-t': {'o': 1},
        'c-half': {'o': 1, 'stroke': YELLOW}, 'dh20': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: a = -1/2 decays to 1/1048576
    sc.change(bi(f'Setting a = −1/2 halves total slope at every block, shrinking it after twenty blocks to {fmt_frac(d_mhalf[-1])} ≈ {mhalf20_f:.9f}.',
                 f'令 a = −1/2，每经过一块总斜率减半，二十块后缩小至 {fmt_frac(d_mhalf[-1])} ≈ {mhalf20_f:.9f}。'), {
        'c-half': {'stroke': TEAL}, 'dh20': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'lg3-l': {'o': 1}, 'lg3-t': {'o': 1},
        'c-mhalf': {'o': 1, 'stroke': YELLOW}, 'dm20': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Verbatim article caveat
    sc.change(bi('These are controlled linear examples, not measurements of how frequently a trained deep model behaves this way.',
                 '这是受控线性例子，不测量训练后深层模型出现各情形的频率。'), {
        'c-mhalf': {'stroke': WHITE}, 'dm20': {'fill': WHITE},
        'r3': {'fill': WHITE}, 'r4': {'fill': WHITE},
        'r5': {'o': 1},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


for name, fn in [('two-block-path-cancellation', scene_two_block_path_cancellation),
                 ('twenty-block-growth-and-decay', scene_twenty_block_growth_and_decay)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
