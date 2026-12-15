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
    sc = Scene(bi('Overlapping windows: max vs mean gradients',
                  '重叠窗口：最大池化与平均池化梯度'), h=318)

    # Legend: BLUE = max pooling, TEAL = mean pooling
    sc.rect('leg-m', 24, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-mt', 38, 29, bi('max (first-max tie)', '最大池化（首值平局）'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('leg-a', 214, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-at', 228, 29, bi('mean (k = 2)', '平均池化（k = 2）'), size=13, color=TEAL, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=164, h=124,
              xlim=(-0.6, 3.6), ylim=(0, 2.35),
              xticks=[], yticks=[0, 1, 2],
              xlabel='', ylabel=bi('∂(Σy) / ∂xᵢ', '输出之和梯度'), shown=False)
    sc.text('xl-t', 130, ax.Y(0) + 34, bi('input x = (1, 3, 3, 0)', '输入 x = (1, 3, 3, 0)'), size=13, color=GREY, o=0)

    y0 = ax.Y(0)
    labels = [f'x{i}={X_OV[i]}' for i in range(4)]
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
    sc.rect('card', 222, 48, 170, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 66, bi('k = 2, stride = 1', 'k = 2, 步幅 = 1'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 90, bi(f'max out: {", ".join(str(v) for v in r_max["output"])}',
                              f'最大输出: {", ".join(str(v) for v in r_max["output"])}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 307, 114, bi(f'max grad: {", ".join(str(v) for v in r_max["gradient"])}',
                              f'最大梯度: {", ".join(str(v) for v in r_max["gradient"])}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 307, 140, bi(f'mean out: {", ".join(str(v) for v in r_mean["output"])}',
                              f'平均输出: {", ".join(str(v) for v in r_mean["output"])}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 307, 164, bi(f'mean grad: {",".join(str(v) for v in r_mean["gradient"])}',
                              f'平均梯度: {",".join(str(v) for v in r_mean["gradient"])}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 307, 190, bi('interior adds 2 windows', '内部位置累加两窗口'), size=13, color=WHITE, weight=700, o=0)

    # Takeaway bar
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Overlapping windows add gradients; ties need a rule',
               '重叠窗口须累加梯度，最大值平局需声明规则'),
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
    sc.change(bi('Max pooling on (1, 3, 3, 0) outputs (3, 3, 3). Under the first-max tie rule, x1 wins windows 0 and 1, giving gradient (0, 2, 1, 0).',
                 '对 (1, 3, 3, 0) 做最大池化输出 (3, 3, 3)。按首最大值规则，x1 赢得前两个窗口，梯度为 (0, 2, 1, 0)。'), s1)

    # Step 2: Mean pooling
    s2 = {'r1': {'fill': BLUE}, 'r2': {'fill': BLUE},
          'leg-a': {'o': 1}, 'leg-at': {'o': 1},
          'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}}
    for i in range(4):
        s2[f'bm-{i}'] = {'stroke': BLUE}
        s2[f'ba-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('Mean pooling outputs (2, 3, 3/2) and sends 1/2 to each entry of every window, giving input gradient (1/2, 1, 1, 1/2).',
                 '平均池化输出 (2, 3, 3/2)，每个窗口向两个输入各传 1/2，得到输入梯度 (1/2, 1, 1, 1/2)。'), s2)

    # Step 3: Highlight interior overlap accumulation (x1, x2)
    s3 = {'r3': {'fill': TEAL}, 'r4': {'fill': TEAL}, 'r5': {'o': 1, 'fill': YELLOW}}
    for i in range(4):
        s3[f'ba-{i}'] = {'stroke': YELLOW if i in (1, 2) else TEAL}
        if i == 1:
            s3[f'bm-{i}'] = {'stroke': YELLOW}
    sc.change(bi('Interior positions x1 and x2 belong to two windows: max accumulates 1 + 1 = 2 at x1, and mean accumulates 1/2 + 1/2 = 1 at both.',
                 '内部位置 x1 与 x2 各属两个窗口：最大池化在 x1 累加为 2，平均池化在两处各累加为 1。'), s3)

    # Step 4: Takeaway (matches bar text)
    s4 = {'r5': {'fill': WHITE}, 'bar': {'o': 1}, 'bt': {'o': 1}}
    for i in range(4):
        s4[f'bm-{i}'] = {'stroke': BLUE}
        s4[f'ba-{i}'] = {'stroke': TEAL}
    sc.change(bi('Overlapping windows must add backward contributions rather than overwrite them, and max ties require a declared subgradient rule.',
                 '重叠窗口的反向贡献必须累加而非覆盖，最大值平局还需要声明确定的次梯度规则。'), s4)

    return sc


def scene_boundary_divisor_and_one_pixel_shift():
    sc = Scene(bi('Boundary divisor rule and one-pixel shift',
                  '边界分母规则与一像素平移反例'), h=318)

    # Legend: TEAL = count padding, ORANGE = exclude padding, BLUE = max checks
    sc.rect('leg-i', 18, 20, 10, 10, fill=TEAL, rx=2, o=0)
    sc.text('leg-it', 32, 29, bi('count pad (÷3)', '计填充 (÷3)'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.rect('leg-e', 148, 20, 10, 10, fill=ORANGE, rx=2, o=0)
    sc.text('leg-et', 162, 29, bi('no pad (÷2)', '不计填充 (÷2)'), size=13, color=ORANGE, weight=700, anchor='start', o=0)
    sc.rect('leg-b', 274, 20, 10, 10, fill=BLUE, rx=2, o=0)
    sc.text('leg-bt', 288, 29, bi('max checks', '最大池化核对'), size=13, color=BLUE, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=54, w=164, h=124,
              xlim=(-0.6, 1.6), ylim=(0, 3.4),
              xticks=[], yticks=[0, 1, 2, 3],
              xlabel='', ylabel=bi('value on (2, 4)', '(2, 4) 数值'), shown=False)
    sc.text('xl-t', 130, ax.Y(0) + 34, bi('metric (k=3, s=1, p=1)', '指标（k=3, s=1, p=1）'), size=13, color=GREY, o=0)

    y0 = ax.Y(0)
    cats = [bi('output', '输出'), bi('grad', '梯度')]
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
    sc.rect('card', 222, 48, 170, 162, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 66, bi('boundary & shift', '边界与平移结果'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 90, bi(f'÷3: out {r_inc["output"][0]}, grad {r_inc["gradient"][0]}',
                              f'计填充: 输出 {r_inc["output"][0]}, 梯度 {r_inc["gradient"][0]}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 307, 114, bi(f'÷2: out {r_exc["output"][0]}, grad {r_exc["gradient"][0]}',
                              f'不计: 输出 {r_exc["output"][0]}, 梯度 {r_exc["gradient"][0]}'), size=13, color=ORANGE, weight=700, o=0)
    sc.text('r3', 307, 140, bi(f'max(−4,−2) → ({sminus(r_neg["output"][0])},{sminus(r_neg["output"][1])})',
                              f'负值最大 → ({sminus(r_neg["output"][0])}, {sminus(r_neg["output"][1])})'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 307, 164, f'(0,1,0,0) → ({r_s0["output"][0]}, {r_s0["output"][1]})', size=13, color=BLUE, weight=700, o=0)
    sc.text('r5', 307, 188, f'(0,0,1,0) → ({r_s1["output"][0]}, {r_s1["output"][1]})', size=13, color=BLUE, weight=700, o=0)

    # Takeaway bar (zh: 规则 + 可能改变输出!)
    sc.rect('bar', 16, 254, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 254 + 19 + 5,
            bi('Boundary rules change values; shifts can flip output',
               '边界规则改变数值，跨窗平移可能改变输出'),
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
    sc.change(bi(f'On (2, 4) with k = 3, stride 1, pad 1, counting padding divides {SUM_BD} by 3: outputs ({r_inc["output"][0]}, {r_inc["output"][1]}) and gradients ({r_inc["gradient"][0]}, {r_inc["gradient"][1]}).',
                 f'(2, 4) 在 k = 3、步幅 1、填充 1 下计入填充时 {SUM_BD}÷3：输出 ({r_inc["output"][0]}, {r_inc["output"][1]})，梯度 ({r_inc["gradient"][0]}, {r_inc["gradient"][1]})。'), s1)

    # Step 2: Mean excluding padding (divisor 2)
    s2 = {'r1': {'fill': TEAL}, 'leg-e': {'o': 1}, 'leg-et': {'o': 1}, 'r2': {'o': 1, 'fill': YELLOW}}
    for i in range(2):
        s2[f'bi-{i}'] = {'stroke': TEAL}
        s2[f'be-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'Excluding padding divides {SUM_BD} by 2 observed entries: outputs ({r_exc["output"][0]}, {r_exc["output"][1]}) and gradients ({r_exc["gradient"][0]}, {r_exc["gradient"][1]}).',
                 f'不计填充时按 2 个观测值相除：输出 ({r_exc["output"][0]}, {r_exc["output"][1]})，梯度 ({r_exc["gradient"][0]}, {r_exc["gradient"][1]})。'), s2)

    # Step 3: Negative max boundary ONLY (one change per step!)
    s3 = {'r2': {'fill': ORANGE}, 'leg-b': {'o': 1}, 'leg-bt': {'o': 1},
          'r3': {'o': 1, 'fill': YELLOW}}
    for i in range(2):
        s3[f'be-{i}'] = {'stroke': ORANGE}
    sc.change(bi(f'For max pooling on (−4, −2) with pad 1, omitting padded slots keeps outputs at ({sminus(r_neg["output"][0])}, {sminus(r_neg["output"][1])}) instead of 0.',
                 f'对 (−4, −2) 做填充 1 的最大池化时，略去填充位置使输出保持 ({sminus(r_neg["output"][0])}, {sminus(r_neg["output"][1])}) 而非 0。'), s3)

    # Step 4: One-pixel shift ONLY (one change per step!)
    sc.change(bi(f'With k = 2 and stride 2, a one-pixel shift across a window boundary moves max output from ({r_s0["output"][0]}, {r_s0["output"][1]}) to ({r_s1["output"][0]}, {r_s1["output"][1]}).',
                 f'在 k = 2、步幅 2 下，跨越窗口边界的一像素平移把最大池化输出从 ({r_s0["output"][0]}, {r_s0["output"][1]}) 变为 ({r_s1["output"][0]}, {r_s1["output"][1]})。'), {
        'r3': {'fill': BLUE},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway (matches bar text; zh uses 规则 + 可能改变输出!)
    sc.change(bi('Boundary divisor and padding rules change forward values and gradients, and a one-pixel shift across a window boundary can flip the output.',
                 '边界分母与填充规则会同时改变前向值与梯度，跨越窗口边界的一像素平移也可能改变输出。'), {
        'r4': {'fill': BLUE}, 'r5': {'fill': BLUE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('overlap-gradients-max-vs-mean', scene_overlap_gradients_max_vs_mean),
                 ('boundary-divisor-and-one-pixel-shift', scene_boundary_divisor_and_one_pixel_shift)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
