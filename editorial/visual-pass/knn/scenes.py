import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('knn')
fit_knn = ns['fit_knn']
query_knn = ns['query_knn']
F = ns['F']

pts_ab = [(1, 1000), (3, 0)]
labs_ab = ['A', 'B']
raw = fit_knn(pts_ab, labs_ab, standardize=False)
scaled = fit_knn(pts_ab, labs_ab, standardize=True)

win_raw, nb_raw = query_knn(raw, (0, 0), 1)
_, nb_raw_all = query_knn(raw, (0, 0), 2)
d_raw = {labs_ab[i]: d for d, i in nb_raw_all}              # {'B': 9, 'A': 1000001}

win_sc, nb_sc = query_knn(scaled, (0, 0), 1)
_, nb_sc_all = query_knn(scaled, (0, 0), 2)
d_sc = {labs_ab[i]: d for d, i in nb_sc_all}                # {'A': 5, 'B': 9}
var0, var1 = scaled[2]                                      # (1, 250000)

tie = fit_knn([(-1, 0), (1, 0), (0, 1)], ['C', 'B', 'A'])
win_t1, _ = query_knn(tie, (0, 0), 1)                       # 'C'
win_t3, _ = query_knn(tie, (0, 0), 3)                       # 'A'

q_mass = 0.01
l_d2 = q_mass ** (1.0 / 2.0)                                # 0.1
l_d10 = q_mass ** (1.0 / 10.0)                              # ~0.631
l_d100 = q_mass ** (1.0 / 100.0)                            # ~0.955

OUT = R / 'public' / 'anim' / 'knn'
dims = {}


def scene_scaling_flips_nearest_neighbor():
    sc = Scene(bi('Scaling & tie rules decide kNN at (0, 0)',
                  '缩放与并列规则决定 (0, 0) 的 kNN 结果'), h=308)

    rows = [
        ('r0', 48, RED,
         bi('Raw Euclidean (k=1)', '原始欧氏距离 (k=1)'),
         bi(f'd²(A)={int(d_raw["A"]):,}, d²(B)={d_raw["B"]}', f'd²(A)={int(d_raw["A"]):,}，d²(B)={d_raw["B"]}'),
         bi(f'wins: {win_raw}', f'胜出: {win_raw}')),
        ('r1', 106, TEAL,
         bi('Standardized (k=1)', '方差标准化 (k=1)'),
         bi(f'var=({var0},{int(var1):,}) → d²: {d_sc["A"]} vs {d_sc["B"]}', f'方差=({var0},{int(var1):,}) → d²: {d_sc["A"]} 对 {d_sc["B"]}'),
         bi(f'wins: {win_sc}', f'胜出: {win_sc}')),
        ('r2', 164, PURPLE,
         bi('Equidistant tie (d²=1)', '等距并列 (d²=1)'),
         bi(f'k=1 row→{win_t1} · k=3 label→{win_t3}', f'k=1 行序→{win_t1} · k=3 标签序→{win_t3}'),
         bi(f'{win_t1} / {win_t3}', f'{win_t1} / {win_t3}')),
    ]

    for key, y0, col, title, sub, stat in rows:
        sc.rect(f'{key}-box', 18, y0, 364, 48, fill='#131c2e', stroke=col, sw=1.4, rx=7, o=0)
        sc.text(f'{key}-t', 32, y0 + 20, title, size=13, color=col, weight=700, anchor='start', o=0)
        sc.text(f'{key}-s', 32, y0 + 39, sub, size=13, color=GREY, anchor='start', o=0)
        sc.text(f'{key}-v', 368, y0 + 29, stat, size=13, color=col, weight=700, anchor='end', o=0)

    sc.rect('bar', 16, 228, 368, 60, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 250,
            bi('Units & scaling are part of the classifier, not cosmetic',
               '特征单位与缩放是分类器的一部分，而非外观预处理'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 273,
            bi('Neither raw nor scaled is automatically right; odd k can tie',
               '原始与缩放答案均非自动正确；奇数 k 也可能并列'),
            size=13, color=GREY, o=0)

    # Step 1: Raw distances
    sc.change(bi(f'For A = (1, 1000) and B = (3, 0) at query (0, 0), raw squared distances are {int(d_raw["A"]):,} vs {d_raw["B"]}, so k = 1 selects {win_raw}.',
                 f'对 A = (1, 1000)、B = (3, 0) 查询 (0, 0)，原始距离平方为 {int(d_raw["A"]):,} 对 {d_raw["B"]}，k = 1 选中 {win_raw}。'), {
        'r0-box': {'o': 1, 'stroke': YELLOW}, 'r0-t': {'o': 1}, 'r0-s': {'o': 1}, 'r0-v': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Variance-standardized distances flip B -> A
    sc.change(bi(f'Dividing by training variances ({var0}, {int(var1):,}) changes squared distances to {d_sc["A"]} vs {d_sc["B"]}, flipping k = 1 to {win_sc}.',
                 f'除以训练方差（{var0}、{int(var1):,}）后，距离平方变为 {d_sc["A"]} 对 {d_sc["B"]}，k = 1 翻转为 {win_sc}。'), {
        'r0-box': {'stroke': RED}, 'r0-v': {'fill': RED},
        'r1-box': {'o': 1, 'stroke': YELLOW}, 'r1-t': {'o': 1}, 'r1-s': {'o': 1}, 'r1-v': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Equidistant tie at (0, 0)
    sc.change(bi(f'With three equidistant points C, B, A at d² = 1, k = 1 picks {win_t1} by training-row order; odd k = 3 gives 1 vote each and picks {win_t3} by label order.',
                 f'三个等距点 C、B、A 距离平方均为 1：k = 1 按训练行号选 {win_t1}；奇数 k = 3 各得 1 票，按标签字典序选 {win_t3}。'), {
        'r1-box': {'stroke': TEAL}, 'r1-v': {'fill': TEAL},
        'r2-box': {'o': 1, 'stroke': YELLOW}, 'r2-t': {'o': 1}, 'r2-s': {'o': 1}, 'r2-v': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Neither raw nor scaled is automatically right; units, scaling, and explicit tie policies are all part of the kNN rule.',
                 '原始与缩放答案都不会自动正确；特征单位、缩放与明确的并列规则都是 kNN 分类器的一部分。'), {
        'r2-box': {'stroke': PURPLE}, 'r2-v': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


def scene_unit_cube_side_length():
    sc = Scene(bi('Unit-cube side length ℓ = 0.01^(1/d)',
                  '单位立方体 1% 体积所需边长 ℓ = 0.01^(1/d)'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=200, h=148,
              xlim=(0, 105), ylim=(0.0, 1.08),
              xticks=[0, 25, 50, 75, 100], yticks=[0.0, 0.25, 0.5, 0.75, 1.0],
              xlabel=bi('dimension d', '维数 d'),
              ylabel='ℓ', shown=False)

    # Full-range ceiling at 1.0
    sc.line('ceil', ax.X(0), ax.Y(1.0), ax.X(104), ax.Y(1.0),
            color=GREY, sw=1.3, dash='4 3', o=0)

    ds = [1, 2, 3, 4, 5, 7, 10, 14, 20, 30, 45, 65, 85, 100]
    ls = [q_mass ** (1.0 / d) for d in ds]
    sc.polyline('curve', ax.pts(ds, ls), color=BLUE, sw=2.3, o=0)

    sc.circle('p2', ax.X(2), ax.Y(l_d2), 4.8, fill=TEAL, o=0)
    sc.circle('p10', ax.X(10), ax.Y(l_d10), 4.8, fill=PURPLE, o=0)
    sc.circle('p100', ax.X(100), ax.Y(l_d100), 5.0, fill=RED, o=0)

    # Right summary card
    sc.rect('card', 256, 50, 132, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 322, 70, f'q = {q_mass:g} ([0,1]^d)', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 322, 98, f'd=2: {l_d2:.3f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 322, 124, f'd=10: {l_d10:.3f}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 322, 150, f'd=100: {l_d100:.3f}', size=13, color=RED, weight=700, o=0)
    sc.text('r4', 322, 176, bi('uniform [0,1]^d', '均匀立方体模型'), size=13, color=BLUE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 20, 246, 366, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 203, 246 + 19 + 5,
            bi('Uniform-cube volume calc, not a universal theorem',
               '这是均匀立方体体积计算，非所有高维数据必败的定理'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Curve and d = 2
    s1 = ax.show(1)
    s1.update({
        'curve': {'o': 1},
        'p2': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1},
    })
    sc.change(bi(f'Under uniform [0,1]^d, capturing mass q = {q_mass:g} requires side length ℓ = q^(1/d); at d = 2, ℓ = {l_d2:.1f}.',
                 f'在 [0,1]^d 均匀分布下，包含 q = {q_mass:g} 质量需边长 ℓ = q^(1/d)；二维时 ℓ = {l_d2:.1f}。'), s1)

    # Step 2: d = 10 -> 0.631
    sc.change(bi(f'By d = 10, the cube must span ℓ ≈ {l_d10:.3f} of each coordinate axis just to cover 1% of the volume.',
                 f'到十维（d = 10）时，仅覆盖 1% 体积就需要每个坐标跨度约 {l_d10:.3f}。'), {
        'p2': {'fill': TEAL}, 'r1': {'fill': TEAL},
        'p10': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: d = 100 -> 0.955 approaching dashed ℓ = 1 ceiling
    sc.change(bi(f'At d = 100, ℓ ≈ {l_d100:.3f}, approaching the dashed ℓ = 1 line: a 1%-volume cube spans almost the full range of every coordinate.',
                 f'到 d = 100 时 ℓ ≈ {l_d100:.3f}，逼近虚线 ℓ = 1：只含 1% 体积的区域几乎横跨每一维的全部范围。'), {
        'p10': {'fill': PURPLE}, 'r2': {'fill': PURPLE},
        'ceil': {'o': 1, 'stroke': YELLOW},
        'p100': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('This is a uniform-cube volume calculation, not an exact formula for a random Euclidean kNN ball or proof that every high-d dataset fails.',
                 '这是特定均匀分布下的体积计算，不是随机欧氏 kNN 球的精确公式，也不是所有高维数据都会失败的定理。'), {
        'ceil': {'stroke': GREY}, 'p100': {'fill': RED}, 'r3': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('scaling-flips-nearest-neighbor', scene_scaling_flips_nearest_neighbor),
                 ('unit-cube-side-length', scene_unit_cube_side_length)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
