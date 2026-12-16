import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('jacobian')

sensor = ns['sensor']
sensor_jacobian = ns['sensor_jacobian']
matvec = ns['matvec']

x0 = ns['x']            # [1., 2.]
J = ns['j']             # [[2, 1], [2, 1], [cos(1), 0]]
v = ns['v']             # [0.2, -0.1]
g = ns['g']             # [2., -1., 0.]
pullback = ns['pullback']  # [2., 1.]

f0 = sensor(x0)
f1 = sensor([x0[0] + v[0], x0[1] + v[1]])
actual = [f1[i] - f0[i] for i in range(3)]
linear = matvec(J, v)
rem = [actual[i] - linear[i] for i in range(3)]
dot_fwd = sum(a * b for a, b in zip(g, linear))
dot_rev = sum(a * b for a, b in zip(pullback, v))

OUT = R / 'public' / 'anim' / 'jacobian'
dims = {}


def scene_jacobian_local_step():
    sc = Scene(bi('Predicting how 3 readings respond to 2 knobs',
                  '用一张斜率表预测两旋钮对三读数的影响'), h=308)

    # 3x2 Jacobian table on the left
    jx0, jy0, cw, ch = 44, 78, 56, 34
    sc.text('hJ', jx0 + cw - 2, jy0 - 22, bi('Slopes J (3×2)', '斜率表 J (3×2)'), size=13, color=BLUE, weight=700, o=0)
    sc.text('ca', jx0 + cw / 2 - 2, jy0 - 5, bi('knob a', '旋钮 a'), size=13, color=GREY, o=0)
    sc.text('cb', jx0 + 1.5 * cw - 2, jy0 - 5, bi('knob b', '旋钮 b'), size=13, color=GREY, o=0)

    j_txt = [[f'{J[0][0]:g}', f'{J[0][1]:g}'],
             [f'{J[1][0]:g}', f'{J[1][1]:g}'],
             [f'{J[2][0]:.2f}', f'{J[2][1]:g}']]
    row_lbls = ['f₁', 'f₂', 'f₃']
    j_ids = ['hJ', 'ca', 'cb']
    for i in range(3):
        yy = jy0 + i * ch
        sc.text(f'rl-{i}', 24, yy + ch / 2 + 4, row_lbls[i], size=13, color=GREY, weight=700, o=0)
        j_ids.append(f'rl-{i}')
        for j in range(2):
            bid, tid = f'jb-{i}-{j}', f'jt-{i}-{j}'
            sc.rect(bid, jx0 + j * cw, yy, cw - 4, ch - 4,
                    fill='#172136', stroke=BLUE, sw=1.3, rx=5, o=0)
            sc.text(tid, jx0 + j * cw + (cw - 4) / 2, yy + (ch - 4) / 2 + 5,
                    j_txt[i][j], size=13, color=WHITE, weight=700, o=0)
            j_ids.extend([bid, tid])

    # Input step h = (0.2, -0.1)
    hx0, hy0 = 174, 95
    sc.text('mul', 163, 130, '×', size=16, color=WHITE, weight=700, o=0)
    sc.text('hH', hx0 + 25, hy0 - 10, bi('nudge h', '微调 h'), size=13, color=BLUE, weight=700, o=0)
    h_ids = ['mul', 'hH']
    for i in range(2):
        yy = hy0 + i * ch
        bid, tid = f'hb-{i}', f'ht-{i}'
        sc.rect(bid, hx0, yy, 50, ch - 4, fill='#172136', stroke=BLUE, sw=1.3, rx=5, o=0)
        sc.text(tid, hx0 + 25, yy + (ch - 4) / 2 + 5, f'{v[i]:g}', size=13, color=WHITE, weight=700, o=0)
        h_ids.extend([bid, tid])

    # Linear prediction J h
    px0 = 246
    sc.text('eq', 235, 130, '=', size=16, color=WHITE, weight=700, o=0)
    sc.text('hP', px0 + 30, jy0 - 16, bi('Linear J·h', '线性预测'), size=13, color=TEAL, weight=700, o=0)
    p_ids = ['eq', 'hP']
    for i in range(3):
        yy = jy0 + i * ch
        bid, tid = f'pb-{i}', f'pt-{i}'
        sc.rect(bid, px0, yy, 60, ch - 4, fill='#172136', stroke=TEAL, sw=1.3, rx=5, o=0)
        sc.text(tid, px0 + 30, yy + (ch - 4) / 2 + 5,
                f'{linear[i]:.3f}' if i == 2 else f'{linear[i]:.2f}',
                size=13, color=WHITE, weight=700, o=0)
        p_ids.extend([bid, tid])

    # Exact change Δf = f(x+h) - f(x)
    ax0 = 318
    sc.text('hA', ax0 + 32, jy0 - 16, bi('True Δf', '真实变化'), size=13, color=PURPLE, weight=700, o=0)
    a_ids = ['hA']
    for i in range(3):
        yy = jy0 + i * ch
        bid, tid = f'ab-{i}', f'at-{i}'
        sc.rect(bid, ax0, yy, 64, ch - 4, fill='#172136', stroke=PURPLE, sw=1.3, rx=5, o=0)
        sc.text(tid, ax0 + 32, yy + (ch - 4) / 2 + 5,
                f'{actual[i]:.3f}' if i == 2 else f'{actual[i]:.2f}',
                size=13, color=WHITE, weight=700, o=0)
        a_ids.extend([bid, tid])

    # Bottom remainder strip
    sc.rect('bar', 18, 224, 364, 54, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 245,
            bi('Leftover gap = true change − linear prediction:',
               '误差余项 = 真实变化 − 线性预测：'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 266,
            f'({rem[0]:+.2f},  {rem[1]:+.2f},  {rem[2]:+.3f})',
            size=13, color=WHITE, weight=600, o=0)

    # Step 1: 3x2 Jacobian table at (1, 2)
    s1 = {oid: {'o': 1} for oid in j_ids}
    s1['hJ'] = {'o': 1, 'fill': YELLOW}
    for i in range(3):
        for j in range(2):
            s1[f'jb-{i}-{j}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('In this made-up 2-knob, 3-reading sensor at (1, 2), the Jacobian table J lists how fast each reading moves per knob.',
                 '在这个两旋钮、三读数的虚构传感器里，在 (1, 2) 处的斜率表 J 列出每个读数随各旋钮变化的快慢。'), s1)

    # Step 2: Multiply by step h = (0.2, -0.1) -> linear prediction J h
    s2 = {oid: {'o': 1} for oid in h_ids + p_ids}
    s2['hJ'] = {'fill': BLUE}
    for i in range(3):
        for j in range(2):
            s2[f'jb-{i}-{j}'] = {'stroke': BLUE}
    for i in range(2):
        s2[f'hb-{i}'] = {'o': 1, 'stroke': YELLOW}
    for i in range(3):
        s2[f'pb-{i}'] = {'o': 1, 'stroke': YELLOW}
        s2[f'pt-{i}'] = {'o': 1, 'fill': YELLOW}
    s2['hP'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Multiply the slope table by a small knob nudge h: the straight-line prediction is ({linear[0]:.1f}, {linear[1]:.1f}, {linear[2]:.3f}).',
                 f'用这张斜率表乘上旋钮的微小拨动量 h，得出直线近似预测值 ({linear[0]:.1f}, {linear[1]:.1f}, {linear[2]:.3f})。'), s2)

    # Step 3: Compare against actual sensor change Δf
    s3 = {oid: {'o': 1} for oid in a_ids}
    for i in range(2):
        s3[f'hb-{i}'] = {'stroke': BLUE}
    for i in range(3):
        s3[f'pb-{i}'] = {'stroke': TEAL}
        s3[f'pt-{i}'] = {'fill': WHITE}
        s3[f'ab-{i}'] = {'o': 1, 'stroke': YELLOW}
        s3[f'at-{i}'] = {'o': 1, 'fill': YELLOW}
    s3['hP'] = {'fill': TEAL}
    s3['hA'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Running the true sensor formulas gives ({actual[0]:.2f}, {actual[1]:.2f}, {actual[2]:.3f})—close to the straight-line estimate, with tiny gaps.',
                 f'代入传感器公式算出的真实变化是 ({actual[0]:.2f}, {actual[1]:.2f}, {actual[2]:.3f})，与直线预测非常接近，只差一点余项。'), s3)

    # Step 4: Takeaway
    s4 = {'hA': {'fill': PURPLE}, 'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1}}
    for i in range(3):
        s4[f'ab-{i}'] = {'stroke': PURPLE}
        s4[f'at-{i}'] = {'fill': WHITE}
    sc.change(bi('In this small example, the Jacobian gives a local straight-line prediction whose leftover gap shrinks faster than the nudge itself.',
                 '在这个小例子里，雅可比矩阵给出局部直线预测；只要拨动量继续变小，剩下的误差会缩小得更快。'), s4)

    return sc


def scene_jvp_vs_pullback():
    sc = Scene(bi('Push nudges forward or pull weights back',
                  '正向推算变化与反向传回权重结果一致'), h=305)

    # Top row: Forward: v (2) --J--> J v (3) --g--> scalar 0.3
    sc.text('h-fwd', 20, 56, bi('Forward (push input nudge):', '正向（推算输入拨动）：'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('fv-b', 20, 68, 96, 48, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('fv-t1', 68, 86, bi('nudge v', '输入拨动 v'), size=13, color=GREY, weight=600, o=0)
    sc.text('fv-t2', 68, 106, '(0.2, −0.1)', size=13, color=WHITE, weight=700, o=0)

    sc.arrow('fa1', 118, 92, 152, 92, color=GREY, sw=2.0, o=0)
    sc.text('fa1-t', 135, 82, 'J', size=13, color=GREY, weight=700, o=0)

    sc.rect('fj-b', 156, 68, 126, 48, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('fj-t1', 219, 86, bi('reading shifts', '读数预测变化'), size=13, color=GREY, weight=600, o=0)
    sc.text('fj-t2', 219, 106, f'({linear[0]:.1f}, {linear[1]:.1f}, {linear[2]:.2f})', size=13, color=WHITE, weight=700, o=0)

    sc.arrow('fa2', 284, 92, 316, 92, color=GREY, sw=2.0, o=0)
    sc.text('fa2-t', 300, 82, 'g ·', size=13, color=GREY, weight=700, o=0)

    sc.rect('fs-b', 320, 68, 62, 48, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('fs-t1', 351, 86, bi('total', '总变化'), size=13, color=GREY, o=0)
    sc.text('fs-t2', 351, 106, f'{dot_fwd:g}', size=15, color=TEAL, weight=700, o=0)

    # Bottom row: Reverse: g (3) --J^T--> J^T g (2) --·v--> scalar 0.3
    sc.text('h-rev', 20, 146, bi('Reverse (pull output weights):', '反向（拉回输出权重）：'), size=13, color=PURPLE, weight=700, anchor='start', o=0)
    sc.rect('rg-b', 20, 158, 96, 48, fill='#172136', stroke=PURPLE, sw=1.3, rx=6, o=0)
    sc.text('rg-t1', 68, 176, bi('weights g', '输出权重 g'), size=13, color=GREY, weight=600, o=0)
    sc.text('rg-t2', 68, 196, '(2, −1, 0)', size=13, color=WHITE, weight=700, o=0)

    sc.arrow('ra1', 118, 182, 152, 182, color=GREY, sw=2.0, o=0)
    sc.text('ra1-t', 135, 172, 'Jᵀ', size=13, color=GREY, weight=700, o=0)

    sc.rect('rj-b', 156, 158, 126, 48, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('rj-t1', 219, 176, bi('knob slopes', '旋钮总敏感度'), size=13, color=GREY, weight=600, o=0)
    sc.text('rj-t2', 219, 196, f'({pullback[0]:g}, {pullback[1]:g})', size=13, color=WHITE, weight=700, o=0)

    sc.arrow('ra2', 284, 182, 316, 182, color=GREY, sw=2.0, o=0)
    sc.text('ra2-t', 300, 172, '· v', size=13, color=GREY, weight=700, o=0)

    sc.rect('rs-b', 320, 158, 62, 48, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('rs-t1', 351, 176, bi('total', '总变化'), size=13, color=GREY, o=0)
    sc.text('rs-t2', 351, 196, f'{dot_rev:g}', size=15, color=TEAL, weight=700, o=0)

    # Bottom adjoint identity bar
    sc.rect('bar', 16, 234, 368, 42, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bar-t', 200, 234 + 21 + 5,
            bi(f'Both routes give {dot_fwd:g}: checks shapes and transpose',
               f'正反两条路径都算出 {dot_fwd:g}：可同时核对形状与转置'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Forward pass
    sc.change(bi('In our made-up sensor, the forward route pushes knob nudge v through J to predict three reading shifts: (0.3, 0.3, 0.11).',
                 '在这个虚构传感器里，正向路径先把旋钮拨动 v 乘上 J，算出三个读数的变化 (0.3, 0.3, 0.11)。'), {
        'h-fwd': {'o': 1, 'fill': YELLOW},
        'fv-b': {'o': 1, 'stroke': YELLOW}, 'fv-t1': {'o': 1}, 'fv-t2': {'o': 1},
        'fa1': {'o': 1, 'stroke': YELLOW}, 'fa1-t': {'o': 1, 'fill': YELLOW},
        'fj-b': {'o': 1, 'stroke': YELLOW}, 'fj-t1': {'o': 1}, 'fj-t2': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Dot with output weights g
    sc.change(bi(f'Weighting those shifts by output weights g = (2, −1, 0) gives one combined score change of {dot_fwd:g}.',
                 f'再用输出权重 g = (2, −1, 0) 对这三个变化加权求和，得到总变化量 {dot_fwd:g}。'), {
        'h-fwd': {'fill': BLUE}, 'fv-b': {'stroke': BLUE},
        'fa1': {'stroke': GREY}, 'fa1-t': {'fill': GREY},
        'fj-b': {'stroke': TEAL}, 'fj-t2': {'fill': WHITE},
        'fa2': {'o': 1, 'stroke': YELLOW}, 'fa2-t': {'o': 1, 'fill': YELLOW},
        'fs-b': {'o': 1, 'stroke': YELLOW}, 'fs-t1': {'o': 1}, 'fs-t2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Reverse pullback J^T g
    sc.change(bi(f'The reverse route uses the transpose of J (Jᵀ, flipped on its side) to pull weights g back into two knob slopes: ({pullback[0]:g}, {pullback[1]:g}).',
                 f'反向路径把矩阵转置成 Jᵀ，直接把输出权重 g 拉回成两个旋钮的总敏感度 ({pullback[0]:g}, {pullback[1]:g})。'), {
        'fa2': {'stroke': GREY}, 'fa2-t': {'fill': GREY},
        'fs-b': {'stroke': TEAL}, 'fs-t2': {'fill': TEAL},
        'h-rev': {'o': 1, 'fill': YELLOW},
        'rg-b': {'o': 1, 'stroke': YELLOW}, 'rg-t1': {'o': 1}, 'rg-t2': {'o': 1},
        'ra1': {'o': 1, 'stroke': YELLOW}, 'ra1-t': {'o': 1, 'fill': YELLOW},
        'rj-b': {'o': 1, 'stroke': YELLOW}, 'rj-t1': {'o': 1}, 'rj-t2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Adjoint match takeaway
    sc.change(bi(f'In this small example, multiplying ({pullback[0]:g}, {pullback[1]:g}) by nudge v entry by entry and adding gives the same {dot_rev:g}, checking shapes and transpose.',
                 f'在这个小例子里，把 ({pullback[0]:g}, {pullback[1]:g}) 与拨动 v 相乘同样得出 {dot_rev:g}，同时验证了形状和转置无误。'), {
        'h-rev': {'fill': PURPLE}, 'rg-b': {'stroke': PURPLE},
        'ra1': {'stroke': GREY}, 'ra1-t': {'fill': GREY},
        'rj-b': {'stroke': TEAL}, 'rj-t2': {'fill': WHITE},
        'ra2': {'o': 1}, 'ra2-t': {'o': 1},
        'rs-b': {'o': 1}, 'rs-t1': {'o': 1}, 'rs-t2': {'o': 1},
        'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


for name, fn in [('jacobian-local-step', scene_jacobian_local_step), ('jvp-vs-pullback', scene_jvp_vs_pullback)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
