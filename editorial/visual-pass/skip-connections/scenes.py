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

# Shared colour convention across both scenes (one colour per meaning):
# BLUE = (a=2, b=3), PURPLE = (a=−1, b=3), TEAL = a=1/2 growth, WHITE = a=−1/2 decay, GREY dashed = a=0 baseline


def scene_two_block_path_cancellation():
    pos_en = fmt_list(p_pos, ', ')
    pos_zh = fmt_list(p_pos, '、')
    can_en = fmt_list(p_can, ', ')
    can_zh = fmt_list(p_can, '、')
    id_val = fmt_frac(p_can[0])

    sc = Scene(bi('Four path contributions: (2, 3) vs (−1, 3)',
                  '两块四条路径贡献：(2, 3) 与 (−1, 3)'), h=320)

    # Legend
    sc.rect('lg1-b', 18, 30, 11, 11, fill=BLUE, stroke='none', rx=2, o=0)
    sc.text('lg1-t', 34, 40, bi('a=2, b=3', '斜率 (2, 3)'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('lg2-b', 132, 30, 11, 11, fill=PURPLE, stroke='none', rx=2, o=0)
    sc.text('lg2-t', 148, 40, bi('a=−1, b=3', '斜率 (−1, 3)'), size=13, color=PURPLE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=72, w=164, h=124,
              xlim=(0.4, 4.6), ylim=(-4.0, 7.0),
              xticks=[], yticks=[-3, 0, 3, 6],
              xlabel=bi('path', '路径'), ylabel=bi('path term', '路径贡献'), shown=False)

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
    sc.text('r2', 307, 116, bi(f'sum = {fmt_frac(d_pos)}', f'总导数 = {fmt_frac(d_pos)}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 307, 144, f'a=−1, b=3: {can_en}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r4', 307, 164, bi(f'sum = {fmt_frac(d_can)}', f'总导数 = {fmt_frac(d_can)}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 307, 192, bi(f'Identity path still = {id_val}', f'全恒等路径仍贡献 {id_val}'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar (matches step 4 caption)
    sc.rect('bar', 16, 250, 368, 46, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 269,
            bi('Identity skips do not make vanishing',
               '有恒等跳连并非不可能梯度消失；'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 287,
            bi('gradients impossible: total derivative can cancel',
               '全恒等路径仍在，总导数仍可抵消为零'),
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
    sc.change(bi(f'For branch slopes a = 2 and b = 3, the four paths (1, a, b, ba) contribute {pos_en}, giving total derivative {fmt_frac(d_pos)}.',
                 f'分支斜率 a = 2、b = 3 时，四条路径 (1, a, b, ba) 依次贡献 {pos_zh}，总导数为 {fmt_frac(d_pos)}。'), s1)

    # Step 2: Slopes (-1, 3)
    sc.change(bi(f'For a = −1 and b = 3, the four contributions are {can_en}, which cancel to total derivative {fmt_frac(d_can)}.',
                 f'斜率改为 a = −1、b = 3 时，四项贡献为 {can_zh}，相加后总导数抵消为 {fmt_frac(d_can)}。'), {
        'bp-0': {'fill': BLUE}, 'bp-1': {'fill': BLUE}, 'bp-2': {'fill': BLUE}, 'bp-3': {'fill': BLUE},
        'r1': {'fill': BLUE}, 'r2': {'fill': BLUE},
        'lg2-b': {'o': 1}, 'lg2-t': {'o': 1},
        'bc-0': {'o': 1, 'fill': YELLOW}, 'bc-1': {'o': 1, 'fill': YELLOW},
        'bc-2': {'o': 1, 'fill': YELLOW}, 'bc-3': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: All-identity path still contributes 1
    sc.change(bi(f'The all-identity path still contributes {id_val}; it is the total derivative across all routes that vanishes.',
                 f'全恒等路径本身仍然贡献 {id_val}，被抵消为零的是全部路径相加后的总导数。'), {
        'bc-0': {'fill': PURPLE}, 'bc-1': {'fill': PURPLE}, 'bc-2': {'fill': PURPLE}, 'bc-3': {'fill': PURPLE},
        'r3': {'fill': PURPLE}, 'r4': {'fill': PURPLE},
        'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway (matches bar)
    sc.change(bi('Identity skips do not make vanishing gradients impossible: the total derivative across paths can still cancel to 0.',
                 '有恒等跳连并非不可能梯度消失：即使全恒等路径仍在，各路径总导数仍可抵消为零。'), {
        'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


def scene_twenty_block_growth_and_decay():
    half20_str = fmt_f(d_half[-1], 3)
    zero20_str = fmt_frac(d_zero[-1])
    step_str = fmt_frac(step_half)

    sc = Scene(bi('Twenty identical blocks: log₁₀((1+a)ᵏ)',
                  '二十个相同残差块：log₁₀((1+a)ᵏ) 随深度变化'), h=320)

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

    # Right summary card (uses ≈ 3325.257 matching caption)
    sc.rect('card', 220, 54, 172, 168, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 306, 72, bi('Depth k = 20: (1+a)²⁰', '深度 k = 20：(1+a)²⁰'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 306, 98, f'a=0: {zero20_str}', size=13, color=GREY, weight=700, o=0)
    sc.text('r2', 306, 126, f'a=1/2: ≈{half20_str}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 306, 154, f'a=−1/2: {fmt_frac(d_mhalf[-1])}', size=13, color=WHITE, weight=700, o=0)
    sc.text('r4', 306, 174, f'≈ {mhalf20_f:.9f}', size=13, color=WHITE, weight=700, o=0)
    sc.text('r5', 306, 202, bi('Controlled linear chain', '受控线性链示例'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar (matches step 4 verbatim article caveat, no 指数)
    sc.rect('bar', 16, 250, 368, 46, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 269,
            bi('Controlled linear examples, not measurements',
               '这是受控线性例子，不测量训练后深层模型'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 287,
            bi('of how frequently trained models behave this way',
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
    sc.change(bi(f'With twenty identical blocks, setting branch slope a = 0 preserves the derivative (1 + 0)²⁰ = {zero20_str} across all depths.',
                 f'二十个相同块中，分支斜率 a = 0 时导数 (1 + 0)²⁰ 在各深度都保持为 {zero20_str}。'), s1)

    # Step 2: a = 1/2 grows to ~3325.257 (no log10 in en!)
    sc.change(bi(f'Setting a = 1/2 multiplies the derivative by {step_str} per block, reaching ({step_str})²⁰ ≈ {half20_str}.',
                 f'令 a = 1/2，每块乘以 {step_str}，20 块后导数增至 ({step_str})²⁰ ≈ {half20_str}。'), {
        'c-zero': {'stroke': GREY}, 'r1': {'fill': GREY},
        'lg2-l': {'o': 1}, 'lg2-t': {'o': 1},
        'c-half': {'o': 1, 'stroke': YELLOW}, 'dh20': {'o': 1},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: a = -1/2 decays to 1/1048576
    sc.change(bi(f'Setting a = −1/2 halves the derivative at every block, shrinking it to {fmt_frac(d_mhalf[-1])} ≈ {mhalf20_f:.9f}.',
                 f'令 a = −1/2，每块将导数减半，20 块后衰减至 {fmt_frac(d_mhalf[-1])} ≈ {mhalf20_f:.9f}。'), {
        'c-half': {'stroke': TEAL}, 'dh20': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'lg3-l': {'o': 1}, 'lg3-t': {'o': 1},
        'c-mhalf': {'o': 1, 'stroke': YELLOW}, 'dm20': {'o': 1},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Verbatim article caveat (matches bar)
    sc.change(bi('These are controlled linear examples, not measurements of how frequently a trained deep model behaves this way.',
                 '这是受控线性例子，不测量训练后深层模型出现各情形的频率。'), {
        'c-mhalf': {'stroke': WHITE}, 'dm20': {'fill': WHITE},
        'r3': {'fill': WHITE}, 'r4': {'fill': WHITE},
        'r5': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


for name, fn in [('two-block-path-cancellation', scene_two_block_path_cancellation),
                 ('twenty-block-growth-and-decay', scene_twenty_block_growth_and_decay)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
