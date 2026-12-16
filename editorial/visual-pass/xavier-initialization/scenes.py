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


def scene_variance_compromise():
    sc = Scene(bi('Balancing 2 inputs against 6 outputs',
                  '在 2 个输入与 6 个输出之间折中'), h=320)

    # Legend
    sc.rect('lg1-b', 18, 30, 12, 12, fill=BLUE, stroke='none', rx=2, o=0)
    sc.text('lg1-t', 36, 40, bi('forward', '前向倍数'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('lg2-b', 118, 30, 12, 12, fill=PURPLE, stroke='none', rx=2, o=0)
    sc.text('lg2-t', 136, 40, bi('backward', '反向倍数'), size=13, color=PURPLE, weight=700, anchor='start', o=0)
    sc.rect('lg3-b', 228, 30, 12, 12, fill=TEAL, stroke='none', rx=2, o=0)
    sc.text('lg3-t', 246, 40, bi('average', '两者均值'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=72, w=164, h=124,
              xlim=(0.4, 3.6), ylim=(0.0, 1.75),
              xticks=[], yticks=[0, 0.5, 1, 1.5],
              xlabel='', ylabel=bi('spread scale', '方差倍数'), shown=False)

    y0 = ax.Y(0.0)
    sc.line('one-l', ax.X(0.4), ax.Y(1.0), ax.X(3.6), ax.Y(1.0), color=GREY, sw=1.2, dash='4 3', o=0)

    bars = [
        ('bf', 1, float(mf), BLUE, bi('fwd', '前向')),
        ('bb', 2, float(mb), PURPLE, bi('bwd', '反向')),
        ('ba', 3, float(m_avg), TEAL, bi('avg', '平均')),
    ]
    bw = 26
    for bid, xi, val, col, lbl in bars:
        cx = ax.X(xi)
        yv = ax.Y(val)
        sc.line(f'xtk-{bid}', cx, y0, cx, y0 + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{bid}', cx, y0 + 16, lbl, size=13, color=GREY, weight=700, o=0)
        sc.rect(bid, cx - bw / 2, yv, bw, y0 - yv, fill=col, stroke=WHITE, sw=0.8, rx=2, o=0)

    # Right summary card
    sc.rect('card', 222, 56, 170, 164, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 74, bi('2 inputs, 6 outputs', '2 个输入，6 个输出'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 98, bi(f'spread v = {fmt_frac(variance)}', f'权重方差 v = {fmt_frac(variance)}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r2', 307, 118, bi(f'std = {std:g}', f'标准差 = {std:g}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r3', 307, 140, bi(f'range ≈ ±{fmt_f(bound)}', f'抽样范围 ≈ ±{fmt_f(bound)}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r4', 307, 166, bi(f'fwd {fmt_frac(mf)}, bwd {fmt_frac(mb)}', f'前向 {fmt_frac(mf)}，反向 {fmt_frac(mb)}'),
            size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 307, 192, bi(f'average = {fmt_frac(m_avg)}', f'两者平均 = {fmt_frac(m_avg)}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Xavier sets the average of both multipliers to 1',
               'Xavier 让前向与反向方差倍数的平均值等于 1'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Variance, std, uniform bound
    s1 = ax.show(1)
    s1.update({
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'In a made-up layer with 2 inputs and 6 outputs, Xavier compromises at weight variance {fmt_frac(variance)}, drawing weights inside about ±{fmt_f(bound)}.',
                 f'在一个 2 输入、6 输出的虚构层里，Xavier 折中取权重方差 {fmt_frac(variance)}，在约 ±{fmt_f(bound)} 范围内随机抽样。'), s1)

    # Step 2: Forward 1/2 vs backward 3/2
    sc.change(bi(f'Adding two inputs scales forward spread by {fmt_frac(mf)}, while adding six outputs scales backward spread by {fmt_frac(mb)}—neither equals 1.',
                 f'正向相加两项使方差乘以 {fmt_frac(mf)}，反向相加六项使方差乘以 {fmt_frac(mb)}：两边宽度不等时，各自都不等于 1。'), {
        'r1': {'fill': GREY}, 'r2': {'fill': GREY}, 'r3': {'fill': GREY},
        'lg1-b': {'o': 1}, 'lg1-t': {'o': 1}, 'lg2-b': {'o': 1}, 'lg2-t': {'o': 1},
        'xtk-bf': {'o': 1}, 'xtl-bf': {'o': 1}, 'xtk-bb': {'o': 1}, 'xtl-bb': {'o': 1},
        'bf': {'o': 1, 'fill': YELLOW}, 'bb': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Arithmetic mean = 1
    sc.change(bi(f'Only their average hits {fmt_frac(m_avg)}; forward and backward spreads match 1 at the same time only when input and output counts match.',
                 f'只有两者的算术平均等于 {fmt_frac(m_avg)}；只有当输入数与输出数相等时，前后向倍数才会同时等于 1。'), {
        'bf': {'fill': BLUE}, 'bb': {'fill': PURPLE}, 'r4': {'fill': PURPLE},
        'lg3-b': {'o': 1}, 'lg3-t': {'o': 1},
        'xtk-ba': {'o': 1}, 'xtl-ba': {'o': 1},
        'ba': {'o': 1, 'fill': YELLOW}, 'one-l': {'o': 1, 'stroke': YELLOW},
        'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Scope caveat
    sc.change(bi('This rule balances average spread at the start under independence assumptions—it does not keep every direction at scale 1.',
                 '这条规则只是在初始独立假设下折中标量方差，并不保证每个方向拉伸都为 1 或训练全程稳定。'), {
        'ba': {'fill': TEAL}, 'one-l': {'stroke': GREY}, 'r5': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_uniform_sample_vs_sign_audit():
    sc = Scene(bi('12 random weights vs an exact coin check',
                  '12 个随机权重与精确正负号方差核对'), h=320)

    # Legend
    sc.circle('lg1-d', 24, 36, 4.2, fill=WHITE, stroke=GREY, sw=0.8, o=0)
    sc.text('lg1-t', 34, 40, bi('12 drawn weights (seed 7)', '12 个随机权重（种子 7）'), size=13, color=WHITE, weight=700, anchor='start', o=0)
    sc.line('lg2-l', 222, 36, 240, 36, color=GREY, sw=1.8, dash='4 3', o=0)
    sc.text('lg2-t', 246, 40, bi(f'±{fmt_f(bound)} limits', f'±{fmt_f(bound)} 边界'), size=13, color=GREY, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=72, w=164, h=124,
              xlim=(0.0, 12.5), ylim=(-1.05, 1.05),
              xticks=[0, 4, 8, 12], yticks=[-1, 0, 1],
              xlabel=bi('weight slot', '权重编号'), ylabel=bi('value', '权重值'), shown=False)

    sc.line('z0-h', ax.X(0.0), ax.Y(0.0), ax.X(12.5), ax.Y(0.0), color=DIM, sw=1.0, dash='3 3', o=0)
    sc.line('b-hi', ax.X(0.0), ax.Y(bound), ax.X(12.5), ax.Y(bound), color=GREY, sw=1.4, dash='4 3', o=0)
    sc.line('b-lo', ax.X(0.0), ax.Y(-bound), ax.X(12.5), ax.Y(-bound), color=GREY, sw=1.4, dash='4 3', o=0)

    for idx, val in enumerate(flat_w):
        sc.circle(f'w{idx}', ax.X(idx + 1), ax.Y(val), 4.0, fill=WHITE, stroke=GREY, sw=0.8, o=0)

    # Right summary card
    sc.rect('card', 222, 56, 170, 164, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 74, bi('Random draw vs check', '随机抽样 vs 精确核对'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 98, bi(f'limits ≈ ±{fmt_f(bound)}', f'上下界 ≈ ±{fmt_f(bound)}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r2', 307, 118, bi(f'first pair: {fmt_f(weights[0][0])}, {fmt_f(weights[0][1])}', f'前两个：{fmt_f(weights[0][0])}, {fmt_f(weights[0][1])}'),
            size=13, color=WHITE, weight=700, o=0)
    sc.text('r3', 307, 144, bi(f'±1/2 2-sum spread: {fmt_frac(var_fwd)}', f'±1/2 两项和方差：{fmt_frac(var_fwd)}'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 307, 168, bi(f'±1/2 6-sum spread: {fmt_frac(var_bwd)}', f'±1/2 六项和方差：{fmt_frac(var_bwd)}'),
            size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 307, 194, bi(f'seed 7 repeats: {"yes" if repro else "no"}', '同种子复现：完全一致'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('Test random draws for range; test math separately',
               '对随机抽样查范围与复现，对方差公式做独立精确核对'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 12 uniform entries inside +-0.866
    s1 = ax.show(1)
    s1.update({
        'lg1-d': {'o': 1}, 'lg1-t': {'o': 1}, 'lg2-l': {'o': 1}, 'lg2-t': {'o': 1},
        'z0-h': {'o': 1}, 'b-hi': {'o': 1, 'stroke': YELLOW}, 'b-lo': {'o': 1, 'stroke': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    for idx in range(12):
        s1[f'w{idx}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In this made-up test, drawing 12 uniform weights (seed 7) keeps every weight inside ±{fmt_f(bound)}, though one small draw wobbles around 1/4.',
                 f'在这个虚构核对里，用固定随机种子 7 抽出 12 个均匀权重都落在 ±{fmt_f(bound)} 内，但单次小样本方差不会刚好等于 1/4。'), s1)

    # Step 2: Exact sign-law forward variance 1/2
    s2 = {f'w{idx}': {'fill': WHITE} for idx in range(12)}
    s2.update({
        'b-hi': {'stroke': GREY}, 'b-lo': {'stroke': GREY},
        'r1': {'fill': WHITE}, 'r2': {'fill': WHITE},
        'r3': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi(f'To verify the forward formula without random wobble, test every ±1/2 coin-flip pair (also variance 1/4): two-term sums have spread {fmt_frac(var_fwd)}.',
                 f'为避开抽样波动来核对公式，穷举方差同为 1/4 的 ±1/2 正负号组合：两项和的方差恰好为 {fmt_frac(var_fwd)}。'), s2)

    # Step 3: Exact sign-law backward variance 3/2
    sc.change(bi(f'Listing every six-coin combination under that same ±1/2 test gives backward spread {fmt_frac(var_bwd)}—confirming the math with another distribution.',
                 f'再用同一套 ±1/2 正负号穷举全部六项组合，算出反向方差恰好为 {fmt_frac(var_bwd)}（验证的是公式而非均匀抽样器）。'), {
        'r3': {'fill': BLUE},
        'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Reproducibility and finite-draw caveat
    sc.change(bi('In this small setup, rerunning seed 7 reproduces the exact same 12 weights, while exact enumeration verifies the variance formulas.',
                 '在这个小实验里，重复种子 7 能一字不差复现 12 个权重，而精确穷举则单独核对了方差倍数公式。'), {
        'r4': {'fill': PURPLE},
        'r5': {'o': 1, 'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('forward-backward-variance-compromise', scene_variance_compromise),
                 ('uniform-sample-vs-exact-sign-audit', scene_uniform_sample_vs_sign_audit)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
