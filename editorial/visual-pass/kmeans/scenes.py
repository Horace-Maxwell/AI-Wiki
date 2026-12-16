import json, math, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('kmeans')
lloyd = ns['lloyd']

points = [(-2, -1), (-2, 1), (2, -1), (2, 1)]
names = ['A', 'B', 'C', 'D']
horiz = lloyd(points, [points[0], points[1]])
vert = lloyd(points, [points[0], points[2]])
dup = lloyd([(3, 3)] * 4, [(3, 3), (3, 3)])

h_sse, v_sse = horiz['sse'], vert['sse']
h_tr, v_tr = horiz['trace'], vert['trace']
h_c0, h_c1 = horiz['centers']
v_c0, v_c1 = vert['centers']
d_h = math.isqrt(int(h_sse // len(points)))
d_v = math.isqrt(int(v_sse // len(points)))


def _group_sse(idxs):
    m = len(idxs)
    cx = sum((F(points[i][0]) for i in idxs), F()) / m
    cy = sum((F(points[i][1]) for i in idxs), F()) / m
    return sum(((points[i][0] - cx) ** 2 + (points[i][1] - cy) ** 2 for i in idxs), F())


part_sses = [
    _group_sse([i for i in range(len(points)) if mask & (1 << i)]) +
    _group_sse([i for i in range(len(points)) if not (mask & (1 << i))])
    for mask in range(1, 1 << (len(points) - 1))
]
n_parts, min_sse = len(part_sses), min(part_sses)

OUT = R / 'public' / 'anim' / 'kmeans'
dims = {}


def scene_two_local_solutions_on_four_kiosks():
    sc = Scene(bi('Four points, two stable k-means answers',
                  '同样的四个点，起点不同会停在两种分组'), h=308)

    ax = Axes(sc, 'ax', x=42, y=52, w=184, h=136,
              xlim=(-3.1, 3.1), ylim=(-2.1, 2.1),
              xticks=[-2, 0, 2], yticks=[-2, 0, 2],
              xlabel='x₁', ylabel='x₂', shown=False)

    # Horizontal grouping segments (A-C to (0,-1), B-D to (0,1))
    sc.line('h-l0', ax.X(-2), ax.Y(-1), ax.X(2), ax.Y(-1), color=RED, sw=1.8, dash='4 3', o=0)
    sc.line('h-l1', ax.X(-2), ax.Y(1), ax.X(2), ax.Y(1), color=RED, sw=1.8, dash='4 3', o=0)
    sc.circle('hc-0', ax.X(float(h_c0[0])), ax.Y(float(h_c0[1])), r=5.0, fill=RED, stroke=WHITE, sw=1.2, o=0)
    sc.circle('hc-1', ax.X(float(h_c1[0])), ax.Y(float(h_c1[1])), r=5.0, fill=RED, stroke=WHITE, sw=1.2, o=0)

    # Vertical grouping segments (A-B to (-2,0), C-D to (2,0))
    sc.line('v-l0', ax.X(-2), ax.Y(-1), ax.X(-2), ax.Y(1), color=TEAL, sw=2.0, o=0)
    sc.line('v-l1', ax.X(2), ax.Y(-1), ax.X(2), ax.Y(1), color=TEAL, sw=2.0, o=0)
    sc.circle('vc-0', ax.X(float(v_c0[0])), ax.Y(float(v_c0[1])), r=5.0, fill=TEAL, stroke=WHITE, sw=1.2, o=0)
    sc.circle('vc-1', ax.X(float(v_c1[0])), ax.Y(float(v_c1[1])), r=5.0, fill=TEAL, stroke=WHITE, sw=1.2, o=0)

    # Four kiosks with clear-space labels
    offs = [(-13, 14), (-13, -7), (13, 14), (13, -7)]
    for i, ((xv, yv), nm, (dx, dy)) in enumerate(zip(points, names, offs)):
        sc.circle(f'pt-{i}', ax.X(xv), ax.Y(yv), r=4.4, fill=BLUE, stroke=BLUE, o=0)
        sc.text(f'pl-{i}', ax.X(xv) + dx, ax.Y(yv) + dy, nm, size=13, color=WHITE, weight=700, o=0)

    # Right summary card
    sc.rect('card', 236, 48, 150, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 311, 68, bi('Two starts (2 groups)', '两种起点（分 2 组）'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 311, 95, bi('Start A, B (rows):', '起点 A, B（上下排）：'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 311, 114, bi(f'err² = {h_sse} (dist {d_h})', f'平方误差 {h_sse}（距 {d_h}）'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r3', 311, 144, bi('Start A, C (columns):', '起点 A, C（左右列）：'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 311, 163, bi(f'err² = {v_sse} (dist {d_v})', f'平方误差 {v_sse}（距 {d_v}）'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r5', 311, 188, bi(f'{n_parts} splits: best is {min_sse}', f'{n_parts} 种分法最优为 {min_sse}'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi(f'Error {h_sse} is a stable trap, not an unfinished run',
               f'误差 {h_sse} 是稳定的局部最优，不是少算了一轮'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Four kiosks
    s1 = ax.show(1)
    for i in range(4):
        s1[f'pt-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'pl-{i}'] = {'o': 1, 'fill': YELLOW}
    s1.update({'card': {'o': 1}, 'ch': {'o': 1}})
    sc.change(bi('In this made-up map of four kiosks A, B, C, and D, we want 2 group centers with the smallest total squared distance.',
                 '在这张有 A、B、C、D 四个服务亭的虚构地图上，我们要找 2 个中心，使距离平方和最小。'), s1)

    # Step 2: Start A, B -> horizontal grouping, centers (0,-1) & (0,1), SSE = 16
    s2 = {'h-l0': {'o': 1, 'stroke': YELLOW}, 'h-l1': {'o': 1, 'stroke': YELLOW},
          'hc-0': {'o': 1, 'fill': YELLOW}, 'hc-1': {'o': 1, 'fill': YELLOW},
          'r1': {'o': 1}, 'r2': {'o': 1, 'fill': YELLOW}}
    for i in range(4):
        s2[f'pt-{i}'] = {'stroke': BLUE}
        s2[f'pl-{i}'] = {'fill': WHITE}
    sc.change(bi(f'Starting centers at A and B pairs the bottom and top rows: each kiosk sits {d_h} units from its center, stopping at squared error {h_sse}.',
                 f'把初始中心放在 A 和 B 会按上下两排分组：每个亭子距中心 {d_h} 个单位，停在平方误差 {h_sse}。'), s2)

    # Step 3: Start A, C -> vertical grouping, centers (-2,0) & (2,0), SSE = 4
    sc.change(bi(f'Starting at A and C pairs the left and right columns instead: each kiosk is {d_v} unit away, reaching the best possible error {v_sse}.',
                 f'改从 A 和 C 出发则会按左右两列分组：每个亭子距中心仅 {d_v} 个单位，达到全局最小误差 {v_sse}。'), {
        'h-l0': {'stroke': RED, 'o': 0.45}, 'h-l1': {'stroke': RED, 'o': 0.45},
        'hc-0': {'fill': RED, 'o': 0.55}, 'hc-1': {'fill': RED, 'o': 0.55},
        'r2': {'fill': WHITE},
        'v-l0': {'o': 1, 'stroke': YELLOW}, 'v-l1': {'o': 1, 'stroke': YELLOW},
        'vc-0': {'o': 1, 'fill': YELLOW}, 'vc-1': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi(f'In this small example, error {h_sse} is not unfinished: every point has its closest center, and k-means never checks all {n_parts} splits.',
                 f'在这个小例子里，误差 {h_sse} 并非没算完：每点都已归入最近中心，k-means 不会穷举全部 {n_parts} 种分法。'), {
        'v-l0': {'stroke': TEAL}, 'v-l1': {'stroke': TEAL},
        'vc-0': {'fill': TEAL}, 'vc-1': {'fill': TEAL},
        'r4': {'fill': WHITE},
        'h-l0': {'stroke': RED, 'o': 1}, 'h-l1': {'stroke': RED, 'o': 1},
        'hc-0': {'fill': RED, 'o': 1}, 'hc-1': {'fill': RED, 'o': 1},
        'r5': {'o': 1},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_monotone_descent_and_empty_cluster():
    sc = Scene(bi('Downhill error steps and an empty group',
                  '单调下降的误差轨迹与空簇情形'), h=308)

    ax = Axes(sc, 'ax', x=44, y=54, w=182, h=124,
              xlim=(-0.4, 2.4), ylim=(0.0, 36.0),
              xticks=[], yticks=[0, 12, 24, 36],
              xlabel='', ylabel=bi('error²', '平方误差'), shown=False)
    sc.text('xl-t', 135, ax.Y(0) + 36, bi('update step', '更新步骤'), size=13, color=GREY, o=0)

    stage_lbls = [bi('assign', '首轮归组'), bi('mean', '移到均值'), bi('recheck', '重新归组')]
    for i, lbl in enumerate(stage_lbls):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 16, lbl, size=13, color=GREY, o=0)

    # Horizontal trace (32, 16, 16)
    h_pts = [(ax.X(i), ax.Y(float(v))) for i, v in enumerate(h_tr)]
    sc.polyline('lh', h_pts, color=RED, sw=2.2, dash='4 3', o=0)
    for i, v in enumerate(h_tr):
        sc.circle(f'ph-{i}', ax.X(i), ax.Y(float(v)), r=4.2, fill=RED, stroke=RED, o=0)
    sc.text('lh-0', ax.X(0) + 8, ax.Y(float(h_tr[0])) + 2, f'{h_tr[0]}', size=13, color=RED, weight=700, anchor='start', o=0)
    sc.text('lh-2', ax.X(2) - 4, ax.Y(float(h_tr[2])) - 8, f'{h_tr[2]}', size=13, color=RED, weight=700, anchor='end', o=0)

    # Vertical trace (8, 4, 4)
    v_pts = [(ax.X(i), ax.Y(float(v))) for i, v in enumerate(v_tr)]
    sc.polyline('lv', v_pts, color=TEAL, sw=2.2, o=0)
    for i, v in enumerate(v_tr):
        sc.circle(f'pv-{i}', ax.X(i), ax.Y(float(v)), r=4.2, fill=TEAL, stroke=TEAL, o=0)
    sc.text('lv-0', ax.X(0) + 8, ax.Y(float(v_tr[0])) - 6, f'{v_tr[0]}', size=13, color=TEAL, weight=700, anchor='start', o=0)
    sc.text('lv-2', ax.X(2) - 4, ax.Y(float(v_tr[2])) - 8, f'{v_tr[2]}', size=13, color=TEAL, weight=700, anchor='end', o=0)

    # Right summary card
    sc.rect('card', 236, 48, 150, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 311, 68, bi('Exact step checks', '每步精确核查'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 311, 94, f'A, B: ({h_tr[0]}, {h_tr[1]}, {h_tr[2]})', size=13, color=RED, weight=700, o=0)
    sc.text('r2', 311, 117, f'A, C: ({v_tr[0]}, {v_tr[1]}, {v_tr[2]})', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 311, 146, bi('4 copies of (3, 3):', '4 个重合点 (3, 3)：'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 311, 166, bi('all go to group 0', '全部归入第 0 组'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r5', 311, 188, bi(f'group 1 empty, err {dup["sse"]}', f'第 1 组为空，误差 {dup["sse"]}'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Asking for K groups does not guarantee K full groups',
               '即使要求分 K 组，也不保证最终每一组都有样本'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Horizontal trace (32, 16, 16)
    s1 = ax.show(1)
    s1.update({'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
               'lh': {'o': 1, 'stroke': YELLOW}, 'lh-0': {'o': 1, 'fill': YELLOW}, 'lh-2': {'o': 1, 'fill': YELLOW},
               'r1': {'o': 1, 'fill': YELLOW}})
    for i in range(3):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'ph-{i}'] = {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}
    sc.change(bi(f'In our made-up kiosk run starting at A and B, moving centers to group averages cuts error from {h_tr[0]} to {h_tr[1]}, then stops at {h_tr[2]}.',
                 f'在从 A、B 出发的虚构运行中，把中心移到组均值让误差从 {h_tr[0]} 降到 {h_tr[1]}，复核不变后停在 {h_tr[2]}。'), s1)

    # Step 2: Vertical trace (8, 4, 4)
    s2 = {'lh': {'stroke': RED}, 'lh-0': {'fill': RED}, 'lh-2': {'fill': RED}, 'r1': {'fill': RED},
          'lv': {'o': 1, 'stroke': YELLOW}, 'lv-0': {'o': 1, 'fill': YELLOW}, 'lv-2': {'o': 1, 'fill': YELLOW},
          'r2': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s2[f'ph-{i}'] = {'fill': RED, 'stroke': RED}
        s2[f'pv-{i}'] = {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}
    sc.change(bi(f'Starting at A and C drops from {v_tr[0]} to {v_tr[1]} and holds at {v_tr[2]}: neither path ever climbs uphill, yet they settle at different heights.',
                 f'从 A、C 出发则从 {v_tr[0]} 降到 {v_tr[1]} 并停在 {v_tr[2]}：两条路径都只降不升，最终停在不同高度。'), s2)

    # Step 3: Duplicate centers / identical points -> empty cluster
    s3 = {'lv': {'stroke': TEAL}, 'lv-0': {'fill': TEAL}, 'lv-2': {'fill': TEAL}, 'r2': {'fill': TEAL},
          'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s3[f'pv-{i}'] = {'fill': TEAL, 'stroke': TEAL}
    sc.change(bi('Give four copies of (3, 3) two identical starting centers: ties send every point to group 0, leaving group 1 empty at zero error.',
                 '给四个重合点 (3, 3) 配两个相同初始中心时，并列规则把所有点归入第 0 组，第 1 组为空且误差为零。'), s3)

    # Step 4: Takeaway
    sc.change(bi('In this small example, keeping an empty group’s old center prevents uphill steps, and asking for 2 groups never guarantees 2 occupied ones.',
                 '在这个小例子里，空簇保留旧中心能保证误差不回升；即使指定分 2 组，也不保证最终两组都有点。'), {
        'r3': {'fill': BLUE}, 'r4': {'fill': WHITE}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('two-local-solutions-on-four-kiosks', scene_two_local_solutions_on_four_kiosks),
                 ('monotone-descent-and-empty-cluster', scene_monotone_descent_and_empty_cluster)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
