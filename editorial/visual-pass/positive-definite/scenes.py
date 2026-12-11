import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('positive-definite')
cholesky = ns['cholesky']
A_pd = ns['a']                     # [[4.0, 2.0], [2.0, 3.0]]
L_pd = cholesky(A_pd)              # [[2.0, 0.0], [1.0, sqrt(2)]]
det_pd = (L_pd[0][0] * L_pd[1][1]) ** 2  # 8.0

A_psd = [[1.0, 1.0], [1.0, 1.0]]
A_ind = [[1.0, 2.0], [2.0, 1.0]]


def qform(M, phi):
    c, s = math.cos(phi), math.sin(phi)
    return M[0][0] * c * c + 2 * M[0][1] * c * s + M[1][1] * s * s


OUT = R / 'public' / 'anim' / 'positive-definite'
dims = {}


def scene_definiteness_directions():
    sc = Scene(bi('Check xᵀAx across every unit direction', '检查每个单位方向上的二次型 xᵀAx'), h=305)

    # Left: unit circle showing the article's critical direction (1, -1)/sqrt(2) (phi = -45 deg)
    axL = Axes(sc, 'axL', x=28, y=72, w=116, h=116,
               xlim=(-1.25, 1.25), ylim=(-1.25, 1.25),
               xticks=[-1, 0, 1], yticks=[-1, 0, 1],
               xlabel='x₁', ylabel='x₂', equal=True, shown=False)
    ox, oy = axL.X(0), axL.Y(0)
    sc.line('lx0', axL.X(-1.25), oy, axL.X(1.25), oy, color=GREY, sw=1.0, o=0)
    sc.line('ly0', ox, axL.Y(-1.25), ox, axL.Y(1.25), color=GREY, sw=1.0, o=0)
    cpts = [(axL.X(math.cos(t)), axL.Y(math.sin(t))) for t in [i * 2 * math.pi / 48 for i in range(49)]]
    sc.polyline('ucirc', cpts, color=DIM, sw=1.4, dash='4 3', o=0)
    phi_crit = -math.pi / 4
    tip_x, tip_y = axL.X(math.cos(phi_crit)), axL.Y(math.sin(phi_crit))
    sc.arrow('vcrit', ox, oy, tip_x, tip_y, color=YELLOW, sw=2.6, o=0)
    sc.text('lcrit', tip_x + 12, tip_y + 20, '(1,−1)/√2', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Right: x^T A x vs angle deg in [-90, 90] so phi = -45 deg is centered
    axR = Axes(sc, 'axR', x=204, y=66, w=176, h=142,
               xlim=(-90, 90), ylim=(-1.4, 5.8),
               xticks=[-90, -45, 0, 45, 90],
               yticks=[-1, 0, 1, 2, 3, 4],
               xlabel=bi('angle φ (°)', '角度 φ (°)'), ylabel='xᵀAx', shown=False)

    degs = [-90 + i * 3 for i in range(61)]
    pd_vals = [qform(A_pd, math.radians(d)) for d in degs]
    psd_vals = [qform(A_psd, math.radians(d)) for d in degs]
    ind_vals = [qform(A_ind, math.radians(d)) for d in degs]
    min_pd = min(pd_vals)
    deg_crit = -45.0
    min_psd = qform(A_psd, math.radians(deg_crit))
    min_ind = qform(A_ind, math.radians(deg_crit))

    sc.line('zline', axR.X(-90), axR.Y(0), axR.X(90), axR.Y(0), color=GREY, sw=1.3, dash='4 3', o=0)
    sc.polyline('c-pd', axR.pts(degs, pd_vals), color=YELLOW, sw=2.6, o=0)
    sc.polyline('c-psd', axR.pts(degs, psd_vals), color=YELLOW, sw=2.6, o=0)
    sc.polyline('c-ind', axR.pts(degs, ind_vals), color=YELLOW, sw=2.6, o=0)

    sc.circle('d-psd', axR.X(deg_crit), axR.Y(min_psd), 5.0, fill=YELLOW, o=0)
    sc.circle('d-ind', axR.X(deg_crit), axR.Y(min_ind), 5.0, fill=YELLOW, o=0)

    # Legend above plot (clear of axR ylabel and each other, size 13, bilingual)
    sc.text('t-pd', 246, 42, bi('PD > 0', '正定 > 0'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.text('t-psd', 386, 42, bi('PSD ≥ 0', '半正定 ≥ 0'), size=13, color=GREY, weight=700, anchor='end', o=0)
    sc.text('t-ind', 386, 58, bi(f'Indef {min_ind:g}', f'不定 {min_ind:g}'), size=13, color=RED, weight=700, anchor='end', o=0)

    # Bottom bar
    sc.rect('bar', 16, 248, 368, 34, fill='#172136', stroke=YELLOW, sw=1.2, rx=7, o=0)
    sc.text('bar-t', 200, 248 + 17 + 5,
            bi('Definite > 0 · semidefinite touches 0 · indefinite ±',
               '正定：> 0；半正定：触及 0；不定：有正有负'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Positive definite [[4,2],[2,3]] stays strictly above 0
    s1 = axL.show(1)
    s1.update(axR.show(1))
    s1.update({'lx0': {'o': 1}, 'ly0': {'o': 1}, 'ucirc': {'o': 1},
               'zline': {'o': 1}, 'c-pd': {'o': 1}, 't-pd': {'o': 1, 'fill': YELLOW}})
    sc.change(bi(f'For positive definite [[4, 2], [2, 3]], xᵀAx stays strictly above 0 in every direction (computed here: smallest value ≈ {min_pd:.2f}).',
                 f'正定矩阵 [[4, 2], [2, 3]] 的二次型在每个方向都严格大于 0（此处计算：最小值约 {min_pd:.2f}）。'), s1)

    # Step 2: Positive semidefinite [[1,1],[1,1]] touches 0 at (1,-1)/sqrt(2)
    sc.change(bi(f'For semidefinite [[1, 1], [1, 1]], xᵀAx never goes negative, but hits {min_psd:g} along (1, −1)/√2.',
                 f'半正定矩阵 [[1, 1], [1, 1]] 虽不为负，但在 (1, −1)/√2 方向降到 {min_psd:g}。'), {
        'c-pd': {'stroke': TEAL, 'o': 0.75}, 't-pd': {'fill': TEAL},
        'vcrit': {'o': 1}, 'lcrit': {'o': 1},
        'c-psd': {'o': 1}, 'd-psd': {'o': 1}, 't-psd': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Indefinite [[1,2],[2,1]] dips below 0 to -1
    sc.change(bi(f'Indefinite [[1, 2], [2, 1]] is positive on the axes, yet along (1, −1)/√2 xᵀAx dips to {min_ind:g} < 0.',
                 f'不定矩阵 [[1, 2], [2, 1]] 在坐标轴上为正，但沿 (1, −1)/√2 时 xᵀAx 跌到 {min_ind:g} < 0。'), {
        'c-psd': {'stroke': GREY, 'o': 0.7}, 't-psd': {'fill': GREY}, 'd-psd': {'fill': GREY},
        'c-ind': {'o': 1}, 'd-ind': {'o': 1}, 't-ind': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Positive definite means strictly > 0 in every nonzero direction; semidefinite touches 0, indefinite crosses 0.',
                 '正定要求所有非零方向严格大于 0；半正定会触零，不定矩阵会穿到零以下。'), {
        'c-ind': {'stroke': RED}, 'd-ind': {'fill': RED}, 't-ind': {'fill': RED},
        'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


def scene_cholesky_build():
    l00, l10, l11 = L_pd[0][0], L_pd[1][0], L_pd[1][1]  # 2.0, 1.0, 1.4142...
    sc = Scene(bi('Cholesky A = LLᵀ (exact arithmetic)', 'Cholesky 分解 A = LLᵀ（精确算术）'), h=305)

    cw, ch = 58, 44
    ax0, ay0 = 36, 86
    lx0, ly0 = 232, 86

    sc.text('ah', ax0 + cw - 2, ay0 - 12, 'A = [[4, 2], [2, 3]]', size=13, color=BLUE, weight=700, o=0)
    sc.text('lh', lx0 + cw - 2, ly0 - 12, 'L  (A = LLᵀ)', size=13, color=TEAL, weight=700, o=0)
    sc.arrow('arr', 162, 130, 214, 130, color=GREY, sw=2.2, o=0)

    a_lbls = [[f'{A_pd[0][0]:g}', f'{A_pd[0][1]:g}'], [f'{A_pd[1][0]:g}', f'{A_pd[1][1]:g}']]
    a_ids = []
    for i in range(2):
        for j in range(2):
            bid, tid = f'ab-{i}-{j}', f'at-{i}-{j}'
            sc.rect(bid, ax0 + j * cw, ay0 + i * ch, cw - 4, ch - 4,
                    fill='#172136', stroke=BLUE, sw=1.3, rx=6, o=0)
            sc.text(tid, ax0 + j * cw + (cw - 4) / 2, ay0 + i * ch + (ch - 4) / 2 + 5,
                    a_lbls[i][j], size=15, color=WHITE, weight=700, o=0)
            a_ids.extend([bid, tid])

    l_init = [['?', '0'], ['?', '?']]
    l_ids = []
    for i in range(2):
        for j in range(2):
            bid, tid = f'lb-{i}-{j}', f'lt-{i}-{j}'
            sc.rect(bid, lx0 + j * cw, ly0 + i * ch, cw - 4, ch - 4,
                    fill='#172136', stroke=DIM, sw=1.3, rx=6, o=0)
            sc.text(tid, lx0 + j * cw + (cw - 4) / 2, ly0 + i * ch + (ch - 4) / 2 + 5,
                    l_init[i][j], size=15, color=GREY, weight=700, o=0)
            l_ids.extend([bid, tid])

    sc.rect('fbar', 20, 212, 360, 56, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('ft1', 200, 212 + 28 + 5, f'L₀₀ = √4 = {l00:g}', size=14, color=YELLOW, weight=700, o=0)
    sc.text('ft2', 200, 212 + 28 + 5, f'L₁₀ = 2 / L₀₀ = {l10:g}', size=14, color=YELLOW, weight=700, o=0)
    sc.text('ft3', 200, 212 + 28 + 5, f'L₁₁ = √(3 − 1²) = √2 ≈ {l11:.2f}   (det = {det_pd:g})', size=14, color=YELLOW, weight=700, o=0)
    sc.text('ft4', 200, 212 + 28 + 5,
            bi('Indefinite [[1,2],[2,1]]: L₁₁ = √(1 − 2²) = √(−3)  ✗',
               '不定矩阵 [[1,2],[2,1]]：L₁₁ = √(1 − 2²) = √(−3) 失败 ✗'),
            size=13, color=RED, weight=700, o=0)

    # Step 1: L00 = sqrt(4) = 2
    s1 = {i: {'o': 1} for i in a_ids + l_ids + ['ah', 'lh', 'arr', 'fbar', 'ft1']}
    s1['ab-0-0'] = {'o': 1, 'stroke': YELLOW}
    s1['lb-0-0'] = {'o': 1, 'stroke': YELLOW}
    s1['lt-0-0'] = {'o': 1, 'text': f'{l00:g}', 'fill': YELLOW}
    sc.change(bi(f'Start with positive definite A = [[4, 2], [2, 3]]: pivot L₀₀ = √4 = {l00:g} > 0.',
                 f'从正定矩阵 A = [[4, 2], [2, 3]] 出发：主元 L₀₀ = √4 = {l00:g} > 0。'), s1)

    # Step 2: L10 = 2 / 2 = 1
    sc.change(bi(f'Solve the off-diagonal entry: L₁₀ = A₁₀ / L₀₀ = 2 / {l00:g} = {l10:g}.',
                 f'求下三角非对角元：L₁₀ = A₁₀ / L₀₀ = 2 / {l00:g} = {l10:g}。'), {
        'ab-0-0': {'stroke': BLUE}, 'lb-0-0': {'stroke': TEAL}, 'lt-0-0': {'fill': TEAL},
        'ab-1-0': {'stroke': YELLOW}, 'lb-1-0': {'stroke': YELLOW},
        'lt-1-0': {'text': f'{l10:g}', 'fill': YELLOW},
        'ft1': {'o': 0}, 'ft2': {'o': 1},
    })

    # Step 3: L11 = sqrt(3 - 1^2) = sqrt(2) -> det = 8
    sc.change(bi(f'Final pivot L₁₁ = √(3 − 1²) = √2 ≈ {l11:.2f} > 0; Cholesky succeeds and det(A) = (L₀₀L₁₁)² = {det_pd:g}.',
                 f'最后主元 L₁₁ = √(3 − 1²) = √2 ≈ {l11:.2f} > 0；分解成功，且 det(A) = (L₀₀L₁₁)² = {det_pd:g}。'), {
        'ab-1-0': {'stroke': BLUE}, 'lb-1-0': {'stroke': TEAL}, 'lt-1-0': {'fill': TEAL},
        'ab-1-1': {'stroke': YELLOW}, 'lb-1-1': {'stroke': YELLOW},
        'lt-1-1': {'text': f'{l11:.2f}', 'fill': YELLOW},
        'ft2': {'o': 0}, 'ft3': {'o': 1},
    })

    # Step 4: Show indefinite [[1,2],[2,1]] with L00=1, L10=2, failing L11 = sqrt(-3)
    sc.change(bi('On indefinite [[1, 2], [2, 1]], L₀₀ = 1 and L₁₀ = 2, then L₁₁ hits √(1 − 2²) = √(−3) and halts.',
                 '换成不定矩阵 [[1, 2], [2, 1]]，L₀₀ = 1、L₁₀ = 2，但 L₁₁ 遇到 √(1 − 2²) = √(−3) 而报错停止。'), {
        'ah': {'text': 'A = [[1, 2], [2, 1]]', 'fill': RED},
        'at-0-0': {'text': f'{A_ind[0][0]:g}'}, 'at-0-1': {'text': f'{A_ind[0][1]:g}'},
        'at-1-0': {'text': f'{A_ind[1][0]:g}'}, 'at-1-1': {'text': f'{A_ind[1][1]:g}'},
        'ab-0-0': {'stroke': BLUE}, 'ab-0-1': {'stroke': BLUE}, 'ab-1-0': {'stroke': BLUE}, 'ab-1-1': {'stroke': RED},
        'lb-0-0': {'stroke': TEAL}, 'lt-0-0': {'text': '1', 'fill': TEAL},
        'lb-1-0': {'stroke': TEAL}, 'lt-1-0': {'text': '2', 'fill': TEAL},
        'lb-1-1': {'stroke': YELLOW}, 'lt-1-1': {'text': '√(−3)', 'fill': RED},
        'ft3': {'o': 0}, 'ft4': {'o': 1}, 'fbar': {'stroke': RED},
    })

    return sc


for name, fn in [('definiteness-directions', scene_definiteness_directions), ('cholesky-build', scene_cholesky_build)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
