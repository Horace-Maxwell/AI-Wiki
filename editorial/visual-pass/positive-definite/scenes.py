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
    sc = Scene(bi('Why positive entries can still dip below zero',
                  '矩阵全是正数，换个方向也可能算出负值'), h=305)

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
    sc.text('lcrit', tip_x + 2, tip_y + 14, '(1,−1)/√2', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Right: x^T A x vs angle deg in [-90, 90] so phi = -45 deg is centered
    axR = Axes(sc, 'axR', x=204, y=66, w=176, h=142,
               xlim=(-90, 90), ylim=(-1.4, 5.8),
               xticks=[-90, -45, 0, 45, 90],
               yticks=[-1, 0, 1, 2, 3, 4],
               xlabel=bi('angle φ (°)', '方向角 φ (°)'), ylabel='xᵀAx', shown=False)

    degs = [-90 + i * 3 for i in range(61)]
    pd_vals = [qform(A_pd, math.radians(d)) for d in degs]
    psd_vals = [qform(A_psd, math.radians(d)) for d in degs]
    ind_vals = [qform(A_ind, math.radians(d)) for d in degs]
    deg_crit = -45.0
    min_psd = qform(A_psd, math.radians(deg_crit))
    min_ind = qform(A_ind, math.radians(deg_crit))

    sc.line('zline', axR.X(-90), axR.Y(0), axR.X(90), axR.Y(0), color=GREY, sw=1.3, dash='4 3', o=0)
    sc.polyline('c-pd', axR.pts(degs, pd_vals), color=YELLOW, sw=2.6, o=0)
    sc.polyline('c-psd', axR.pts(degs, psd_vals), color=YELLOW, sw=2.6, o=0)
    sc.polyline('c-ind', axR.pts(degs, ind_vals), color=YELLOW, sw=2.6, o=0)

    sc.circle('d-psd', axR.X(deg_crit), axR.Y(min_psd), 5.0, fill=YELLOW, o=0)
    sc.circle('d-ind', axR.X(deg_crit), axR.Y(min_ind), 5.0, fill=YELLOW, o=0)

    # Legend above plot (plain words, no abbreviations)
    sc.text('t-pd', 238, 42, bi('always > 0', '处处 > 0'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.text('t-psd', 386, 42, bi('touches 0', '最低触 0'), size=13, color=GREY, weight=700, anchor='end', o=0)
    sc.text('t-ind', 386, 58, bi(f'dips to {min_ind:g}', f'跌到 {min_ind:g}'), size=13, color=RED, weight=700, anchor='end', o=0)

    # Bottom bar
    sc.rect('bar', 16, 248, 368, 34, fill='#172136', stroke=YELLOW, sw=1.2, rx=7, o=0)
    sc.text('bar-t', 200, 248 + 17 + 5,
            bi('Always > 0 · touches 0 · crosses below 0',
               '正定：处处 > 0；半正定：触及 0；不定：跌破 0'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Positive definite [[4,2],[2,3]] stays strictly above 0
    s1 = axL.show(1)
    s1.update(axR.show(1))
    s1.update({'lx0': {'o': 1}, 'ly0': {'o': 1}, 'ucirc': {'o': 1},
               'zline': {'o': 1}, 'c-pd': {'o': 1}, 't-pd': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('For [[4, 2], [2, 3]], the curve xᵀAx stays strictly above zero all the way around the circle—that is positive definite.',
                 '对对称矩阵 [[4, 2], [2, 3]]，绕单位圆转一圈，曲线 xᵀAx 在所有方向都严格大于零——这就叫正定。'), s1)

    # Step 2: Positive semidefinite [[1,1],[1,1]] touches 0 at (1,-1)/sqrt(2)
    sc.change(bi('For the all-ones matrix, xᵀAx never goes negative, yet touches 0 along the yellow arrow—this borderline case is positive semidefinite.',
                 '换成四个元素全为 1 的矩阵，xᵀAx 从不为负，但沿黄色箭头方向刚好降到 0——这叫半正定。'), {
        'c-pd': {'stroke': TEAL, 'o': 0.75}, 't-pd': {'fill': TEAL},
        'vcrit': {'o': 1}, 'lcrit': {'o': 1},
        'c-psd': {'o': 1}, 'd-psd': {'o': 1}, 't-psd': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Indefinite [[1,2],[2,1]] dips below 0 to -1
    sc.change(bi(f'Even with all positive entries (1s and 2s), this third symmetric matrix dips to {min_ind:g} along the arrow, crossing below zero.',
                 f'哪怕元素全是正数（对角为 1、其余为 2），第三个对称矩阵沿该箭头也会跌到 {min_ind:g}，穿到零以下。'), {
        'c-psd': {'stroke': GREY, 'o': 0.7}, 't-psd': {'fill': GREY}, 'd-psd': {'fill': GREY},
        'c-ind': {'o': 1}, 'd-ind': {'o': 1}, 't-ind': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Positive entries are not enough: a symmetric matrix is positive definite only when xᵀAx stays strictly above zero in every direction.',
                 '光看矩阵里的数全为正并不够：只有所有非零方向上 xᵀAx 都严格大于零，对称矩阵才算正定。'), {
        'c-ind': {'stroke': RED}, 'd-ind': {'fill': RED}, 't-ind': {'fill': RED},
        'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


def scene_cholesky_build():
    l00, l10, l11 = L_pd[0][0], L_pd[1][0], L_pd[1][1]  # 2.0, 1.0, 1.4142...
    sc = Scene(bi('Testing a matrix by taking its square-root L',
                  '一步步拆出三角因子 L，顺便检验正定性'), h=305)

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
            bi('On [[1,2],[2,1]]: L₁₁ = √(1 − 2²) = √(−3)  ✗',
               '换成 [[1,2],[2,1]]：L₁₁ = √(1 − 2²) = √(−3) 失败 ✗'),
            size=13, color=RED, weight=700, o=0)

    # Step 1: L00 = sqrt(4) = 2
    s1 = {i: {'o': 1} for i in a_ids + l_ids + ['ah', 'lh', 'arr', 'fbar', 'ft1']}
    s1['ab-0-0'] = {'o': 1, 'stroke': YELLOW}
    s1['lb-0-0'] = {'o': 1, 'stroke': YELLOW}
    s1['lt-0-0'] = {'o': 1, 'text': f'{l00:g}', 'fill': YELLOW}
    sc.change(bi(f'We try to split symmetric A into L times Lᵀ (Cholesky factor). Top-left corner comes first: L₀₀ = √4 = {l00:g}, which is positive.',
                 f'试着把对称矩阵 A 拆成下三角 L 乘 Lᵀ：先算左上角 L₀₀ = √4 = {l00:g}，大于零。'), s1)

    # Step 2: L10 = 2 / 2 = 1
    sc.change(bi(f'Next solve the bottom-left corner by dividing the off-diagonal entry 2 by L₀₀: 2 / {l00:g} = {l10:g}.',
                 f'再算左下角：用非对角元素 2 除以 L₀₀，得 2 / {l00:g} = {l10:g}。'), {
        'ab-0-0': {'stroke': BLUE}, 'lb-0-0': {'stroke': TEAL}, 'lt-0-0': {'fill': TEAL},
        'ab-1-0': {'stroke': YELLOW}, 'lb-1-0': {'stroke': YELLOW},
        'lt-1-0': {'text': f'{l10:g}', 'fill': YELLOW},
        'ft1': {'o': 0}, 'ft2': {'o': 1},
    })

    # Step 3: L11 = sqrt(3 - 1^2) = sqrt(2) -> det = 8
    sc.change(bi(f'Bottom-right takes the remaining square root: √(3 − 1²) = √2 ≈ {l11:.2f} (positive), so the split succeeds!',
                 f'右下角对剩余量开方：√(3 − 1²) = √2 ≈ {l11:.2f}（为正），拆分顺利完成。'), {
        'ab-1-0': {'stroke': BLUE}, 'lb-1-0': {'stroke': TEAL}, 'lt-1-0': {'fill': TEAL},
        'ab-1-1': {'stroke': YELLOW}, 'lb-1-1': {'stroke': YELLOW},
        'lt-1-1': {'text': f'{l11:.2f}', 'fill': YELLOW},
        'ft2': {'o': 0}, 'ft3': {'o': 1},
    })

    # Step 4: Show indefinite [[1,2],[2,1]] with L00=1, L10=2, failing L11 = sqrt(-3)
    sc.change(bi('Swap in [[1, 2], [2, 1]]: the last corner asks for a negative square root and stops—this split works only for positive definite matrices.',
                 '换成 [[1, 2], [2, 1]] 后，右下角遇到负数开方而停下：这套三角拆分只对正定对称矩阵走得通。'), {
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
