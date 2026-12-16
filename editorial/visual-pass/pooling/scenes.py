import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('pooling')
pool = ns['pool']

X_OV = [1, 3, 3, 0]
X_BD = [2, 4]
SUM_BD = sum(X_BD)
r_max = pool(X_OV, 2, 1, mode='max')
r_mean = pool(X_OV, 2, 1, mode='mean')
r_inc = pool(X_BD, 3, 1, 1, 'mean', True)
r_exc = pool(X_BD, 3, 1, 1, 'mean', False)
r_neg = pool([-4, -2], 3, 1, 1)
r_s0 = pool([0, 1, 0, 0], 2, 2)
r_s1 = pool([0, 0, 1, 0], 2, 2)

G_MAX = [float(v) for v in r_max['gradient']]
G_MEAN = [float(v) for v in r_mean['gradient']]

ORANGE = '#ffa657'
OUT = R / 'public' / 'anim' / 'pooling'
dims = {}


def sminus(s):
    return str(s).replace('-', '−')


def scene_overlap_gradients_max_vs_mean():
    sc = Scene(bi('How overlapping windows pass feedback back',
                  '滑动窗口重叠时，反馈如何往回累加'), h=318)

    # Legend: BLUE = max pooling, TEAL = mean pooling
    sc.rect('leg-m', 18, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-mt', 32, 29, bi('max (first tie wins)', '取最大值（同分取首项）'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-a', 210, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-at', 224, 29, bi('average (width 2)', '取平均值（窗口宽 2）'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=160, h=124,
              xlim=(-0.6, 3.6), ylim=(0, 2.35),
              xticks=[], yticks=[0, 1, 2],
              xlabel='', ylabel=bi('feedback to xᵢ', '传回各格的反馈'), shown=False)
    sc.text('xl-t', 128, ax.Y(0) + 34, bi('input (1, 3, 3, 0)', '输入 (1, 3, 3, 0)'), size=13, color=GREY, o=0)

    y0 = ax.Y(0)
    labels = [f'x_{i}={X_OV[i]}' for i in range(4)]
    for i in range(4):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, y0, cx, y0 + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, y0 + 16, labels[i], size=13, color=GREY, o=0)
        vm = G_MAX[i]
        va = G_MEAN[i]
        if vm > 0:
            ym = ax.Y(vm)
            sc.rect(f'bm-{i}', cx - 11, ym, 10, y0 - ym,
                    fill=BLUE, fill_opacity=0.84, stroke=BLUE, sw=1.2, rx=1, o=0)
        else:
            sc.circle(f'bm-{i}', cx - 6, y0 - 5, 3.2, fill='none', stroke=BLUE, sw=1.2, o=0)
        ya = ax.Y(va)
        sc.rect(f'ba-{i}', cx + 1, ya, 10, y0 - ya,
                fill=TEAL, fill_opacity=0.84, stroke=TEAL, sw=1.2, rx=1, o=0)

    # Right summary card
    sc.rect('card', 218, 48, 174, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 305, 66, bi('width 2, step 1', '窗口宽 2，步长 1'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 305, 90, bi(f'max out: {", ".join(str(v) for v in r_max["output"])}',
                              f'最大值输出: {", ".join(str(v) for v in r_max["output"])}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 305, 114, bi(f'max back: {", ".join(str(v) for v in r_max["gradient"])}',
                              f'最大值反馈: {", ".join(str(v) for v in r_max["gradient"])}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 305, 140, bi(f'avg out: {", ".join(str(v) for v in r_mean["output"])}',
                              f'平均值输出: {", ".join(str(v) for v in r_mean["output"])}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 305, 164, bi(f'avg back: {",".join(str(v) for v in r_mean["gradient"])}',
                              f'平均值反馈: {",".join(str(v) for v in r_mean["gradient"])}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 305, 190, bi('middle adds 2 windows', '中间两项累加两窗口'), size=13, color=WHITE, weight=700, o=0)

    # Takeaway bar
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Overlapping windows add feedback; ties need a rule',
               '重叠窗口必须把反馈相加；并列最大需先定好规则'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Max pooling
    s1 = ax.show(1)
    s1.update({
        'leg-m': {'o': 1}, 'leg-mt': {'o': 1},
        'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'bm-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('On this made-up input, a width-2 max window outputs three 3s. Giving ties to the first match sends feedback 2 to x₁ and 1 to x₂.',
                 '在这组虚构输入上，宽 2 的最大值窗口输出三个 3；同分取靠前项时，传回 x₁ 的反馈为 2，x₂ 为 1。'), s1)

    # Step 2: Mean pooling
    s2 = {'r1': {'fill': BLUE}, 'r2': {'fill': BLUE},
          'leg-a': {'o': 1}, 'leg-at': {'o': 1},
          'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}}
    for i in range(4):
        s2[f'bm-{i}'] = {'stroke': BLUE}
        s2[f'ba-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('Taking the average instead outputs (2, 3, 3/2) and splits feedback evenly—1/2 per slot in each window—see the teal bars.',
                 '改取窗口平均值时输出 (2, 3, 3/2)，每个窗口把反馈平分（每格 1/2），见青色柱。'), s2)

    # Step 3: Highlight interior overlap accumulation (x1, x2)
    s3 = {'r3': {'fill': TEAL}, 'r4': {'fill': TEAL}, 'r5': {'o': 1, 'fill': YELLOW}}
    for i in range(4):
        s3[f'ba-{i}'] = {'stroke': YELLOW if i in (1, 2) else TEAL}
        if i == 1:
            s3[f'bm-{i}'] = {'stroke': YELLOW}
    sc.change(bi('Middle slots x₁ and x₂ sit inside two overlapping windows, so their feedback adds up: 1 + 1 = 2 for max at x₁, and 1 for average at both.',
                 '中间的 x₁ 和 x₂ 同时落在两个窗口里，反馈必须相加：最大池化在 x₁ 累成 2，平均池化两处各累成 1。'), s3)

    # Step 4: Takeaway
    s4 = {'r5': {'fill': WHITE}, 'bar': {'o': 1}, 'bt': {'o': 1}}
    for i in range(4):
        s4[f'bm-{i}'] = {'stroke': BLUE}
        s4[f'ba-{i}'] = {'stroke': TEAL}
    sc.change(bi('When windows overlap, backward feedback adds rather than overwrites—and tied maximums need an explicit tie-breaking rule.',
                 '滑动窗口一旦重叠，往回传的反馈就要累加而不能覆盖；遇到并列最大还必须事先定好取舍规则。'), s4)

    return sc


def scene_boundary_divisor_and_one_pixel_shift():
    sc = Scene(bi('Edge padding rules and a one-step shift',
                  '边缘补位怎么除，以及移动一格的变化'), h=318)

    # Legend: TEAL = count padding, ORANGE = skip padding, BLUE = max checks
    sc.rect('leg-i', 16, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-it', 30, 29, bi('count pad (÷3)', '算补位 (÷3)'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('leg-e', 142, 20, 10, 10, fill=ORANGE, rx=2, o=0)
    sc.text('leg-et', 156, 29, bi('skip pad (÷2)', '不算补位 (÷2)'), size=13, color=ORANGE, weight=700, anchor='start', o=0)
    sc.rect('leg-b', 268, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-bt', 282, 29, bi('max & shift', '最大值与移动'), size=13, color=BLUE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=160, h=124,
              xlim=(-0.6, 1.6), ylim=(0, 3.4),
              xticks=[], yticks=[0, 1, 2, 3],
              xlabel='', ylabel=bi('result on (2, 4)', '(2, 4) 的结果'), shown=False)
    sc.text('xl-t', 128, ax.Y(0) + 34, bi('width 3, step 1, pad 1', '宽 3，步长 1，补 1 格'), size=13, color=GREY, o=0)

    y0 = ax.Y(0)
    cats = [bi('average', '均值'), bi('feedback', '反馈')]
    inc_vals = [float(r_inc['output'][0]), float(r_inc['gradient'][0])]
    exc_vals = [float(r_exc['output'][0]), float(r_exc['gradient'][0])]
    for i in range(2):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, y0, cx, y0 + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, y0 + 16, cats[i], size=13, color=GREY, o=0)
        yi = ax.Y(inc_vals[i])
        ye = ax.Y(exc_vals[i])
        sc.rect(f'bi-{i}', cx - 18, yi, 16, y0 - yi,
                fill=TEAL, fill_opacity=0.84, stroke=TEAL, sw=1.2, rx=2, o=0)
        sc.rect(f'be-{i}', cx + 2, ye, 16, y0 - ye,
                fill=ORANGE, fill_opacity=0.84, stroke=ORANGE, sw=1.2, rx=2, o=0)

    # Right summary card
    sc.rect('card', 218, 48, 174, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 305, 66, bi('edge & shift checks', '边缘与移动核对'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 305, 90, bi(f'÷3: avg {r_inc["output"][0]}, back {r_inc["gradient"][0]}',
                              f'除 3: 均值 {r_inc["output"][0]}, 反馈 {r_inc["gradient"][0]}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 305, 114, bi(f'÷2: avg {r_exc["output"][0]}, back {r_exc["gradient"][0]}',
                              f'除 2: 均值 {r_exc["output"][0]}, 反馈 {r_exc["gradient"][0]}'), size=13, color=ORANGE, weight=700, o=0)
    sc.text('r3', 305, 140, bi(f'max(−4,−2) → ({sminus(r_neg["output"][0])},{sminus(r_neg["output"][1])})',
                              f'负数取最大 → ({sminus(r_neg["output"][0])}, {sminus(r_neg["output"][1])})'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 305, 164, f'(0,1,0,0) → ({r_s0["output"][0]}, {r_s0["output"][1]})', size=13, color=BLUE, weight=700, o=0)
    sc.text('r5', 305, 188, f'(0,0,1,0) → ({r_s1["output"][0]}, {r_s1["output"][1]})', size=13, color=BLUE, weight=700, o=0)

    # Takeaway bar
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Edge rules change values; shifts can flip outputs',
               '边缘规则会改变数值，跨过窗口边界移一格也可能改结果'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Mean with padding counted (divisor 3)
    s1 = ax.show(1)
    s1.update({
        'leg-i': {'o': 1}, 'leg-it': {'o': 1},
        'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    for i in range(2):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'bi-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'In each three-slot edge window, counting the padded zero divides sum {SUM_BD} by 3: average {r_inc["output"][0]} and feedback {r_inc["gradient"][0]}.',
                 f'在三格边缘窗口里，若把补零那格也算进分母，总和 {SUM_BD} 除以 3：均值为 {r_inc["output"][0]}，反馈为 {r_inc["gradient"][0]}。'), s1)

    # Step 2: Mean excluding padding (divisor 2)
    s2 = {'r1': {'fill': TEAL}, 'leg-e': {'o': 1}, 'leg-et': {'o': 1}, 'r2': {'o': 1, 'fill': YELLOW}}
    for i in range(2):
        s2[f'bi-{i}'] = {'stroke': TEAL}
        s2[f'be-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Skipping the padded slot divides sum {SUM_BD} by the 2 real numbers instead, raising the average to {r_exc["output"][0]} and feedback to {r_exc["gradient"][0]}.',
                 f'若不把补位算进分母，总和 {SUM_BD} 只除以 2 个真实数值，均值升为 {r_exc["output"][0]}，反馈升为 {r_exc["gradient"][0]}。'), s2)

    # Step 3: Negative max boundary
    s3 = {'r2': {'fill': ORANGE}, 'leg-b': {'o': 1}, 'leg-bt': {'o': 1},
          'r3': {'o': 1, 'fill': YELLOW}}
    for i in range(2):
        s3[f'be-{i}'] = {'stroke': ORANGE}
    sc.change(bi(f'On negative inputs (−4, −2), max pooling ignores padded slots so the output stays {sminus(r_neg["output"][0])} instead of turning into 0.',
                 f'遇到全负输入 (−4, −2) 时，取最大值会忽略补位格，输出保持 {sminus(r_neg["output"][0])} 而不会变成 0。'), s3)

    # Step 4: One-pixel shift
    sc.change(bi(f'With width-two windows stepping by two, nudging a lone peak one spot right crosses the cut and flips output from ({r_s0["output"][0]}, {r_s0["output"][1]}) to ({r_s1["output"][0]}, {r_s1["output"][1]}).',
                 f'窗口宽二、步长二时，把单峰往右挪一格跨过分界，输出就会从 ({r_s0["output"][0]}, {r_s0["output"][1]}) 变成 ({r_s1["output"][0]}, {r_s1["output"][1]})。'), {
        'r3': {'fill': BLUE},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('How edges handle padding changes both outputs and feedback, and shifting an input across a window border can still change the summary.',
                 '边缘补位规则会同时改变输出与反馈，而输入一旦跨过窗口边界平移，汇总结果也可能跟着变。'), {
        'r4': {'fill': BLUE}, 'r5': {'fill': BLUE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('overlap-gradients-max-vs-mean', scene_overlap_gradients_max_vs_mean),
                 ('boundary-divisor-and-one-pixel-shift', scene_boundary_divisor_and_one_pixel_shift)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
