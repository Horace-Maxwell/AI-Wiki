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
    sc = Scene(bi('Rescaling and tie rules can flip kNN votes',
                  '特征缩放与并列规则能彻底改变近邻投票'), h=308)

    rows = [
        ('r0', 48, BLUE,
         bi('Raw units (k = 1)', '原始尺度（k = 1）'),
         bi(f'dist²: A = {int(d_raw["A"]):,}, B = {d_raw["B"]}', f'距离平方: A = {int(d_raw["A"]):,}，B = {d_raw["B"]}'),
         bi(f'wins: {win_raw}', f'胜出: {win_raw}')),
        ('r1', 106, TEAL,
         bi('Scaled by variance (k = 1)', '按方差缩放（k = 1）'),
         bi(f'scaled dist²: A = {d_sc["A"]}, B = {d_sc["B"]}', f'缩放后距离平方: A = {d_sc["A"]}，B = {d_sc["B"]}'),
         bi(f'wins: {win_sc}', f'胜出: {win_sc}')),
        ('r2', 164, PURPLE,
         bi('3-way tie at dist² = 1', '三点等距并列（皆为 1）'),
         bi(f'k = 1 row → {win_t1}; k = 3 name → {win_t3}', f'k = 1 按行选 {win_t1}；k = 3 按名选 {win_t3}'),
         f'{win_t1} / {win_t3}'),
    ]

    for key, y0, col, title, sub, stat in rows:
        sc.rect(f'{key}-box', 18, y0, 364, 48, fill='#131c2e', stroke=col, sw=1.4, rx=7, o=0)
        sc.text(f'{key}-t', 32, y0 + 20, title, size=13, color=col, weight=700, anchor='start', o=0)
        sc.text(f'{key}-s', 32, y0 + 39, sub, size=13, color=GREY, anchor='start', o=0)
        sc.text(f'{key}-v', 368, y0 + 29, stat, size=13, color=col, weight=700, anchor='end', o=0)

    sc.rect('bar', 16, 228, 368, 60, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 250,
            bi('Units, scaling, and tie rules are part of the model',
               '特征单位、缩放方式与并列规则都是模型的一部分'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 273,
            bi('Neither scale is auto-right; odd k can still tie',
               '原始或缩放在先并无绝对对错；奇数 k 也可能平票'),
            size=13, color=GREY, o=0)

    # Step 1: Raw distances
    sc.change(bi(f'In an invented test querying the origin against A and B, raw squared distance is {int(d_raw["A"]):,} vs. {d_raw["B"]}, so 1 neighbor picks {win_raw}.',
                 f'在原点查询 A 与 B 的虚构测试里，原始距离平方为 {int(d_raw["A"]):,} 对比 {d_raw["B"]}，取最近 1 个邻居会选 {win_raw}。'), {
        'r0-box': {'o': 1, 'stroke': YELLOW}, 'r0-t': {'o': 1, 'fill': YELLOW}, 'r0-s': {'o': 1}, 'r0-v': {'o': 1, 'fill': YELLOW},
    })

    # Step 2: Variance-standardized distances flip B -> A
    sc.change(bi(f'Dividing each squared gap by its feature’s variance ({var0} and {int(var1):,}) turns the squared distances into {d_sc["A"]} vs. {d_sc["B"]}, flipping the answer to {win_sc}.',
                 f'按两列的训练方差（{var0} 与 {int(var1):,}）缩放后，距离平方变成 {d_sc["A"]} 对比 {d_sc["B"]}，结果直接翻转为 {win_sc}。'), {
        'r0-box': {'stroke': BLUE}, 'r0-t': {'fill': BLUE}, 'r0-v': {'fill': BLUE},
        'r1-box': {'o': 1, 'stroke': YELLOW}, 'r1-t': {'o': 1, 'fill': YELLOW}, 'r1-s': {'o': 1}, 'r1-v': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Equidistant tie at (0, 0)
    sc.change(bi(f'With three points tied at distance 1 (C, B, A), k = 1 picks {win_t1} by row order, while odd k = 3 gives one vote each and picks {win_t3} alphabetically.',
                 f'当 C、B、A 三点距离同为 1 时，k = 1 按存入行序选 {win_t1}；奇数 k = 3 各得一票，按字母序选 {win_t3}。'), {
        'r1-box': {'stroke': TEAL}, 'r1-t': {'fill': TEAL}, 'r1-v': {'fill': TEAL},
        'r2-box': {'o': 1, 'stroke': YELLOW}, 'r2-t': {'o': 1, 'fill': YELLOW}, 'r2-s': {'o': 1}, 'r2-v': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, neither raw nor rescaled units are automatically right—units, scaling, and tie rules define the classifier.',
                 '在这个小例子里，用原始尺度还是缩放并无天然对错——单位、缩放与平票规则共同定义了分类器。'), {
        'r2-box': {'stroke': PURPLE}, 'r2-t': {'fill': PURPLE}, 'r2-v': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt1': {'o': 1}, 'bt2': {'o': 1},
    })

    return sc


def scene_unit_cube_side_length():
    sc = Scene(bi('Why "nearby" stretches in high dimensions',
                  '维度升高时，1% 体积所需的边长有多宽'), h=308)

    ax = Axes(sc, 'ax', x=46, y=50, w=196, h=148,
              xlim=(0, 105), ylim=(0.0, 1.08),
              xticks=[0, 25, 50, 75, 100], yticks=[0.0, 0.25, 0.5, 0.75, 1.0],
              xlabel=bi('dimensions d', '特征维数 d'),
              ylabel=bi('box side ℓ', '子盒边长 ℓ'), shown=False)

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
    sc.rect('card', 252, 50, 136, 148, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 320, 70, bi('1% of unit box', '占总体积 1%'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 320, 98, f'd = 2: {l_d2:.3f}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 320, 124, f'd = 10: {l_d10:.3f}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 320, 150, f'd = 100: {l_d100:.3f}', size=13, color=RED, weight=700, o=0)
    sc.text('r4', 320, 176, bi('uniform 0–1 box', '均匀超立方体'), size=13, color=BLUE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('A uniform-box example, not proof all high-d data fail',
               '这只是均匀立方体算例，并非所有高维数据都会失败'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Curve and d = 2
    s1 = ax.show(1)
    s1.update({
        'curve': {'o': 1},
        'p2': {'o': 1, 'fill': YELLOW},
        'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1},
    })
    sc.change(bi(f'In a box with points spread evenly from zero to one, holding 1% of the volume in d = 2 dimensions takes a square of side {l_d2:.1f}.',
                 f'在各轴从零到一、点均匀分布的盒子里，二维（d = 2）时只需边长 {l_d2:.1f} 的小方格就能装下 1% 的体积。'), s1)

    # Step 2: d = 10 -> 0.631
    sc.change(bi(f'Raise the dimension to d = 10, and capturing that same 1% volume already requires side length {l_d10:.3f} along every axis.',
                 f'升到十维（d = 10）后，同样只装 1% 的体积，就需要在每个方向上跨过 {l_d10:.3f} 的宽度。'), {
        'p2': {'fill': TEAL}, 'r1': {'fill': TEAL},
        'p10': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: d = 100 -> 0.955 approaching dashed ℓ = 1 ceiling
    sc.change(bi(f'By d = 100, the side reaches {l_d100:.3f}—nearly the full width 1—so a "1% neighborhood" spans almost every coordinate.',
                 f'到一百维（d = 100）时边长升至 {l_d100:.3f}，逼近总宽 1——所谓“1% 邻域”几乎铺满每一维。'), {
        'p10': {'fill': PURPLE}, 'r2': {'fill': PURPLE},
        'ceil': {'o': 1, 'stroke': YELLOW},
        'p100': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small calculation, uniform data spread thin, but real data with low-dimensional structure may behave differently.',
                 '在这个小算例里，均匀分布在高维会变稀疏，但具备低维内在结构的真实数据可能表现不同。'), {
        'ceil': {'stroke': GREY}, 'p100': {'fill': RED}, 'r3': {'fill': RED},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('scaling-flips-nearest-neighbor', scene_scaling_flips_nearest_neighbor),
                 ('unit-cube-side-length', scene_unit_cube_side_length)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
