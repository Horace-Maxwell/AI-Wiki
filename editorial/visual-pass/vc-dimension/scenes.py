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
    sc = Scene(bi('When a rule family misses a pattern',
                  '一类规则从几个点开始凑不齐全部标签'), h=308)

    ax = Axes(sc, 'ax', x=46, y=54, w=178, h=124,
              xlim=(-0.2, 4.2), ylim=(0.0, 17.5),
              xticks=[0, 1, 2, 3, 4], yticks=[0, 4, 8, 12, 16],
              xlabel=bi('points m', '点数 m'), ylabel=bi('labelings', '可实现标签数'), shown=False)

    ms = list(range(5))
    pow2 = [1 << m for m in ms]
    g_int = list(res_int['growth'])
    g_thr = list(res_thr['growth'])

    sc.polyline('c-2m', ax.pts(ms, pow2), color=GREY, sw=1.8, dash='4 3', o=0)
    sc.polyline('c-int', ax.pts(ms, g_int), color=TEAL, sw=2.3, o=0)
    sc.polyline('c-thr', ax.pts(ms, g_thr), color=BLUE, sw=2.3, o=0)

    sc.circle('p-t1', ax.X(1), ax.Y(g_thr[1]), 4.2, fill=BLUE, stroke=WHITE, sw=1.0, o=0)
    sc.circle('p-t2', ax.X(2), ax.Y(g_thr[2]), 4.5, fill=BLUE, stroke=WHITE, sw=1.1, o=0)
    sc.circle('p-i2', ax.X(2), ax.Y(g_int[2]), 4.2, fill=TEAL, stroke=WHITE, sw=1.0, o=0)
    sc.circle('p-i3', ax.X(3), ax.Y(g_int[3]), 4.5, fill=TEAL, stroke=WHITE, sw=1.1, o=0)

    # Right summary card
    sc.rect('card', 232, 48, 160, 154, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 68, bi('4 points on a line', '直线上 4 个有序点'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 94, bi('All 2ᵐ: 1, 2, 4, 8, 16', '全部 2ᵐ：1, 2, 4, 8, 16'), size=13, color=GREY, weight=700, o=0)
    sc.text('r2', 312, 118, bi(f'Cutoff VC={res_thr["dimension"]}: {g_thr[2]} < 4', f'单侧分界 VC={res_thr["dimension"]}：{g_thr[2]} < 4'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 312, 142, bi('misses (1, 0) at m=2', '2 点缺 (1, 0)'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 312, 166, bi(f'Interval VC={res_int["dimension"]}: {g_int[3]} < 8', f'单段区间 VC={res_int["dimension"]}：{g_int[3]} < 8'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 312, 188, bi('misses (1, 0, 1) at m=3', '3 点缺 (1, 0, 1)'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('VC dimension = largest m hitting all 2ᵐ patterns',
               'VC 维就是还能凑齐全部 2ᵐ 种标签的最大点数 m'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: 2^m upper envelope
    s1 = ax.show(1)
    s1.update({
        'card': {'o': 1}, 'ch': {'o': 1},
        'c-2m': {'o': 1, 'stroke': YELLOW}, 'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('Labeling m fixed points in every possible 0-or-1 way (“shattering” them) demands all 2ᵐ patterns—doubling at every extra point.',
                 '把 m 个固定点打出每一种 0/1 标签组合（称为“打散”），需要凑齐全部 2ᵐ 种模式，每多一点就翻倍。'), s1)

    # Step 2: Cutoffs match 2^m at m=1, fall below at m=2 -> VC = 1
    sc.change(bi(f'Rising cutoff rules hit both labelings on 1 point, yet only three of four on two points (never 1 before 0), so VC dimension is {res_thr["dimension"]}.',
                 f'单侧递增分界能给 1 个点打出两种标签，在两点上却凑不齐“前 1 后 0”（四缺一），因此 VC 维是 {res_thr["dimension"]}。'), {
        'c-2m': {'stroke': GREY}, 'r1': {'fill': GREY},
        'c-thr': {'o': 1, 'stroke': YELLOW},
        'p-t1': {'o': 1, 'fill': YELLOW}, 'p-t2': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Intervals match 2^m at m=2, fall below at m=3 -> VC = 2
    sc.change(bi(f'Single intervals hit all four labelings on two points, yet only seven of eight on any triple (missing 1, 0, 1), so VC dimension is {res_int["dimension"]}.',
                 f'单段区间能打散任意两点，但在任何三点上都打不出 (1, 0, 1)（八缺一），因此 VC 维是 {res_int["dimension"]}。'), {
        'c-thr': {'stroke': BLUE}, 'p-t1': {'fill': BLUE}, 'p-t2': {'fill': BLUE},
        'r2': {'fill': BLUE}, 'r3': {'fill': BLUE},
        'c-int': {'o': 1, 'stroke': YELLOW},
        'p-i2': {'o': 1, 'fill': YELLOW}, 'p-i3': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In these exact examples, proving capacity d takes both halves: one d-point set where every labeling works, and a blocker at d + 1.',
                 '在这组精确例子里，证明容量等于 d 要有两半证据：一组能打散的 d 个点，以及挡住所有 d + 1 点集的缺口。'), {
        'c-int': {'stroke': TEAL}, 'p-i2': {'fill': TEAL}, 'p-i3': {'fill': TEAL},
        'r4': {'fill': TEAL}, 'r5': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_planar_triangle_vs_four_points():
    sc = Scene(bi('Lines shatter a triangle, never four points',
                  '平面直线能打散三角形，却打不散任意四点'), h=318)

    # Legend for point colours
    sc.circle('leg-1', 26, 30, 4.4, fill=TEAL, stroke=WHITE, sw=0.9, o=0)
    sc.text('leg-1t', 36, 34, bi('label 1 (teal)', '标签 1（青）'), size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.circle('leg-0', 142, 30, 4.4, fill=RED, stroke=WHITE, sw=0.9, o=0)
    sc.text('leg-0t', 152, 34, bi('label 0 (red)', '标签 0（红）'), size=13, color=RED, weight=700, anchor='start', o=0)

    ax = Axes(sc, 'ax', x=48, y=58, w=140, h=140,
              xlim=(-0.4, 2.6), ylim=(-0.4, 2.6),
              xticks=[0, 1, 2], yticks=[0, 1, 2],
              xlabel='x', ylabel='y', shown=False, equal=True)

    # Triangle edges
    sc.line('e01', ax.X(0), ax.Y(0), ax.X(2), ax.Y(0), color=DIM, sw=1.2, o=0)
    sc.line('e02', ax.X(0), ax.Y(0), ax.X(0), ax.Y(2), color=DIM, sw=1.2, o=0)
    sc.line('e12', ax.X(2), ax.Y(0), ax.X(0), ax.Y(2), color=DIM, sw=1.2, o=0)

    # Example separator x + y - 1 = 0
    sc.line('sep', ax.X(-0.2), ax.Y(1.2), ax.X(1.2), ax.Y(-0.2), color=BLUE, sw=2.2, dash='5 3', o=0)

    sep_rule = lambda x, y: int(x + y - 1 >= 0)
    col_of = lambda lbl: TEAL if lbl == 1 else RED
    c_p0 = col_of(sep_rule(0, 0))   # 0 -> RED
    c_p1 = col_of(sep_rule(2, 0))   # 1 -> TEAL
    c_p2 = col_of(sep_rule(0, 2))   # 1 -> TEAL
    c_p3 = c_p0

    # 4th point (2, 2) and crossing diagonals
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
    sc.text('ch', 303, 74, bi('Straight-line cuts', '平面直线切分'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 303, 100, bi('Triangle of 3 points:', '不共线的三角形三点：'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 303, 122, bi(f'all {len(tri_table)} patterns (VC = {res_tri["dimension"]})', f'全部 {len(tri_table)} 种标签（VC = {res_tri["dimension"]}）'),
            size=13, color=BLUE, weight=700, o=0)
    sc.text('r3', 303, 150, bi('4 corners: X diagonals', '四个角点：对角线相交'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 303, 172, bi('clash at crossing (1,1)', '交点 (1,1) 处正负冲突'), size=13, color=RED, weight=700, o=0)
    sc.text('r5', 303, 196, bi('Geometry, not knob count', '取决于几何而非参数个数'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 256, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 256 + 19 + 5,
            bi('VC = 3 comes from 2D geometry, not 3 parameters',
               'VC 维等于 3 来自平面几何，不是因为有 3 个参数'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Noncollinear triangle
    s1 = ax.show(1)
    s1.update({
        'leg-1': {'o': 1}, 'leg-1t': {'o': 1}, 'leg-0': {'o': 1}, 'leg-0t': {'o': 1},
        'card': {'o': 1}, 'ch': {'o': 1},
        'e01': {'o': 1}, 'e02': {'o': 1}, 'e12': {'o': 1},
        'p0': {'o': 1, 'fill': YELLOW}, 'p1': {'o': 1, 'fill': YELLOW}, 'p2': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW},
    })
    sc.change(bi('Start with 3 points on a flat plane that form a triangle rather than sitting on one straight line.',
                 '先看平面上不共线的 3 个点，它们围成一个三角形（若三点共线就无法打散）。'), s1)

    # Step 2: All 8 patterns realized -> VC >= 3
    sc.change(bi(f'Straight lines can slice off every 0-or-1 combination on this triangle—all {len(tri_table)} patterns work, proving VC dimension is at least {res_tri["dimension"]}.',
                 f'用不同位置的直线去切这个三角形，0 与 1 的全部 {len(tri_table)} 种标签都能切出来，说明 VC 维至少是 {res_tri["dimension"]}。'), {
        'p0': {'fill': c_p0}, 'p1': {'fill': c_p1}, 'p2': {'fill': c_p2}, 'r1': {'fill': BLUE},
        'sep': {'o': 1, 'stroke': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: 4 points -> crossing diagonals clash
    sc.change(bi('Add a fourth corner and give opposite labels to the two crossing diagonals: no straight line can put both diagonals on opposite sides!',
                 '添上第四个角并让两条相交对角线异号：交点处要求正负同时成立，没有任何直线切得出来（包裹点情形同理）。'), {
        'sep': {'o': 0}, 'e01': {'o': 0}, 'e02': {'o': 0}, 'e12': {'o': 0}, 'r2': {'fill': BLUE},
        'p3': {'o': 1, 'fill': c_p3},
        'diag1': {'o': 1, 'stroke': YELLOW}, 'diag2': {'o': 1, 'stroke': YELLOW},
        'xpt': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Thus planar lines have VC dimension 3—set by flat-plane geometry, not parameter count (adding a redundant parameter adds 0 capacity).',
                 '因此平面直线的 VC 维是 3：决定容量的是几何形状，多凑冗余参数并不会提高打散能力。'), {
        'diag1': {'stroke': c_p0}, 'diag2': {'stroke': c_p1}, 'xpt': {'fill': PURPLE},
        'r3': {'fill': RED}, 'r4': {'fill': RED}, 'r5': {'o': 1, 'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('growth-functions-and-shattering', scene_growth_functions_and_shattering),
                 ('planar-triangle-vs-four-points', scene_planar_triangle_vs_four_points)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
