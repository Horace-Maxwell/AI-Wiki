import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('vc-dimension')
inspect = ns['inspect']
thresholds = ns['thresholds']
intervals = ns['intervals']

res_thr = inspect(thresholds(4))
res_int = inspect(intervals(4))

tri_pts = ((0, 0), (2, 0), (0, 2))
tri_params = ((0, 0, -1), (0, 1, -1), (1, 0, -1), (1, 1, -1),
              (-1, -1, 1), (-1, 0, 1), (0, -1, 1), (0, 0, 1))
tri_table = tuple(tuple(int(a * x + b * y + c >= 0) for x, y in tri_pts)
                  for a, b, c in tri_params)
res_tri = inspect(tri_table)

OUT = R / 'public' / 'anim' / 'vc-dimension'
dims = {}


def scene_growth_functions_and_shattering():
    sc = Scene(bi('Growth Π(m) vs 2ᵐ on 4 ordered points',
                  '四点有序域上的增长函数 Π(m) 与 2ᵐ 对比'), h=308)

    ax = Axes(sc, 'ax', x=46, y=54, w=178, h=124,
              xlim=(-0.2, 4.2), ylim=(0.0, 17.5),
              xticks=[0, 1, 2, 3, 4], yticks=[0, 4, 8, 12, 16],
              xlabel='m', ylabel=bi('patterns', '标签模式数'), shown=False)

    ms = list(range(5))
    pow2 = [1 << m for m in ms]
    g_int = list(res_int['growth'])
    g_thr = list(res_thr['growth'])

    sc.polyline('c-2m', ax.pts(ms, pow2), color=GREY, sw=1.8, dash='4 3', o=0)
    sc.polyline('c-int', ax.pts(ms, g_int), color=TEAL, sw=2.3, o=0)
    sc.polyline('c-thr', ax.pts(ms, g_thr), color=BLUE, sw=2.3, o=0)

    # Peel-away markers: thresholds at m=2 (3 < 4), intervals at m=3 (7 < 8)
    sc.circle('p-t1', ax.X(1), ax.Y(g_thr[1]), 4.2, fill=BLUE, stroke=WHITE, sw=1.0, o=0)
    sc.circle('p-t2', ax.X(2), ax.Y(g_thr[2]), 4.5, fill=BLUE, stroke=WHITE, sw=1.1, o=0)
    sc.circle('p-i2', ax.X(2), ax.Y(g_int[2]), 4.2, fill=TEAL, stroke=WHITE, sw=1.0, o=0)
    sc.circle('p-i3', ax.X(3), ax.Y(g_int[3]), 4.5, fill=TEAL, stroke=WHITE, sw=1.1, o=0)

    # Right summary card
    sc.rect('card', 232, 48, 160, 154, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 68, bi('Exact inspect(N=4)', '精确检查 (N=4)'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 94, bi(f'2ᵐ: 1, 2, 4, 8, 16', '2ᵐ: 1, 2, 4, 8, 16'), size=13, color=GREY, weight=700, o=0)
    sc.text('r2', 312, 118, bi(f'Thresh VC={res_thr["dimension"]}: {g_thr[2]}<4', f'阈值 VC={res_thr["dimension"]}: {g_thr[2]}<4'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 312, 142, bi('Misses (1,0) @ m=2', 'm=2 缺 (1,0)'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 312, 166, bi(f'Interv VC={res_int["dimension"]}: {g_int[3]}<8', f'区间 VC={res_int["dimension"]}: {g_int[3]}<8'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 312, 188, bi('Misses (1,0,1) @ m=3', 'm=3 缺 (1,0,1)'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('VC dimension = last m where Π(m) still equals 2ᵐ',
               'VC 维就是增长函数 Π(m) 仍等于 2ᵐ 的最大点数'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 2^m upper envelope
    s1 = ax.show(1)
    s1.update({
        'card': {'o': 1}, 'ch': {'o': 1},
        'c-2m': {'o': 1, 'stroke': YELLOW}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('Shattering m points requires all 2ᵐ binary labelings: (1, 2, 4, 8, 16) for m = 0..4.',
                 '打散 m 个点需要实现全部 2ᵐ 种二元标签：m = 0..4 对应 (1, 2, 4, 8, 16)。'), s1)

    # Step 2: Thresholds match 2^m at m=1, fall below at m=2 (3 < 4, missing (1,0)) -> VC = 1
    sc.change(bi(f'Increasing thresholds have growth {g_thr}: they shatter 1 point (2 = 2¹) but miss (1, 0) on every pair (3 < 4), so VC = {res_thr["dimension"]}.',
                 f'递增阈值的增长函数为 {g_thr}：可打散 1 点（2 = 2¹），但在任意两点上都缺 (1, 0)（3 < 4），故 VC = {res_thr["dimension"]}。'), {
        'c-2m': {'stroke': GREY}, 'r1': {'fill': GREY},
        'c-thr': {'o': 1, 'stroke': YELLOW},
        'p-t1': {'o': 1, 'fill': YELLOW}, 'p-t2': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Intervals match 2^m at m=2, fall below at m=3 (7 < 8, missing (1,0,1)) -> VC = 2
    sc.change(bi(f'Single intervals have growth {g_int}: they shatter two points (4 = 2²), but all four triples miss (1, 0, 1) (7 < 8), so VC = {res_int["dimension"]}.',
                 f'区间增长 {g_int}：可打散两点（4 = 2²），但四个三点集均缺 (1, 0, 1)（7 < 8），故 VC = {res_int["dimension"]}。'), {
        'c-thr': {'stroke': BLUE}, 'p-t1': {'fill': BLUE}, 'p-t2': {'fill': BLUE},
        'r2': {'fill': BLUE}, 'r3': {'fill': BLUE},
        'c-int': {'o': 1, 'stroke': YELLOW},
        'p-i2': {'o': 1, 'fill': YELLOW}, 'p-i3': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Proving VC(H) = d takes both halves: one shattered d-point witness and a missing labeling blocking every (d + 1)-point set.',
                 '证明 VC(H) = d 需要上下两半：一组 d 点打散见证，以及排除所有 d + 1 点集的缺失标签。'), {
        'c-int': {'stroke': TEAL}, 'p-i2': {'fill': TEAL}, 'p-i3': {'fill': TEAL},
        'r4': {'fill': TEAL}, 'r5': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_planar_triangle_vs_four_points():
    sc = Scene(bi('Planar lines: shatter 3 points, blocked on 4',
                  '平面直线：可打散 3 点，任意 4 点受阻'), h=318)

    # Legend for point colours (teal = label 1, red = label 0; ZH 青色 = 1，红色 = 0)
    sc.circle('leg-1', 34, 30, 4.4, fill=TEAL, stroke=WHITE, sw=0.9, o=0)
    sc.text('leg-1t', 44, 34, bi('label 1', '青色 = 1'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.circle('leg-0', 124, 30, 4.4, fill=RED, stroke=WHITE, sw=0.9, o=0)
    sc.text('leg-0t', 134, 34, bi('label 0', '红色 = 0'), size=13, color=RED, weight=700, anchor='start', o=0)

    # Equal x and y scales: xlim=(-0.4, 2.6) span 3.0, ylim=(-0.4, 2.6) span 3.0, w=140, h=140
    ax = Axes(sc, 'ax', x=48, y=58, w=140, h=140,
              xlim=(-0.4, 2.6), ylim=(-0.4, 2.6),
              xticks=[0, 1, 2], yticks=[0, 1, 2],
              xlabel='x', ylabel='y', shown=False, equal=True)

    # Triangle edges
    sc.line('e01', ax.X(0), ax.Y(0), ax.X(2), ax.Y(0), color=DIM, sw=1.2, o=0)
    sc.line('e02', ax.X(0), ax.Y(0), ax.X(0), ax.Y(2), color=DIM, sw=1.2, o=0)
    sc.line('e12', ax.X(2), ax.Y(0), ax.X(0), ax.Y(2), color=DIM, sw=1.2, o=0)

    # Example affine separator x + y - 1 = 0 -> (0, 1) to (1, 0), extended slightly
    sc.line('sep', ax.X(-0.2), ax.Y(1.2), ax.X(1.2), ax.Y(-0.2), color=BLUE, sw=2.2, dash='5 3', o=0)

    # Compute each point's label from the rule x + y - 1 >= 0 (1 -> TEAL, 0 -> RED)
    sep_rule = lambda x, y: int(x + y - 1 >= 0)
    col_of = lambda lbl: TEAL if lbl == 1 else RED
    c_p0 = col_of(sep_rule(0, 0))   # 0 -> RED
    c_p1 = col_of(sep_rule(2, 0))   # 1 -> TEAL
    c_p2 = col_of(sep_rule(0, 2))   # 1 -> TEAL
    # Alternating diagonal labels on 4 points: (2,2) matches (0,0) = label 0 (RED)
    c_p3 = c_p0

    # 4th point (2, 2) and crossing diagonals (0,0)-(2,2) and (2,0)-(0,2)
    sc.line('diag1', ax.X(0), ax.Y(0), ax.X(2), ax.Y(2), color=c_p0, sw=2.0, o=0)
    sc.line('diag2', ax.X(2), ax.Y(0), ax.X(0), ax.Y(2), color=c_p1, sw=2.0, o=0)
    sc.circle('xpt', ax.X(1), ax.Y(1), 4.5, fill=YELLOW, stroke=WHITE, sw=1.1, o=0)

    # Points
    sc.circle('p0', ax.X(0), ax.Y(0), 5.0, fill=c_p0, stroke=WHITE, sw=1.0, o=0)
    sc.circle('p1', ax.X(2), ax.Y(0), 5.0, fill=c_p1, stroke=WHITE, sw=1.0, o=0)
    sc.circle('p2', ax.X(0), ax.Y(2), 5.0, fill=c_p2, stroke=WHITE, sw=1.0, o=0)
    sc.circle('p3', ax.X(2), ax.Y(2), 5.0, fill=c_p3, stroke=WHITE, sw=1.0, o=0)

    # Right summary card
    sc.rect('card', 214, 54, 178, 158, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 303, 74, bi('h(x,y) = 1[ax+by+c ≥ 0]', 'h = 1[ax+by+c ≥ 0]'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 303, 100, bi('Triangle (0,0),(2,0),(0,2)', '三角形 (0,0),(2,0),(0,2)'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 303, 122, bi(f'All {len(tri_table)} patterns (VC={res_tri["dimension"]})', f'全部 {len(tri_table)} 种标签 (VC={res_tri["dimension"]})'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 303, 150, bi('4 points: crossing diags', '四点：对角线相交'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 303, 172, bi('At (1,1): ≥0 and <0!', '(1,1) 处须同时 ≥0 与 <0'), size=13, color=RED, weight=700, o=0)
    sc.text('r5', 303, 196, bi('Geometry, not param #', '由几何决定而非参数个数'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('VC = 3 comes from planar geometry, not 3 parameters',
               'VC 维为 3 来自平面几何结构，而非有三个参数'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Noncollinear triangle (0,0), (2,0), (0,2)
    s1 = ax.show(1)
    s1.update({
        'leg-1': {'o': 1}, 'leg-1t': {'o': 1}, 'leg-0': {'o': 1}, 'leg-0t': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1},
        'e01': {'o': 1}, 'e02': {'o': 1}, 'e12': {'o': 1},
        'p0': {'o': 1, 'fill': YELLOW}, 'p1': {'o': 1, 'fill': YELLOW}, 'p2': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('The noncollinear triangle (0, 0), (2, 0), (0, 2) has three independent affine equations (whereas three collinear points cannot be shattered).',
                 '不共线三角形 (0, 0)、(2, 0)、(0, 2) 给出三个独立仿射方程（而三个共线点则无法打散）。'), s1)

    # Step 2: All 8 patterns realized (e.g. x + y - 1 >= 0) -> VC >= 3
    sc.change(bi(f'Eight integer triples (a, b, c) realize all {len(tri_table)} labelings on this triangle (e.g. x + y − 1 ≥ 0 separates (0, 0) from (2, 0), (0, 2)): VC ≥ {res_tri["dimension"]}.',
                 f'八组整系数 (a, b, c) 在该三角形上实现全部 {len(tri_table)} 种标签（如 x + y − 1 ≥ 0 分开 (0, 0) 与另两点）：VC ≥ {res_tri["dimension"]}。'), {
        'p0': {'fill': c_p0}, 'p1': {'fill': c_p1}, 'p2': {'fill': c_p2}, 'r1': {'fill': BLUE},
        'sep': {'o': 1, 'stroke': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: 4 points -> convex-quadrilateral case; with convex-hull case gives VC = 3
    sc.change(bi('Alternating diagonal labels force intersection (1, 1) to be both ≥ 0 and < 0 — the convex-quadrilateral case; with the convex-hull case this gives VC = 3.',
                 '对角线交替标签迫使交点 (1, 1) 同时 ≥ 0 又 < 0，这是凸四边形情形；加上凸包情形才得到 VC = 3。'), {
        'sep': {'o': 0}, 'e01': {'o': 0}, 'e02': {'o': 0}, 'e12': {'o': 0}, 'r2': {'fill': BLUE},
        'p3': {'o': 1, 'fill': c_p3},
        'diag1': {'o': 1, 'stroke': YELLOW}, 'diag2': {'o': 1, 'stroke': YELLOW},
        'xpt': {'o': 1},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Parameter count is representation-dependent (t = u + v adds a parameter without raising VC); geometry governs shattering.',
                 '参数个数依赖表示方式（t = u + v 增加参数却不提高 VC 维）；决定打散能力的是几何结构。'), {
        'diag1': {'stroke': c_p0}, 'diag2': {'stroke': c_p1}, 'xpt': {'fill': PURPLE},
        'r3': {'fill': RED}, 'r4': {'fill': RED}, 'r5': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('growth-functions-and-shattering', scene_growth_functions_and_shattering),
                 ('planar-triangle-vs-four-points', scene_planar_triangle_vs_four_points)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
