import json, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('xavier-initialization')
xavier_parameters = ns['xavier_parameters']
initialize = ns['initialize']
exact_sign_variance = ns['exact_sign_variance']

fan_in, fan_out = 2, 6
variance, std, bound = xavier_parameters(fan_in, fan_out)
mf = F(2 * fan_in, fan_in + fan_out)
mb = F(2 * fan_out, fan_in + fan_out)
m_avg = (mf + mb) / 2

var_fwd = exact_sign_variance(2, F(1, 2))
var_bwd = exact_sign_variance(6, F(1, 2))
weights = initialize(2, 6, 7)
flat_w = [w for row in weights for w in row]
repro = weights == initialize(2, 6, 7)


def fmt_f(v, n=3):
    return f'{v:.{n}f}'.replace('-', '−')


def fmt_frac(fr):
    if fr.denominator == 1:
        return str(fr.numerator).replace('-', '−')
    return f'{fr.numerator}/{fr.denominator}'.replace('-', '−')


OUT = R / 'public' / 'anim' / 'xavier-initialization'
dims = {}

# Shared colour convention across both scenes (one colour per meaning):
# BLUE = forward (fan-in 2), PURPLE = backward (fan-out 6), TEAL = mean compromise, WHITE = uniform draw


def scene_variance_compromise():
    sc = Scene(bi('Xavier compromise for fan-in 2, fan-out 6',
                  '两输入六输出层的 Xavier 前后向折中'), h=320)

    # Legend
    sc.rect('lg1-b', 18, 30, 12, 12, fill=BLUE, stroke='none', rx=2, o=0)
    sc.text('lg1-t', 36, 40, bi('forward', '前向倍数'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('lg2-b', 118, 30, 12, 12, fill=PURPLE, stroke='none', rx=2, o=0)
    sc.text('lg2-t', 136, 40, bi('backward', '反向倍数'), size=13, color=PURPLE, weight=700, anchor='start', o=0)
    sc.rect('lg3-b', 228, 30, 12, 12, fill=TEAL, stroke='none', rx=2, o=0)
    sc.text('lg3-t', 246, 40, bi('mean', '算术均值'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=72, w=164, h=124,
              xlim=(0.4, 3.6), ylim=(0.0, 1.75),
              xticks=[], yticks=[0, 0.5, 1, 1.5],
              xlabel='', ylabel=bi('multiplier', '方差倍数'), shown=False)

    y0 = ax.Y(0.0)
    sc.line('one-l', ax.X(0.4), ax.Y(1.0), ax.X(3.6), ax.Y(1.0), color=GREY, sw=1.2, dash='4 3', o=0)

    bars = [
        ('bf', 1, float(mf), BLUE, bi('fwd', '前向')),
        ('bb', 2, float(mb), PURPLE, bi('bwd', '反向')),
        ('ba', 3, float(m_avg), TEAL, bi('mean', '均值')),
    ]
    bw = 26
    for bid, xi, val, col, lbl in bars:
        cx = ax.X(xi)
        yv = ax.Y(val)
        sc.line(f'xtk-{bid}', cx, y0, cx, y0 + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{bid}', cx, y0 + 16, lbl, size=13, color=GREY, weight=700, o=0)
        sc.rect(bid, cx - bw / 2, yv, bw, y0 - yv, fill=col, stroke=WHITE, sw=0.8, rx=2, o=0)

    # Right summary card (v/std/bound in GREY, distinct from TEAL mean bar)
    sc.rect('card', 222, 56, 170, 164, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 74, bi('fan-in 2, fan-out 6', '输入 2，输出 6'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 98, f'v = 2/(2+6) = {fmt_frac(variance)}', size=13, color=GREY, weight=700, o=0)
    sc.text('r2', 307, 118, bi(f'std = √v = {std:g}', f'标准差 = {std:g}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r3', 307, 140, bi(f'bound ≈ {fmt_f(bound)}', f'半宽 ≈ {fmt_f(bound)}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r4', 307, 166, bi(f'fwd={fmt_frac(mf)}, bwd={fmt_frac(mb)}', f'前={fmt_frac(mf)}, 后={fmt_frac(mb)}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 307, 192, bi(f'(fwd + bwd)/2 = {fmt_frac(m_avg)}', f'算术均值 = {fmt_frac(m_avg)}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Xavier averages forward and backward multipliers to 1',
               'Xavier 将前后向方差倍数的算术均值设为 1'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Variance, std, uniform bound
    s1 = ax.show(1)
    s1.update({
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'For fan-in 2 and fan-out 6, Xavier sets variance v = {fmt_frac(variance)}, standard deviation {std:g}, and uniform bound √3/2 ≈ {fmt_f(bound)}.',
                 f'输入 2、输出 6 时，Xavier 取方差 v = {fmt_frac(variance)}、标准差 {std:g}，均匀半宽 √3/2 ≈ {fmt_f(bound)}。'), s1)

    # Step 2: Forward 1/2 vs backward 3/2 (reveal forward/backward legend and fwd/bwd ticks here)
    sc.change(bi(f'This gives forward multiplier {fmt_frac(mf)} and backward multiplier {fmt_frac(mb)}: neither equals 1 when fan counts differ.',
                 f'由此前向方差倍数为 {fmt_frac(mf)}，反向倍数为 {fmt_frac(mb)}：宽度不等时两者各自都不等于 1。'), {
        'r1': {'fill': GREY}, 'r2': {'fill': GREY}, 'r3': {'fill': GREY},
        'lg1-b': {'o': 1}, 'lg1-t': {'o': 1}, 'lg2-b': {'o': 1}, 'lg2-t': {'o': 1},
        'xtk-bf': {'o': 1}, 'xtl-bf': {'o': 1}, 'xtk-bb': {'o': 1}, 'xtl-bb': {'o': 1},
        'bf': {'o': 1, 'fill': YELLOW}, 'bb': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Arithmetic mean = 1 (reveal dashed y=1 line, mean legend, and mean axis tick/label here)
    sc.change(bi(f'Only their arithmetic mean equals {fmt_frac(m_avg)}; equal fan counts are the special case where both match 1.',
                 f'只有它们的算术均值等于 {fmt_frac(m_avg)}；输入输出宽度相等时两者才同时为 1。'), {
        'bf': {'fill': BLUE}, 'bb': {'fill': PURPLE}, 'r4': {'fill': PURPLE},
        'lg3-b': {'o': 1}, 'lg3-t': {'o': 1},
        'xtk-ba': {'o': 1}, 'xtl-ba': {'o': 1},
        'ba': {'o': 1, 'fill': YELLOW}, 'one-l': {'o': 1, 'stroke': YELLOW},
        'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Scope caveat
    sc.change(bi('This preserves scalar variance under independence assumptions; it does not make every singular value 1 or guarantee well-conditioned optimization.',
                 '推导保持独立假设下的标量方差，不保证每个奇异值为 1，也不保证优化必然条件良好。'), {
        'ba': {'fill': TEAL}, 'one-l': {'stroke': GREY}, 'r5': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_uniform_sample_vs_sign_audit():
    sc = Scene(bi('Uniform 6×2 draw vs exact sign-law audit',
                  '6×2 均匀抽样与独立精确符号分布矩核对'), h=320)

    # Legend (WHITE for uniform draw so TEAL stays exclusively for mean in figure 1)
    sc.circle('lg1-d', 24, 36, 4.2, fill=WHITE, stroke=GREY, sw=0.8, o=0)
    sc.text('lg1-t', 34, 40, bi('U[−a, a] draw (seed 7)', '均匀抽样 (seed=7)'), size=13, color=WHITE, weight=700, anchor='start', o=0)
    sc.line('lg2-l', 200, 36, 218, 36, color=GREY, sw=1.8, dash='4 3', o=0)
    sc.text('lg2-t', 224, 40, bi('±√3/2 bounds', '±√3/2 边界'), size=13, color=GREY, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=72, w=164, h=124,
              xlim=(0.0, 12.5), ylim=(-1.05, 1.05),
              xticks=[0, 4, 8, 12], yticks=[-1, 0, 1],
              xlabel=bi('entry', '权重序号'), ylabel='wᵢⱼ', shown=False)

    sc.line('z0-h', ax.X(0.0), ax.Y(0.0), ax.X(12.5), ax.Y(0.0), color=DIM, sw=1.0, dash='3 3', o=0)
    sc.line('b-hi', ax.X(0.0), ax.Y(bound), ax.X(12.5), ax.Y(bound), color=GREY, sw=1.4, dash='4 3', o=0)
    sc.line('b-lo', ax.X(0.0), ax.Y(-bound), ax.X(12.5), ax.Y(-bound), color=GREY, sw=1.4, dash='4 3', o=0)

    for idx, val in enumerate(flat_w):
        sc.circle(f'w{idx}', ax.X(idx + 1), ax.Y(val), 4.0, fill=WHITE, stroke=GREY, sw=0.8, o=0)

    # Right summary card
    sc.rect('card', 222, 56, 170, 164, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 74, bi('6×2 draw & audit', '抽样与符号核对'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 98, bi(f'bounds ≈ ±{fmt_f(bound)}', f'边界 ≈ ±{fmt_f(bound)}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r2', 307, 118, bi(f'row0≈{fmt_f(weights[0][0])},{fmt_f(weights[0][1])}', f'首行≈{fmt_f(weights[0][0])},{fmt_f(weights[0][1])}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r3', 307, 144, bi(f'sign 2-term Var={fmt_frac(var_fwd)}', f'符号前向 2 项 Var={fmt_frac(var_fwd)}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 307, 168, bi(f'sign 6-term Var={fmt_frac(var_bwd)}', f'符号反向 6 项 Var={fmt_frac(var_bwd)}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 307, 194, bi(f'same seed: {"yes" if repro else "no"}', '同种子可复现: 是'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Separate finite sampling checks from exact audit',
               '有限抽样检验与精确符号矩核对各自验证不同性质'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 12 uniform entries inside +-sqrt(3)/2
    s1 = ax.show(1)
    s1.update({
        'lg1-d': {'o': 1}, 'lg1-t': {'o': 1}, 'lg2-l': {'o': 1}, 'lg2-t': {'o': 1},
        'z0-h': {'o': 1}, 'b-hi': {'o': 1, 'stroke': YELLOW}, 'b-lo': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    for idx in range(12):
        s1[f'w{idx}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'initialize(2, 6, 7) draws 12 entries inside ±√3/2 ≈ ±{fmt_f(bound)}; row 0 is ≈ ({fmt_f(weights[0][0])}, {fmt_f(weights[0][1])}).',
                 f'initialize(2, 6, 7) 生成的 12 个权重全落在 ±√3/2 ≈ ±{fmt_f(bound)} 内，首行约 ({fmt_f(weights[0][0])}, {fmt_f(weights[0][1])})。'), s1)

    # Step 2: Exact sign-law forward variance 1/2
    s2 = {f'w{idx}': {'fill': WHITE} for idx in range(12)}
    s2.update({
        'b-hi': {'stroke': GREY}, 'b-lo': {'stroke': GREY},
        'r1': {'fill': WHITE}, 'r2': {'fill': WHITE},
        'r3': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'To check moments exactly, a separate ±1/2 sign law enumerates 2-term sums and confirms forward variance {fmt_frac(var_fwd)}.',
                 f'为精确核对矩，独立的 ±1/2 符号分布穷举两项和，验证前向方差恰好为 {fmt_frac(var_fwd)}。'), s2)

    # Step 3: Exact sign-law backward variance 3/2
    sc.change(bi(f'Enumerating 6-term sums under the same ±1/2 sign law confirms backward variance {fmt_frac(var_bwd)} (same variance 1/4, not the uniform sampler).',
                 f'同一 ±1/2 符号分布穷举六项和，验证反向方差恰好为 {fmt_frac(var_bwd)}（方差同为 1/4，但非均匀采样器）。'), {
        'r3': {'fill': BLUE},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Reproducibility and finite-draw caveat
    sc.change(bi('Repeating seed 7 reproduces the matrix identically, while one 12-entry draw is not forced to equal exact population variance 1/4.',
                 '重复种子 7 可精确复现同一矩阵，但单次 12 元素抽样不会强求恰好等于总体方差 1/4。'), {
        'r4': {'fill': PURPLE},
        'r5': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('forward-backward-variance-compromise', scene_variance_compromise),
                 ('uniform-sample-vs-exact-sign-audit', scene_uniform_sample_vs_sign_audit)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
