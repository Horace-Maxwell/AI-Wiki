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
    sc = Scene(bi('DBSCAN (ε=1, m=4): why #8 cannot bridge',
                  'DBSCAN（ε = 1, m = 4）：记录 8 为何不能搭桥'), h=308)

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
    sc.rect('card', 238, 48, 148, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 68, bi('ε = 1, m = 4', 'ε = 1, 门槛 = 4'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 94, bi('Core: C₀, C₁ (4 each)', '核心：C₀, C₁ 各 4 点'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 312, 118, f'N₁(8) = {nb8}', size=13, color=RED, weight=700, o=0)
    sc.text('r3', 312, 138, bi(f'|N₁(8)| = {len(nb8)} < 4', f'|N₁(8)| = {len(nb8)} < 4'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 312, 164, bi(f'#8 choices {mem8} → 0', f'#8 归属 {mem8} → 0'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r5', 312, 187, bi('#9 noise: label −1', '#9 噪声：标签 −1'), size=13, color=PURPLE, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Only core points expand; shared borders do not merge',
               '只有核心点可继续扩展；共同边界不会合并核心分量'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Left and right core components C0 and C1
    s1 = ax.show(1)
    for i in range(8):
        s1[f'p-{i}'] = {'o': 1, 'stroke': YELLOW}
    s1.update({'c0-l': {'o': 1, 'fill': YELLOW}, 'c1-l': {'o': 1, 'fill': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1}, 'r1': {'o': 1, 'fill': YELLOW}})
    sc.change(bi('Records 0–3 (left) and 4–7 (right) each have at least 4 closed-neighborhood points within ε = 1, forming two separate core components C₀ and C₁.',
                 '左侧记录 0–3 与右侧 4–7 在 ε = 1 内各有至少 4 个邻居（含自身），形成两个独立核心分量 C₀ 与 C₁。'), s1)

    # Step 2: Central point 8 touches 0 and 4 (count 3 < 4) -> non-core border
    s2 = {'c0-l': {'fill': BLUE}, 'c1-l': {'fill': TEAL}, 'r1': {'fill': TEAL},
          'nb-circ': {'o': 1, 'stroke': YELLOW}, 'p-8': {'o': 1, 'fill': YELLOW},
          'p8-l': {'o': 1, 'fill': YELLOW},
          'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}}
    for i in range(4):
        s2[f'p-{i}'] = {'stroke': BLUE}
    for i in range(4, 8):
        s2[f'p-{i}'] = {'stroke': TEAL}
    sc.change(bi(f'Record 8 at (0, 0) has closed neighborhood {nb8}: {len(nb8)} < 4, so it is a border point touching both crowds and cannot expand across the gap.',
                 f'原点记录 8 的闭邻域为 {nb8}，计数 {len(nb8)} < 4，它是碰触两群的边界点，不能把连接继续传过去。'), s2)

    # Step 3: Shared border hard label convention + distant noise #9
    sc.change(bi(f'Record 8 keeps both possible memberships {mem8} and receives hard label 0 by smallest-index order; distant record 9 at (4, 4) gets noise label −1.',
                 f'记录 8 保留两种可能归属 {mem8} 并按最小编号约定拿到标签 0；远处的记录 9 (4, 4) 没有核心邻居，标签为 −1。'), {
        'nb-circ': {'stroke': GREY}, 'p-8': {'fill': RED}, 'p8-l': {'fill': RED},
        'r2': {'fill': RED}, 'r3': {'fill': RED},
        'p9-l': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Core membership is order-invariant, while a shared border’s hard label depends on encounter order; noise is a parameter result, not a fault verdict.',
                 '核心成员关系与行序无关，共同边界的硬标签则依赖顺序约定；噪声只是参数结果，不是故障定论。'), {
        'p9-l': {'fill': PURPLE}, 'r4': {'fill': WHITE}, 'r5': {'fill': PURPLE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_parameter_and_new_record_flip():
    sc = Scene(bi('m = 3 or +1 row merges both crowds',
                  '降门槛至 m = 3 或增一行数据如何合并两群'), h=308)

    ax = Axes(sc, 'ax', x=46, y=54, w=186, h=124,
              xlim=(-0.6, 3.6), ylim=(0.0, 2.6),
              xticks=[], yticks=[0, 1, 2],
              xlabel='', ylabel=bi('core groups', '核心分量数'), shown=False)
    sc.text('xl-t', 139, ax.Y(0) + 36, bi('DBSCAN run', 'DBSCAN 配置'), size=13, color=GREY, o=0)

    runs = [
        ('m=4', n_base, BLUE),
        ('m=3', n_m3, TEAL),
        (bi('+row', '加行'), n_extra, RED),
        ('ε=0', n_dup, PURPLE),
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
    sc.rect('card', 240, 48, 146, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 313, 68, bi('Core components', '核心分量变化'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 313, 94, bi(f'm=4: {n_base} ({s_base})', f'm=4：{n_base} 组 ({s_base_zh})'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 313, 118, bi(f'm=3: {n_m3} ({s_m3})', f'm=3：{n_m3} 组 ({s_m3})'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 313, 144, bi(f'+(0,0): {n_extra} ({s_extra})', f'加(0,0)：{n_extra} 组 ({s_extra})'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 313, 170, bi('4×(2,2), ε=0: all core', '4×(2,2), ε=0：全核心'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r5', 313, 190, bi('Counts include self', '局部计数包含自身'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('One new row can merge old clusters; rerun ≠ frozen',
               '新增一行可改变旧分组；重跑 DBSCAN ≠ 附着到固定簇'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Baseline m = 4 -> 2 core components
    s1 = ax.show(1)
    s1.update({'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
               'b-0': {'o': 1, 'stroke': YELLOW}, 'l-0': {'o': 1, 'fill': YELLOW},
               'r1': {'o': 1, 'fill': YELLOW}})
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    sc.change(bi(f'At ε = 1, m = 4, central record 8 has only {len(nb8)} neighbors, leaving {n_base} separate core components: {rep_base["core_components"][0]} and {rep_base["core_components"][1]}.',
                 f'在 ε = 1、m = 4 下，记录 8 只有 {len(nb8)} 个邻居，因此存在 {n_base} 个独立核心分量：{rep_base["core_components"][0]} 与 {rep_base["core_components"][1]}。'), s1)

    # Step 2: Lowering m to 3 turns record 8 into a core bridge -> 1 component
    sc.change(bi(f'Lowering min_samples to 3 makes record 8 core ({len(nb8)} ≥ 3), providing a valid bridge that merges both crowds into {n_m3} core component ({s_m3}).',
                 f'把 min_samples 降到 3 后，记录 8 成为核心点（{len(nb8)} ≥ 3），合法连通两群，合并为 {n_m3} 个核心分量 ({s_m3})。'), {
        'b-0': {'stroke': BLUE}, 'l-0': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'b-1': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Adding one extra (0,0) at m = 4 merges all into 1 component
    sc.change(bi(f'Keeping m = 4 and adding one row at (0, 0) also merges all into {n_extra} core component ({s_extra}).',
                 f'保持 m = 4 并在 (0, 0) 再加一行，同样合并为 {n_extra} 个核心分量 ({s_extra})。'), {
        'b-1': {'stroke': TEAL}, 'l-1': {'fill': TEAL}, 'r2': {'fill': TEAL},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Four duplicates at (2, 2) with ε = 0 are all core because counts include self
    sc.change(bi(f'Four duplicates at (2, 2) with ε = 0 form {n_dup} all-core component because local counts include each point itself.',
                 f'ε = 0 时四条相同的 (2, 2) 记录构成 {n_dup} 个全核心分量，因为局部计数包含每个点自身。'), {
        'b-2': {'stroke': RED}, 'l-2': {'fill': RED}, 'r3': {'fill': RED},
        'b-3': {'o': 1, 'stroke': YELLOW}, 'l-3': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 5: Takeaway
    sc.change(bi('Because one new record can alter old clusters, rerunning DBSCAN differs from attaching a query to a frozen group; removing duplicates also changes counts.',
                 '因新增一行就可能改变旧记录分组，重跑 DBSCAN 不同于附着到固定簇；悄悄去重也会改变局部计数。'), {
        'b-3': {'stroke': PURPLE}, 'l-3': {'fill': PURPLE},
        'r4': {'fill': PURPLE}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('core-border-noise-bridge', scene_core_border_noise_bridge),
                 ('parameter-and-new-record-flip', scene_parameter_and_new_record_flip)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
