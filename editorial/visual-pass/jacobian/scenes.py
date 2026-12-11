import json, math, sys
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
    sc = Scene(bi('The Jacobian at (1,2) predicts a local step', '雅可比在 (1,2) 处给出局部线性预测'), h=308)

    # 3x2 Jacobian table on the left
    jx0, jy0, cw, ch = 46, 76, 54, 34
    sc.text('hJ', jx0 + cw - 2, jy0 - 16, 'J_f(1,2) (3×2)', size=13, color=BLUE, weight=700, o=0)
    sc.text('ca', jx0 + cw / 2 - 2, jy0 - 3, '∂/∂a', size=13, color=GREY, o=0)
    sc.text('cb', jx0 + 1.5 * cw - 2, jy0 - 3, '∂/∂b', size=13, color=GREY, o=0)

    j_txt = [[f'{J[0][0]:g}', f'{J[0][1]:g}'],
             [f'{J[1][0]:g}', f'{J[1][1]:g}'],
             [f'{J[2][0]:.2f}', f'{J[2][1]:g}']]
    row_lbls = ['f₁', 'f₂', 'f₃']
    j_ids = ['hJ', 'ca', 'cb']
    for i in range(3):
        yy = jy0 + i * ch
        sc.text(f'rl-{i}', 26, yy + ch / 2 + 4, row_lbls[i], size=13, color=GREY, weight=700, o=0)
        j_ids.append(f'rl-{i}')
        for j in range(2):
            bid, tid = f'jb-{i}-{j}', f'jt-{i}-{j}'
            sc.rect(bid, jx0 + j * cw, yy, cw - 4, ch - 4,
                    fill='#172136', stroke=BLUE, sw=1.3, rx=5, o=0)
            sc.text(tid, jx0 + j * cw + (cw - 4) / 2, yy + (ch - 4) / 2 + 5,
                    j_txt[i][j], size=13, color=WHITE, weight=700, o=0)
            j_ids.extend([bid, tid])

    # Input step h = (0.2, -0.1)
    hx0, hy0 = 172, 93
    sc.text('mul', 162, 128, '×', size=16, color=WHITE, weight=700, o=0)
    sc.text('hH', hx0 + 25, hy0 - 10, 'h', size=13, color=BLUE, weight=700, o=0)
    h_ids = ['mul', 'hH']
    for i in range(2):
        yy = hy0 + i * ch
        bid, tid = f'hb-{i}', f'ht-{i}'
        sc.rect(bid, hx0, yy, 50, ch - 4, fill='#172136', stroke=BLUE, sw=1.3, rx=5, o=0)
        sc.text(tid, hx0 + 25, yy + (ch - 4) / 2 + 5, f'{v[i]:g}', size=13, color=WHITE, weight=700, o=0)
        h_ids.extend([bid, tid])

    # Linear prediction J_f h
    px0 = 244
    sc.text('eq', 233, 128, '=', size=16, color=WHITE, weight=700, o=0)
    sc.text('hP', px0 + 30, jy0 - 16, 'J_f h', size=13, color=TEAL, weight=700, o=0)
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
    ax0 = 316
    sc.text('hA', ax0 + 32, jy0 - 16, bi('Actual Δf', '实际 Δf'), size=13, color=TEAL, weight=700, o=0)
    a_ids = ['hA']
    for i in range(3):
        yy = jy0 + i * ch
        bid, tid = f'ab-{i}', f'at-{i}'
        sc.rect(bid, ax0, yy, 64, ch - 4, fill='#172136', stroke=TEAL, sw=1.3, rx=5, o=0)
        sc.text(tid, ax0 + 32, yy + (ch - 4) / 2 + 5,
                f'{actual[i]:.3f}' if i == 2 else f'{actual[i]:.2f}',
                size=13, color=WHITE, weight=700, o=0)
        a_ids.extend([bid, tid])

    # Bottom remainder strip
    sc.rect('bar', 18, 224, 364, 54, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 245,
            bi(f'Remainder r(h) = Δf − J_f h:', '余项 r(h) = Δf − J_f h：'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 266,
            f'({rem[0]:+.2f},  {rem[1]:+.2f},  {rem[2]:+.3f})   [h_a²={v[0]**2:.2f}, h_a h_b={v[0]*v[1]:.2f}]',
            size=13, color=WHITE, weight=600, o=0)

    # Step 1: 3x2 Jacobian table at (1, 2)
    s1 = {oid: {'o': 1} for oid in j_ids}
    s1['hJ'] = {'o': 1, 'fill': YELLOW}
    for i in range(3):
        for j in range(2):
            s1[f'jb-{i}-{j}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi('At (a, b) = (1, 2), the 3×2 Jacobian puts outputs in rows and inputs in columns (cos 1 ≈ 0.54).',
                 '在 (a, b) = (1, 2) 处，3×2 雅可比矩阵以输出为行、输入为列（cos 1 ≈ 0.54）。'), s1)

    # Step 2: Multiply by step h = (0.2, -0.1) -> linear prediction J_f h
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
    sc.change(bi(f'Multiply by h = (0.2, −0.1): the linear prediction is J_f h = ({linear[0]:.1f}, {linear[1]:.1f}, {linear[2]:.3f}).',
                 f'乘以位移 h = (0.2, −0.1)，一阶线性预测为 J_f h = ({linear[0]:.1f}, {linear[1]:.1f}, {linear[2]:.3f})。'), s2)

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
    sc.change(bi(f'The actual sensor changes are Δf = ({actual[0]:.2f}, {actual[1]:.2f}, {actual[2]:.3f})—close, not identical.',
                 f'传感器实际变化 Δf = ({actual[0]:.2f}, {actual[1]:.2f}, {actual[2]:.3f})，与预测接近但略有差别。'), s3)

    # Step 4: Show second-order remainders r(h)
    s4 = {'hA': {'fill': TEAL}, 'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1}}
    for i in range(3):
        s4[f'ab-{i}'] = {'stroke': TEAL}
        s4[f'at-{i}'] = {'fill': WHITE}
    sc.change(bi('J_f h is the first-order prediction; the leftover shrinks faster than h (h_a² = 0.04, h_a h_b = −0.02, −0.017).',
                 'J_f h 是一阶预测，余项比步长 h 缩小得更快（h_a² = 0.04、h_a h_b = −0.02、−0.017）。'), s4)

    return sc


def scene_jvp_vs_pullback():
    sc = Scene(bi('Forward JVP and reverse pullback agree', '正向雅可比—向量积与反向拉回一致'), h=305)

    # Top row: Forward JVP: v (2) --J_f--> J_f v (3) --g^T--> scalar 0.3
    sc.text('h-fwd', 20, 56, bi('Forward (JVP):', '正向 (JVP)：'), size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.rect('fv-b', 20, 68, 96, 48, fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
    sc.text('fv-t1', 68, 86, 'v (2×1)', size=13, color=GREY, weight=600, o=0)
    sc.text('fv-t2', 68, 106, '(0.2, −0.1)', size=13, color=WHITE, weight=700, o=0)

    sc.arrow('fa1', 118, 92, 152, 92, color=GREY, sw=2.0, o=0)
    sc.text('fa1-t', 135, 82, 'J_f', size=13, color=GREY, weight=700, o=0)

    sc.rect('fj-b', 156, 68, 126, 48, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('fj-t1', 219, 86, 'J_f v (3×1)', size=13, color=GREY, weight=600, o=0)
    sc.text('fj-t2', 219, 106, f'({linear[0]:.1f}, {linear[1]:.1f}, {linear[2]:.2f})', size=13, color=WHITE, weight=700, o=0)

    sc.arrow('fa2', 284, 92, 316, 92, color=GREY, sw=2.0, o=0)
    sc.text('fa2-t', 300, 82, 'gᵀ·', size=13, color=GREY, weight=700, o=0)

    sc.rect('fs-b', 320, 68, 62, 48, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('fs-t1', 351, 86, 'gᵀ(J_f v)', size=13, color=GREY, o=0)
    sc.text('fs-t2', 351, 106, f'{dot_fwd:g}', size=15, color=TEAL, weight=700, o=0)

    # Bottom row: Reverse pullback: g (3) --J_f^T--> J_f^T g (2) --·v--> scalar 0.3
    sc.text('h-rev', 20, 146, bi('Reverse (pullback):', '反向（拉回）：'), size=13, color=PURPLE, weight=700, anchor='start', o=0)
    sc.rect('rg-b', 20, 158, 96, 48, fill='#172136', stroke=PURPLE, sw=1.3, rx=6, o=0)
    sc.text('rg-t1', 68, 176, 'g (3×1)', size=13, color=GREY, weight=600, o=0)
    sc.text('rg-t2', 68, 196, '(2, −1, 0)', size=13, color=WHITE, weight=700, o=0)

    sc.arrow('ra1', 118, 182, 152, 182, color=GREY, sw=2.0, o=0)
    sc.text('ra1-t', 135, 172, 'J_fᵀ', size=13, color=GREY, weight=700, o=0)

    sc.rect('rj-b', 156, 158, 126, 48, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('rj-t1', 219, 176, 'J_fᵀ g (2×1)', size=13, color=GREY, weight=600, o=0)
    sc.text('rj-t2', 219, 196, f'({pullback[0]:g}, {pullback[1]:g})', size=13, color=WHITE, weight=700, o=0)

    sc.arrow('ra2', 284, 182, 316, 182, color=GREY, sw=2.0, o=0)
    sc.text('ra2-t', 300, 172, '·v', size=13, color=GREY, weight=700, o=0)

    sc.rect('rs-b', 320, 158, 62, 48, fill='#172136', stroke=TEAL, sw=1.3, rx=6, o=0)
    sc.text('rs-t1', 351, 176, '(J_fᵀ g)ᵀv', size=13, color=GREY, o=0)
    sc.text('rs-t2', 351, 196, f'{dot_rev:g}', size=15, color=TEAL, weight=700, o=0)

    # Bottom adjoint identity bar
    sc.rect('bar', 20, 234, 360, 42, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bar-t', 200, 234 + 21 + 5,
            f'gᵀ(J_f v) = (J_fᵀ g)ᵀ v = {dot_fwd:g}   (shape & transpose check)',
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Forward JVP
    sc.change(bi('Forward pass pushes input direction v = (0.2, −0.1) through J_f to J_f v = (0.3, 0.3, 0.11).',
                 '正向把输入方向 v = (0.2, −0.1) 通过 J_f 推送到 J_f v = (0.3, 0.3, 0.11)。'), {
        'h-fwd': {'o': 1, 'fill': YELLOW},
        'fv-b': {'o': 1, 'stroke': YELLOW}, 'fv-t1': {'o': 1}, 'fv-t2': {'o': 1},
        'fa1': {'o': 1, 'stroke': YELLOW}, 'fa1-t': {'o': 1, 'fill': YELLOW},
        'fj-b': {'o': 1, 'stroke': YELLOW}, 'fj-t1': {'o': 1}, 'fj-t2': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Dot with output seed g
    sc.change(bi(f'Pair J_f v with output seed g = (2, −1, 0): gᵀ(J_f v) = 2(0.3) − 1(0.3) = {dot_fwd:g}.',
                 f'再与输出种子 g = (2, −1, 0) 做点积：gᵀ(J_f v) = 2(0.3) − 1(0.3) = {dot_fwd:g}。'), {
        'h-fwd': {'fill': BLUE}, 'fv-b': {'stroke': BLUE},
        'fa1': {'stroke': GREY}, 'fa1-t': {'fill': GREY},
        'fj-b': {'stroke': TEAL}, 'fj-t2': {'fill': WHITE},
        'fa2': {'o': 1, 'stroke': YELLOW}, 'fa2-t': {'o': 1, 'fill': YELLOW},
        'fs-b': {'o': 1, 'stroke': YELLOW}, 'fs-t1': {'o': 1}, 'fs-t2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Reverse pullback J_f^T g
    sc.change(bi(f'Reverse pass pulls output seed g = (2, −1, 0) back through J_fᵀ to J_fᵀ g = ({pullback[0]:g}, {pullback[1]:g}).',
                 f'反向把输出种子 g = (2, −1, 0) 通过 J_fᵀ 拉回输入空间，得 J_fᵀ g = ({pullback[0]:g}, {pullback[1]:g})。'), {
        'fa2': {'stroke': GREY}, 'fa2-t': {'fill': GREY},
        'fs-b': {'stroke': TEAL}, 'fs-t2': {'fill': TEAL},
        'h-rev': {'o': 1, 'fill': YELLOW},
        'rg-b': {'o': 1, 'stroke': YELLOW}, 'rg-t1': {'o': 1}, 'rg-t2': {'o': 1},
        'ra1': {'o': 1, 'stroke': YELLOW}, 'ra1-t': {'o': 1, 'fill': YELLOW},
        'rj-b': {'o': 1, 'stroke': YELLOW}, 'rj-t1': {'o': 1}, 'rj-t2': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Adjoint match
    sc.change(bi(f'Pairing with v gives (J_fᵀ g)ᵀ v = {dot_rev:g}—matching gᵀ(J_f v) verifies both shape and transpose.',
                 f'与 v 做点积得 (J_fᵀ g)ᵀ v = {dot_rev:g}，与正向结果一致，同时验证了形状和转置。'), {
        'h-rev': {'fill': PURPLE}, 'rg-b': {'stroke': PURPLE},
        'ra1': {'stroke': GREY}, 'ra1-t': {'fill': GREY},
        'rj-b': {'stroke': TEAL}, 'rj-t2': {'fill': WHITE},
        'ra2': {'o': 1, 'stroke': YELLOW}, 'ra2-t': {'o': 1, 'fill': YELLOW},
        'rs-b': {'o': 1, 'stroke': YELLOW}, 'rs-t1': {'o': 1}, 'rs-t2': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


for name, fn in [('jacobian-local-step', scene_jacobian_local_step), ('jvp-vs-pullback', scene_jvp_vs_pullback)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
