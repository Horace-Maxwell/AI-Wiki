import json, math, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('dbscan')
dbscan = ns['dbscan']

points = ((-1, 0), (F(-3, 2), 0), (F(-3, 2), F(1, 4)), (F(-3, 2), F(-1, 4)),
          (1, 0), (F(3, 2), 0), (F(3, 2), F(1, 4)), (F(3, 2), F(-1, 4)),
          (0, 0), (4, 4))

rep_base = dbscan(points, 1, 4)
rep_m3 = dbscan(points, 1, 3)
rep_extra = dbscan(points + ((0, 0),), 1, 4)
rep_dup = dbscan(((2, 2),) * 4, 0, 4)

n_base = len(rep_base['core_components'])       # 2
n_m3 = len(rep_m3['core_components'])           # 1
n_extra = len(rep_extra['core_components'])     # 1
n_dup = len(rep_dup['core_components'])         # 1
nb8 = rep_base['neighbors'][8]                  # (0, 4, 8)
mem8 = rep_base['memberships'][8]               # (0, 1)

def fmt_group(g):
    parts, start, prev = [], g[0], g[0]
    for v in g[1:]:
        if v == prev + 1:
            prev = v
        else:
            parts.append(f'{start}–{prev}' if prev > start else str(start))
            start = prev = v
    parts.append(f'{start}–{prev}' if prev > start else str(start))
    return ','.join(parts)

def fmt_comps(comps):
    return ' | '.join(fmt_group(c) for c in comps)

s_base = fmt_comps(rep_base['core_components'])     # 0–3 | 4–7
s_base_zh = s_base.replace(' | ', '|')
s_m3 = fmt_comps(rep_m3['core_components'])         # 0–8
s_extra = fmt_comps(rep_extra['core_components'])   # 0–8,10

OUT = R / 'public' / 'anim' / 'dbscan'
dims = {}


def scene_core_border_noise_bridge():
    sc = Scene(bi('Why a middle border point cannot bridge',
                  '为什么中间的边界点不能搭桥合并'), h=308)

    # Equal-scale-ish view of crowds & origin; noise #9 (4,4) noted off-chart
    ax = Axes(sc, 'ax', x=42, y=52, w=186, h=136,
              xlim=(-2.1, 2.1), ylim=(-1.54, 1.54),
              xticks=[-2, -1, 0, 1, 2], yticks=[-1, 0, 1],
              xlabel='x₁', ylabel='x₂', shown=False)

    # Radius-1 circle around origin record 8 (0, 0)
    angs = [2 * math.pi * i / 72 for i in range(73)]
    cpts = [(ax.X(math.cos(a)), ax.Y(math.sin(a))) for a in angs]
    sc.polyline('nb-circ', cpts, color=YELLOW, sw=1.5, dash='4 3', o=0)

    # Left core component C0 (0..3) and right core component C1 (4..7)
    for i in range(4):
        sc.circle(f'p-{i}', ax.X(float(points[i][0])), ax.Y(float(points[i][1])),
                  r=4.2, fill=BLUE, stroke=BLUE, o=0)
    for i in range(4, 8):
        sc.circle(f'p-{i}', ax.X(float(points[i][0])), ax.Y(float(points[i][1])),
                  r=4.2, fill=TEAL, stroke=TEAL, o=0)

    sc.text('c0-l', ax.X(-1.45), ax.Y(0.75), f'C₀ ({fmt_group(rep_base["core_components"][0])})', size=13, color=BLUE, weight=700, o=0)
    sc.text('c1-l', ax.X(1.45), ax.Y(0.75), f'C₁ ({fmt_group(rep_base["core_components"][1])})', size=13, color=TEAL, weight=700, o=0)

    # Central border point 8 at (0, 0)
    sc.circle('p-8', ax.X(0), ax.Y(0), r=5.0, fill=RED, stroke=WHITE, sw=1.2, o=0)
    sc.text('p8-l', ax.X(0), ax.Y(-0.52), '#8 (0,0)', size=13, color=RED, weight=700, o=0)

    # Off-chart indicator for distant noise record 9 at (4, 4)
    sc.text('p9-l', ax.X(2.02), ax.Y(1.30), bi('#9 (4,4) ↗', '#9 (4,4) ↗'),
            size=13, color=PURPLE, weight=700, anchor='end', o=0)

    # Right summary card
    sc.rect('card', 236, 48, 152, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 68, bi('Radius 1, min 4 pts', '半径 1，最少 4 点'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 94, bi('Core: C₀, C₁ (4 each)', '核心群：C₀、C₁ 各 4 点'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 312, 118, bi(f'#8 sees {nb8}', f'#8 邻域 {nb8}'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 312, 138, bi(f'Count {len(nb8)} < 4: border', f'共 {len(nb8)} 点 < 4：边界点'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 312, 164, bi(f'#8 touches {mem8} → 0', f'#8 碰 {mem8} → 归 0'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r5', 312, 187, bi('#9 alone: noise −1', '#9 孤立：噪声 −1'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 246, 376, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Only core points expand; borders cannot merge',
               '只有核心点能继续扩展；共享边界点不会合并两群'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Left and right core components C0 and C1
    s1 = ax.show(1)
    for i in range(8):
        s1[f'p-{i}'] = {'o': 1, 'stroke': YELLOW}
    s1.update({'c0-l': {'o': 1, 'fill': YELLOW}, 'c1-l': {'o': 1, 'fill': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('In ten made-up points, left and right crowd points each have at least 4 points in radius 1 (counting self), forming core groups C₀ and C₁.',
                 '在十个虚构点中，左右两群的每个点在半径 1 内都至少有 4 个点（含自身），形成核心群 C₀ 与 C₁。'), s1)

    # Step 2: Central point 8 touches 0 and 4 (count 3 < 4) -> non-core border
    s2 = {'c0-l': {'fill': BLUE}, 'c1-l': {'fill': TEAL}, 'r1': {'fill': TEAL},
          'nb-circ': {'o': 1, 'stroke': YELLOW}, 'p-8': {'o': 1, 'fill': YELLOW},
          'p8-l': {'o': 1, 'fill': YELLOW},
          'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}}
    for i in range(4):
        s2[f'p-{i}'] = {'stroke': BLUE}
    for i in range(4, 8):
        s2[f'p-{i}'] = {'stroke': TEAL}
    sc.change(bi(f'The origin point sees {nb8}: only {len(nb8)} points, below the four-point core threshold, so this border point cannot merge the crowds.',
                 f'原点处的中间点邻域为 {nb8}，共 {len(nb8)} 个点（不足四点核心门槛），因此只是边界点，不能合并两群。'), s2)

    # Step 3: Shared border hard label convention + distant noise #9
    sc.change(bi(f'The shared border touches groups {mem8} and takes label {rep_base["labels"][8]} by order; the far point sees no core neighbor and gets noise label −1.',
                 f'中间边界点碰触核心群 {mem8}，按编号顺序归为标签 {rep_base["labels"][8]}；远处孤立点没有核心邻居，标为噪声 −1。'), {
        'nb-circ': {'stroke': GREY}, 'p-8': {'fill': RED}, 'p8-l': {'fill': RED},
        'r2': {'fill': RED}, 'r3': {'fill': RED},
        'p9-l': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Row order never changes core groups, though a shared border label may flip; noise only means ungrouped at this scale, not bad data.',
                 '行顺序不会改变核心群，但共享边界点的硬标签可能改变；“噪声”只表示该尺度下未成群，并非异常故障。'), {
        'p9-l': {'fill': PURPLE}, 'r4': {'fill': WHITE}, 'r5': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_parameter_and_new_record_flip():
    sc = Scene(bi('How a lower threshold or new point merges',
                  '调低门槛或新增一点如何合并两群'), h=308)

    ax = Axes(sc, 'ax', x=46, y=54, w=182, h=124,
              xlim=(-0.6, 3.6), ylim=(0.0, 2.6),
              xticks=[], yticks=[0, 1, 2],
              xlabel='', ylabel=bi('core groups', '核心群数'), shown=False)
    sc.text('xl-t', 137, ax.Y(0) + 36, bi('DBSCAN setting', 'DBSCAN 设置'), size=13, color=GREY, o=0)

    runs = [
        (bi('min 4', '最少4'), n_base, BLUE),
        (bi('min 3', '最少3'), n_m3, TEAL),
        (bi('+1 pt', '加1点'), n_extra, RED),
        ('r = 0', n_dup, PURPLE),
    ]
    for i, (lbl, cnt, col) in enumerate(runs):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 16, lbl, size=13, color=GREY, o=0)
        yv = ax.Y(cnt)
        sc.rect(f'b-{i}', cx - 14, yv, 28, ax.Y(0) - yv,
                fill=col, fill_opacity=0.75, stroke=col, sw=1.2, rx=2, o=0)
        sc.text(f'l-{i}', cx, yv - 6, f'{cnt}', size=13, color=col, weight=700, o=0)

    # Right summary card
    sc.rect('card', 236, 48, 152, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 68, bi('Core group count', '核心群数量变化'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 94, bi(f'min 4: {n_base} ({s_base})', f'最少 4：{n_base} 群 ({s_base_zh})'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 312, 118, bi(f'min 3: {n_m3} ({s_m3})', f'最少 3：{n_m3} 群 ({s_m3})'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 312, 144, bi(f'+(0,0): {n_extra} ({s_extra})', f'加(0,0)：{n_extra} 群 ({s_extra})'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 312, 170, bi('4×(2,2), r=0: core', '4个(2,2), r=0：核心'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 312, 190, bi('Count includes self', '邻居计数包含自身'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 12, 246, 376, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('One new point can merge old groups on rerun',
               '新增一点在重跑时就可能合并原有的旧分组'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Baseline m = 4 -> 2 core components
    s1 = ax.show(1)
    s1.update({'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
               'b-0': {'o': 1, 'stroke': YELLOW}, 'l-0': {'o': 1, 'fill': YELLOW},
               'r1': {'o': 1, 'fill': YELLOW}})
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    sc.change(bi(f'In our made-up dataset at radius 1 and minimum count 4, the origin point sees only {len(nb8)} points, leaving {n_base} separate core groups.',
                 f'在这组虚构数据中，半径为 1、最少邻居数为 4 时，原点只有 {len(nb8)} 个邻居，留下 {n_base} 个独立核心群。'), s1)

    # Step 2: Lowering m to 3 turns record 8 into a core bridge -> 1 component
    sc.change(bi(f'Lowering the minimum neighbor count to 3 turns that origin point into a core point ({len(nb8)} ≥ 3), bridging both crowds into {n_m3} group.',
                 f'把最少邻居数降到 3 后，原点也成了核心点（{len(nb8)} ≥ 3），搭起桥梁，把两群合并成 {n_m3} 个核心群。'), {
        'b-0': {'stroke': BLUE}, 'l-0': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'b-1': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Adding one extra (0,0) at m = 4 merges all into 1 component
    sc.change(bi(f'Keeping minimum count 4 but adding one more point at (0,0) makes both center points core and merges the crowds into {n_extra} group.',
                 f'保持最少 4 点不变，只在原点 (0,0) 新增一条记录，两个中心点都变成核心点，同样合并为 {n_extra} 个核心群。'), {
        'b-1': {'stroke': TEAL}, 'l-1': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Four duplicates at (2, 2) with ε = 0 are all core because counts include self
    sc.change(bi(f'Four identical points at (2,2) with radius 0 still form {n_dup} all-core group of 4 points, because each point counts itself as a neighbor.',
                 f'四条完全相同的 (2,2) 记录在半径 0 下仍构成 {n_dup} 个含 4 点的核心群，因为每个点都会把自身算进邻居数。'), {
        'b-2': {'stroke': RED}, 'l-2': {'fill': RED}, 'r3': {'fill': RED},
        'b-3': {'o': 1, 'stroke': YELLOW}, 'l-3': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Adding one row and rerunning DBSCAN can merge existing groups, and silently dropping duplicate rows changes local neighbor counts.',
                 '新增一行后重跑 DBSCAN 可能合并原有分组；悄悄删掉重复记录也会改变局部邻居计数。'), {
        'b-3': {'stroke': PURPLE}, 'l-3': {'fill': PURPLE},
        'r4': {'fill': PURPLE}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('core-border-noise-bridge', scene_core_border_noise_bridge),
                 ('parameter-and-new-record-flip', scene_parameter_and_new_record_flip)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
