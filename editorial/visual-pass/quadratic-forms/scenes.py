import json, math, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('quadratic-forms')

qvg = ns['quadratic_value_gradient']
A = [[2.0, 3.0], [1.0, 4.0]]
S = ns['symmetric']          # [[2.0, 2.0], [2.0, 4.0]]
K = [[(A[i][j] - A[j][i]) / 2 for j in range(2)] for i in range(2)]  # [[0, 1], [-1, 0]]
x_pt = [1.0, -1.0]
M_ind = [[1.0, 2.0], [2.0, 1.0]]

assert qvg(A, x_pt) == (2.0, [0.0, -4.0])
assert qvg(M_ind, x_pt)[0] == -2.0

val_a, grad_a = qvg(A, x_pt) # 2.0, [0.0, -4.0]
val_s, grad_s = qvg(S, x_pt) # 2.0, [0.0, -4.0]
val_k, _ = qvg(K, x_pt)      # 0.0
wrong_grad = [2.0 * (A[i][0] * x_pt[0] + A[i][1] * x_pt[1]) for i in range(2)]  # [-2.0, -6.0]
ind_val_pt, _ = qvg(M_ind, x_pt)  # -2.0


def qdir(mat, deg):
    r = math.radians(deg)
    u = [math.cos(r), math.sin(r)]
    return qvg(mat, u)[0]


OUT = R / 'public' / 'anim' / 'quadratic-forms'
dims = {}


def scene_symmetric_part_only():
    sc = Scene(bi('Why only the symmetric half changes xᵀAx',
                  '为什么只有矩阵的对称部分会影响 xᵀAx'), h=305)

    cw, ch = 46, 38
    xs = [32, 156, 280]
    y0 = 84

    sc.text('hA', xs[0] + cw - 2, y0 - 12, 'A', size=14, color=BLUE, weight=700, o=0)
    sc.text('hS', xs[1] + cw - 2, y0 - 12, bi('even part S', '对称部分 S'), size=13, color=TEAL, weight=700, o=0)
    sc.text('hK', xs[2] + cw - 2, y0 - 12, bi('cancel part K', '抵消部分 K'), size=13, color=RED, weight=700, o=0)
    sc.text('eq', 138, y0 + ch - 2 + 5, '=', size=18, color=WHITE, weight=700, o=0)
    sc.text('pl', 262, y0 + ch - 2 + 5, '+', size=18, color=WHITE, weight=700, o=0)

    mats = [('a', A, xs[0], BLUE), ('s', S, xs[1], TEAL), ('k', K, xs[2], RED)]
    mat_ids = {'a': [], 's': [], 'k': []}
    for tag, M, x0, col in mats:
        for i in range(2):
            for j in range(2):
                bid, tid = f'{tag}b-{i}-{j}', f'{tag}t-{i}-{j}'
                sc.rect(bid, x0 + j * cw, y0 + i * ch, cw - 4, ch - 4,
                        fill='#172136', stroke=col, sw=1.3, rx=6, o=0)
                sc.text(tid, x0 + j * cw + (cw - 4) / 2, y0 + i * ch + (ch - 4) / 2 + 5,
                        f'{M[i][j]:g}', size=14, color=WHITE, weight=700, o=0)
                mat_ids[tag].extend([bid, tid])

    sc.rect('b1', 16, 182, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('t1', 200, 182 + 19 + 5,
            f'x=(1,−1):   xᵀKx = {val_k:g}   →   xᵀAx = xᵀSx = {val_s:g}',
            size=13, color=YELLOW, weight=700, o=0)

    sc.rect('b2', 16, 232, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('t2', 200, 232 + 19 + 5,
            bi(f'slope 2Sx = ({grad_s[0]:g}, {grad_s[1]:g}), not 2Ax = ({wrong_grad[0]:g}, {wrong_grad[1]:g})',
               f'斜率 2Sx = ({grad_s[0]:g}, {grad_s[1]:g})，不是 2Ax = ({wrong_grad[0]:g}, {wrong_grad[1]:g})'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Split nonsymmetric A into S + K
    s1 = {'hA': {'o': 1}, 'hS': {'o': 1}, 'hK': {'o': 1}, 'eq': {'o': 1}, 'pl': {'o': 1}}
    for tag in ('a', 's', 'k'):
        for oid in mat_ids[tag]:
            s1[oid] = {'o': 1}
    for i in range(2):
        for j in range(2):
            s1[f'ab-{i}-{j}'] = {'o': 1, 'stroke': YELLOW}
    s1['hA'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi('Split uneven matrix [[2, 3], [1, 4]] into two halves: a symmetric part S (mirror entries averaged) and an opposite-sign part K.',
                 '把不对称的矩阵 [[2, 3], [1, 4]] 拆成两半：把镜像位置的数取平均得到的对称部分 S，与正负相反的抵消部分 K。'), s1)

    # Step 2: Skew part K vanishes in x^T K x
    s2 = {'hA': {'fill': BLUE}, 'hK': {'fill': YELLOW}, 'b1': {'o': 1, 'stroke': YELLOW}, 't1': {'o': 1, 'fill': YELLOW}}
    for i in range(2):
        for j in range(2):
            s2[f'ab-{i}-{j}'] = {'stroke': BLUE}
            s2[f'kb-{i}-{j}'] = {'stroke': YELLOW}
    sc.change(bi(f'In K, the +1 and −1 cross terms always cancel each other out, so xᵀKx = {val_k:g} for every vector x.',
                 f'在 K 里，+1 与 −1 两个交叉项永远互相抵消，因此对任何向量 x 都有 xᵀKx = {val_k:g}。'), s2)

    # Step 3: Only S determines x^T A x
    s3 = {'hK': {'fill': RED}, 'hS': {'fill': YELLOW}, 'b1': {'stroke': TEAL}, 't1': {'fill': TEAL}}
    for i in range(2):
        for j in range(2):
            s3[f'kb-{i}-{j}'] = {'stroke': RED}
            s3[f'sb-{i}-{j}'] = {'stroke': YELLOW}
    sc.change(bi(f'Only symmetric S survives: at x = (1, −1), both A and S give the exact same quadratic score, {val_s:g}.',
                 f'真正起作用的只有对称的 S：在 x = (1, −1) 处，用 A 和用 S 算出的二次得分都是 {val_s:g}。'), s3)

    # Step 4: Gradient uses 2Sx, not 2Ax
    s4 = {'hS': {'fill': TEAL}, 'b2': {'o': 1}, 't2': {'o': 1}}
    for i in range(2):
        for j in range(2):
            s4[f'sb-{i}-{j}'] = {'stroke': TEAL}
    sc.change(bi(f'For the steepest-rise slope (gradient), double Sx to get ({grad_s[0]:g}, {grad_s[1]:g}); forgetting to average A first gives ({wrong_grad[0]:g}, {wrong_grad[1]:g}), which is wrong.',
                 f'求斜率（梯度）时要用 Sx 的两倍，得 ({grad_s[0]:g}, {grad_s[1]:g})；若忘掉先取对称部分，会错算成 ({wrong_grad[0]:g}, {wrong_grad[1]:g})。'), s4)

    return sc


def scene_bowl_vs_saddle():
    sc = Scene(bi('Bowl vs saddle: checking axes misses dips',
                  '碗形还是马鞍形：只看坐标轴会漏掉凹谷'), h=305)

    # Left: unit circle (equal=True)
    axL = Axes(sc, 'axL', x=36, y=72, w=116, h=116,
               xlim=(-1.25, 1.25), ylim=(-1.25, 1.25),
               xticks=[-1, 0, 1], yticks=[-1, 0, 1],
               xlabel='x₁', ylabel='x₂', equal=True, shown=False)
    ox, oy = axL.X(0), axL.Y(0)
    sc.line('lx0', axL.X(-1.25), oy, axL.X(1.25), oy, color=GREY, sw=1.0, o=0)
    sc.line('ly0', ox, axL.Y(-1.25), ox, axL.Y(1.25), color=GREY, sw=1.0, o=0)
    cpts = [(axL.X(math.cos(t)), axL.Y(math.sin(t))) for t in [i * 2 * math.pi / 48 for i in range(49)]]
    sc.polyline('ucirc', cpts, color=DIM, sw=1.4, dash='4 3', o=0)
    ang = math.radians(135)
    sc.arrow('vneg', ox, oy, axL.X(math.cos(ang)), axL.Y(math.sin(ang)), color=YELLOW, sw=2.5, o=0)
    sc.text('lneg', axL.X(-0.74), axL.Y(1.1), '135°', size=13, color=YELLOW, weight=700, anchor='start', o=0)

    # Right: score vs angle in [0, 180]
    axR = Axes(sc, 'axR', x=204, y=62, w=176, h=144,
               xlim=(0, 180), ylim=(-1.5, 5.6),
               xticks=[0, 45, 90, 135, 180], yticks=[-1, 0, 1, 2, 3, 4],
               xlabel=bi('angle φ (°)', '方向角 φ (°)'), ylabel=bi('score', '得分'), shown=False)

    degs = [i * 3 for i in range(61)]
    s_vals = [qdir(S, d) for d in degs]
    m_vals = [qdir(M_ind, d) for d in degs]
    m_axis = qdir(M_ind, 0)       # 1.0
    m_135 = qdir(M_ind, 135)      # -1.0

    sc.line('zline', axR.X(0), axR.Y(0), axR.X(180), axR.Y(0), color=GREY, sw=1.3, dash='4 3', o=0)
    sc.polyline('c-s', axR.pts(degs, s_vals), color=TEAL, sw=2.6, o=0)
    sc.polyline('c-m', axR.pts(degs, m_vals), color=RED, sw=2.6, o=0)

    sc.circle('da0', axR.X(0), axR.Y(m_axis), 4.5, fill=RED, o=0)
    sc.circle('da90', axR.X(90), axR.Y(m_axis), 4.5, fill=RED, o=0)
    sc.circle('dm135', axR.X(135), axR.Y(m_135), 5.0, fill=RED, o=0)

    sc.text('leg-s', 238, 40, bi('bowl S > 0', '碗形 S > 0'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.text('leg-m', 386, 56, bi(f'saddle M → {m_135:g}', f'鞍形 M → {m_135:g}'), size=13, color=RED, weight=700, anchor='end', o=0)

    sc.rect('bar', 16, 248, 368, 34, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bar-t', 200, 248 + 17 + 5,
            bi(f'At (1, −1), M gives {ind_val_pt:g} despite +1 on both axes',
               f'两轴上都是 +1，但 M 在 (1, −1) 处跌到 {ind_val_pt:g}'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Bowl S = [[2,2],[2,4]] stays > 0 everywhere
    s1 = axL.show(1)
    s1.update(axR.show(1))
    s1.update({'lx0': {'o': 1}, 'ly0': {'o': 1}, 'ucirc': {'o': 1},
               'zline': {'o': 1}, 'c-s': {'o': 1, 'stroke': YELLOW}, 'leg-s': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('For S = [[2, 2], [2, 4]], turning across every compass angle keeps the score strictly positive—the surface curves upward like a bowl.',
                 '对 S = [[2, 2], [2, 4]]，转遍所有方向角得分都严格大于零，曲面像一只朝上开口的碗。'), s1)

    # Step 2: Indefinite M = [[1,2],[2,1]] is +1 on both axes
    sc.change(bi('Now check M = [[1, 2], [2, 1]]: right along the horizontal and vertical axes, its score is positive too.',
                 '再看 M = [[1, 2], [2, 1]]：单沿着横轴与纵轴两个方向检查时，它的得分同样是正数。'), {
        'c-s': {'stroke': TEAL, 'o': 0.7}, 'leg-s': {'fill': TEAL},
        'c-m': {'o': 1, 'stroke': YELLOW},
        'da0': {'o': 1, 'fill': YELLOW}, 'da90': {'o': 1, 'fill': YELLOW},
        'leg-m': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Along 135 deg, M dips to -1
    sc.change(bi(f'Turn diagonally to 135°, where the two coordinates have opposite signs: the cross term pulls the score down to {m_135:g} (a saddle).',
                 f'转到 135° 斜对角（两坐标异号）时，交叉项反过来拉低总和，得分跌到 {m_135:g}，呈马鞍形。'), {
        'da0': {'fill': RED, 'o': 0.7}, 'da90': {'fill': RED, 'o': 0.7},
        'vneg': {'o': 1, 'stroke': YELLOW}, 'lneg': {'o': 1, 'fill': YELLOW},
        'dm135': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway scaling to (1,-1) -> -2
    sc.change(bi(f'Stretch along that same diagonal to (1, −1) and xᵀMx drops to {ind_val_pt:g}—testing only the axes can hide downward directions.',
                 f'沿同一斜线取 x = (1, −1) 时得分降为 {ind_val_pt:g}：只测坐标轴，很容易漏掉马鞍形的下降方向。'), {
        'c-m': {'stroke': RED}, 'dm135': {'fill': RED}, 'leg-m': {'fill': RED},
        'bar': {'o': 1}, 'bar-t': {'o': 1},
    })

    return sc


for name, fn in [('symmetric-part-only', scene_symmetric_part_only), ('bowl-vs-saddle', scene_bowl_vs_saddle)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
