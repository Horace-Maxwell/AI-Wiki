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

def _fmt_pt(c):
    return '(' + ','.join(str(v).replace('-', '−') for v in c) + ')'

OUT = R / 'public' / 'anim' / 'kmeans'
dims = {}


def scene_two_local_solutions_on_four_kiosks():
    sc = Scene(bi('Four kiosks: two Lloyd stationary solutions',
                  '四个服务亭：Lloyd 的两个驻点解'), h=308)

    ax = Axes(sc, 'ax', x=42, y=52, w=186, h=136,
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
    sc.rect('card', 238, 48, 148, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 68, bi('Two starts, K = 2', '两种起点（K = 2）'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 95, bi('Start A, B (rows):', '起点 A, B（上下）：'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 312, 114, f'SSE = {h_sse} (d = {d_h})', size=13, color=WHITE, weight=700, o=0)
    sc.text('r3', 312, 144, bi('Start A, C (cols):', '起点 A, C（左右）：'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 312, 163, f'SSE = {v_sse} (d = {d_v})', size=13, color=WHITE, weight=700, o=0)
    sc.text('r5', 312, 188, bi(f'{n_parts} partitions: min {min_sse}', f'{n_parts} 种划分最小为 {min_sse}'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi(f'SSE {h_sse} is a local minimum, not an unfinished run',
               f'SSE = {h_sse} 是局部最小值，不是少算了一轮'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Four kiosks
    s1 = ax.show(1)
    for i in range(4):
        s1[f'pt-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'pl-{i}'] = {'o': 1, 'fill': YELLOW}
    s1.update({'card': {'o': 1}, 'ch': {'o': 1}})
    sc.change(bi('Four kiosks sit at A=(−2,−1), B=(−2,1), C=(2,−1), D=(2,1); we place K = 2 centers to minimize squared Euclidean distance.',
                 '四个服务亭位于 A=(−2,−1)、B=(−2,1)、C=(2,−1)、D=(2,1)，用 K = 2 个中心最小化平方欧氏距离和。'), s1)

    # Step 2: Start A, B -> horizontal grouping, centers (0,-1) & (0,1), SSE = 16
    s2 = {'h-l0': {'o': 1, 'stroke': YELLOW}, 'h-l1': {'o': 1, 'stroke': YELLOW},
          'hc-0': {'o': 1, 'fill': YELLOW}, 'hc-1': {'o': 1, 'fill': YELLOW},
          'r1': {'o': 1}, 'r2': {'o': 1, 'fill': YELLOW}}
    for i in range(4):
        s2[f'pt-{i}'] = {'stroke': BLUE}
        s2[f'pl-{i}'] = {'fill': WHITE}
    sc.change(bi(f'Starting at A and B pairs the bottom and top rows with centers {_fmt_pt(h_c0)} and {_fmt_pt(h_c1)}: every point is {d_h} units away, stopping at SSE = {h_sse}.',
                 f'从 A、B 出发会按上下两排分组，中心移到 {_fmt_pt(h_c0)} 和 {_fmt_pt(h_c1)}：每点距离为 {d_h}，停在局部最小 SSE = {h_sse}。'), s2)

    # Step 3: Start A, C -> vertical grouping, centers (-2,0) & (2,0), SSE = 4
    sc.change(bi(f'Starting at A and C pairs left and right columns with centers {_fmt_pt(v_c0)} and {_fmt_pt(v_c1)}: every point is {d_v} unit away, achieving the global best SSE = {v_sse}.',
                 f'从 A、C 出发按左右两列分组，中心位于 {_fmt_pt(v_c0)} 和 {_fmt_pt(v_c1)}：每点距离为 {d_v}，达到全局最优 SSE = {v_sse}。'), {
        'h-l0': {'stroke': RED, 'o': 0.35}, 'h-l1': {'stroke': RED, 'o': 0.35},
        'hc-0': {'fill': RED, 'o': 0.45}, 'hc-1': {'fill': RED, 'o': 0.45},
        'r2': {'fill': WHITE},
        'v-l0': {'o': 1, 'stroke': YELLOW}, 'v-l1': {'o': 1, 'stroke': YELLOW},
        'vc-0': {'o': 1, 'fill': YELLOW}, 'vc-1': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1}, 'r4': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi(f'At SSE = {h_sse} every nearest-center choice is strict and each center equals its group mean: Lloyd stops because its rule checks stability, not all {n_parts} partitions.',
                 f'在 SSE = {h_sse} 处每个最近中心选择都严格成立且中心已是均值：Lloyd 停止是因为只检查当前分配是否稳定，不比较全部 {n_parts} 种划分。'), {
        'v-l0': {'stroke': TEAL}, 'v-l1': {'stroke': TEAL},
        'vc-0': {'fill': TEAL}, 'vc-1': {'fill': TEAL},
        'r4': {'fill': WHITE},
        'h-l0': {'stroke': YELLOW, 'o': 1}, 'h-l1': {'stroke': YELLOW, 'o': 1},
        'hc-0': {'fill': YELLOW, 'o': 1}, 'hc-1': {'fill': YELLOW, 'o': 1},
        'r2': {'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_monotone_descent_and_empty_cluster():
    sc = Scene(bi('Monotone SSE traces & empty cluster',
                  'SSE 单调下降轨迹与空簇边界情形'), h=308)

    ax = Axes(sc, 'ax', x=44, y=54, w=182, h=124,
              xlim=(-0.4, 2.4), ylim=(0.0, 36.0),
              xticks=[], yticks=[0, 12, 24, 36],
              xlabel='', ylabel=bi('SSE', 'SSE 误差'), shown=False)
    sc.text('xl-t', 135, ax.Y(0) + 36, bi('Lloyd stage', 'Lloyd 步骤'), size=13, color=GREY, o=0)

    stage_lbls = [bi('init', '初分'), bi('mean', '均值'), bi('check', '复核')]
    for i, lbl in enumerate(stage_lbls):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 16, lbl, size=13, color=GREY, o=0)

    # Horizontal trace (32, 16, 16)
    h_pts = [(ax.X(i), ax.Y(float(v))) for i, v in enumerate(h_tr)]
    sc.polyline('lh', h_pts, color=RED, sw=2.2, o=0)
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
    sc.text('ch', 311, 68, bi('Exact program checks', '程序精确核验'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 311, 94, f'A,B: ({h_tr[0]},{h_tr[1]},{h_tr[2]})', size=13, color=RED, weight=700, o=0)
    sc.text('r2', 311, 117, f'A,C: ({v_tr[0]},{v_tr[1]},{v_tr[2]})', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 311, 146, bi('4×(3,3), 2 same:', '4 个 (3,3)、同中心：'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 311, 166, bi(f'labels {dup["labels"]}', f'标签 {dup["labels"]}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r5', 311, 188, bi(f'cluster 1 empty, SSE={dup["sse"]}', f'簇 1 为空，SSE={dup["sse"]}'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('K ≤ n does not guarantee K occupied clusters',
               '即使 K ≤ n，也不能保证最终有 K 个非空簇'),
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
    sc.change(bi(f'Starting at A and B records trace ({h_tr[0]}, {h_tr[1]}, {h_tr[2]}): the mean update drops SSE from {h_tr[0]} to {h_tr[1]}, then reassignment confirms stability.',
                 f'以 A、B 为起点记录轨迹 ({h_tr[0]}, {h_tr[1]}, {h_tr[2]})：均值更新把 SSE 从 {h_tr[0]} 降到 {h_tr[1]}，再次分配不变而停止。'), s1)

    # Step 2: Vertical trace (8, 4, 4)
    s2 = {'lh': {'stroke': RED}, 'lh-0': {'fill': RED}, 'lh-2': {'fill': RED}, 'r1': {'fill': RED},
          'lv': {'o': 1, 'stroke': YELLOW}, 'lv-0': {'o': 1, 'fill': YELLOW}, 'lv-2': {'o': 1, 'fill': YELLOW},
          'r2': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s2[f'ph-{i}'] = {'fill': RED, 'stroke': RED}
        s2[f'pv-{i}'] = {'o': 1, 'fill': YELLOW, 'stroke': YELLOW}
    sc.change(bi(f'Starting at A and C records ({v_tr[0]}, {v_tr[1]}, {v_tr[2]}): both traces are nonincreasing, reaching different stationary costs.',
                 f'以 A、C 为起点记录轨迹 ({v_tr[0]}, {v_tr[1]}, {v_tr[2]})：两条轨迹都单调不增，却到达了不同的驻点代价。'), s2)

    # Step 3: Duplicate centers / identical points -> empty cluster
    s3 = {'lv': {'stroke': TEAL}, 'lv-0': {'fill': TEAL}, 'lv-2': {'fill': TEAL}, 'r2': {'fill': TEAL},
          'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s3[f'pv-{i}'] = {'fill': TEAL, 'stroke': TEAL}
    sc.change(bi(f'With four identical points (3,3) and duplicate centers, the first-index tie rule assigns labels {dup["labels"]}, leaving cluster 1 empty at SSE = {dup["sse"]}.',
                 f'四个相同的点 (3,3) 配上两个相同初始中心时，首索引并列规则给出标签 {dup["labels"]}，簇 1 为空且 SSE = {dup["sse"]}。'), s3)

    # Step 4: Takeaway
    sc.change(bi('Retaining an empty cluster’s old center preserves monotone descent, but even K ≤ n does not guarantee K occupied clusters without extra rules.',
                 '空簇保留原中心可保持目标单调不增，但即便 K ≤ n，没有额外规则也不能保证最终得到 K 个非空簇。'), {
        'r3': {'fill': BLUE}, 'r4': {'fill': WHITE}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('two-local-solutions-on-four-kiosks', scene_two_local_solutions_on_four_kiosks),
                 ('monotone-descent-and-empty-cluster', scene_monotone_descent_and_empty_cluster)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
