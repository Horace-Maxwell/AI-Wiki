import json, math, sys
from fractions import Fraction as F
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('hierarchical-clustering')
fit = ns['fit']
cut_k = ns['cut_k']
cut_height = ns['cut_height']

x = [0, 1, 4, 5, 9]
m_single = fit(x, 'single')
m_complete = fit(x, 'complete')
m_average = fit(x, 'average')
m_ward = fit(x, 'ward')

# First merge height and active groups after two merges
h_init = m_single['merges'][0][2]        # 1
gA, gB, gC = cut_k(m_single, 3)          # (0,1), (2,3), (4,)

# Competing third-merge distances and Ward deltas
s_bc = min(abs(x[i] - x[j]) for i in gB for j in gC)                                  # 4
a_bc = F(sum(abs(x[i] - x[j]) for i in gB for j in gC), len(gB) * len(gC))            # 9/2

def ward_delta(g1, g2):
    m1 = F(sum(x[i] for i in g1), len(g1))
    m2 = F(sum(x[i] for i in g2), len(g2))
    return F(len(g1) * len(g2), len(g1) + len(g2)) * (m1 - m2) ** 2

dw_bc = ward_delta(gB, gC)               # 27/2
dw_ab = ward_delta(gA, gB)               # 16

# Third merge levels (index 2)
lvl_s = m_single['merges'][2][2]         # 3
lvl_a = m_average['merges'][2][2]        # 4
lvl_c = m_complete['merges'][2][2]       # 5
lvl_w = m_ward['merges'][2][2]           # 27 (height-squared -> sqrt(27))
h_w = math.sqrt(float(lvl_w))            # 5.196...

h_cut = 4
h_cut_sq = h_cut * h_cut                 # 16
c2_s = cut_k(m_single, 2)                # ((0,1,2,3),(4,))
c2_c = cut_k(m_complete, 2)              # ((0,1),(2,3,4))
ch4_w = cut_height(m_ward, h_cut)        # ((0,1),(2,3),(4,))

tied = fit([0, 1, 2], 'single')
tied_h = tied['merges'][0][2]            # 1
tk2 = cut_k(tied, 2)                     # ((0,1),(2,))
th1 = cut_height(tied, tied_h)           # ((0,1,2),)

def fmt_cut_card(cut):
    return ' | '.join('(' + ','.join(map(str, g)) + ')' for g in cut)

def fmt_cut_cap(cut):
    return '(' + ', '.join('(' + ','.join(map(str, g)) + (',' if len(g) == 1 else '') + ')' for g in cut) + ')'

OUT = R / 'public' / 'anim' / 'hierarchical-clustering'
dims = {}


def scene_linkage_merges_on_five_offsets():
    sc = Scene(bi('Third merge on (0, 1, 4, 5, 9): A–B vs B–C',
                  '(0, 1, 4, 5, 9) 第三次合并：A–B 还是 B–C'), h=308)

    ax = Axes(sc, 'ax', x=20, y=54, w=210, h=124,
              xlim=(-0.6, 9.8), ylim=(0.0, 3.2),
              xticks=[0, 3, 6, 9], yticks=[],
              xlabel=bi('offset (min)', '时间偏移（分钟）'), ylabel='', shown=False)

    # First two merges: A=(0,1) and B=(4,5) at y=0.7
    y_pt = ax.Y(0.35)
    y_g1 = ax.Y(1.05)
    y_ab = ax.Y(2.15)
    y_bc = ax.Y(2.75)

    # Bracket A=(0,1)
    sc.polyline('br-a', [(ax.X(0), y_pt - 5), (ax.X(0), y_g1), (ax.X(1), y_g1), (ax.X(1), y_pt - 5)],
                color=BLUE, sw=1.8, o=0)
    sc.text('lbl-a', ax.X(0.5), y_g1 - 7, 'A', size=13, color=BLUE, weight=700, o=0)

    # Bracket B=(4,5)
    sc.polyline('br-b', [(ax.X(4), y_pt - 5), (ax.X(4), y_g1), (ax.X(5), y_g1), (ax.X(5), y_pt - 5)],
                color=TEAL, sw=1.8, o=0)
    sc.text('lbl-b', ax.X(4.5), y_g1 - 7, 'B', size=13, color=TEAL, weight=700, o=0)

    # Label C=(9)
    sc.text('lbl-c', ax.X(9), y_g1 - 7, 'C', size=13, color=PURPLE, weight=700, o=0)

    # Competing third merge 1: A-B (single=3, average=4)
    sc.polyline('m-ab', [(ax.X(0.5), y_g1 - 18), (ax.X(0.5), y_ab), (ax.X(4.5), y_ab), (ax.X(4.5), y_g1 - 18)],
                color=TEAL, sw=2.0, o=0)
    sc.text('t-ab', 24, y_ab - 6, bi(f'single {lvl_s}, avg {lvl_a}', f'单 {lvl_s} / 均 {lvl_a}'),
            size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Competing third merge 2: B-C (complete=5, ward=√27)
    sc.polyline('m-bc', [(ax.X(4.5), y_g1 - 18), (ax.X(4.5), y_bc), (ax.X(9), y_bc), (ax.X(9), y_g1 - 18)],
                color=RED, sw=2.0, dash='4 3', o=0)
    sc.text('t-bc', 232, y_bc - 6, bi(f'complete {lvl_c} / Ward √{lvl_w}', f'全 {lvl_c} / Ward √{lvl_w}'),
            size=13, color=RED, weight=700, anchor='end', o=0)

    # Five data dots
    cols = [BLUE, BLUE, TEAL, TEAL, PURPLE]
    for i, (xv, col) in enumerate(zip(x, cols)):
        sc.circle(f'pt-{i}', ax.X(xv), y_pt, r=4.4, fill=col, stroke=col, o=0)

    # Right summary card
    sc.rect('card', 238, 48, 148, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 68, bi('cut_k(2): row indices', 'cut_k(2) 行号'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 95, bi('Single / Avg:', '单联接 / 平均：'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 312, 114, fmt_cut_card(c2_s), size=13, color=WHITE, weight=700, o=0)
    sc.text('r3', 312, 144, bi('Complete / Ward:', '全联接 / Ward：'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 312, 163, fmt_cut_card(c2_c), size=13, color=WHITE, weight=700, o=0)
    sc.text('r5', 312, 188, bi(f'Same {len(x)} inputs', f'相同 {len(x)} 条输入'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Linkage & ties shape the tree; not a natural genealogy',
               '联接准则与同分决定树形；树状图不证明自然谱系'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: First two merges give A=(0,1), B=(4,5), C=(9)
    s1 = ax.show(1)
    for i in range(5):
        s1[f'pt-{i}'] = {'o': 1}
    s1.update({'br-a': {'o': 1, 'stroke': YELLOW}, 'lbl-a': {'o': 1, 'fill': YELLOW},
               'br-b': {'o': 1, 'stroke': YELLOW}, 'lbl-b': {'o': 1, 'fill': YELLOW},
               'lbl-c': {'o': 1, 'fill': YELLOW}, 'card': {'o': 1}, 'ch': {'o': 1}})
    sc.change(bi(f'All four linkages first merge (0, 1) and (4, 5) at height {h_init}, leaving active groups A = (0, 1), B = (4, 5), and C = (9).',
                 f'四种联接都先在高度 {h_init} 合并 (0, 1) 与 (4, 5)，形成三个当前组 A = (0, 1)、B = (4, 5)、C = (9)。'), s1)

    # Step 2: Single (3 vs 4) and average (4 vs 9/2) merge A-B
    sc.change(bi(f'Single linkage scores A–B at {lvl_s} (vs {s_bc} for B–C) and average scores {lvl_a} (vs {a_bc}): both join A and B, giving 2-group cut {fmt_cut_cap(c2_s)}.',
                 f'单联接对 A–B 评分 {lvl_s}（B–C 为 {s_bc}），平均联接评 {lvl_a}（B–C 为 {a_bc}）：两者都合并 A、B，两组切法得 {fmt_cut_cap(c2_s)}。'), {
        'br-a': {'stroke': BLUE}, 'lbl-a': {'fill': BLUE},
        'br-b': {'stroke': TEAL}, 'lbl-b': {'fill': TEAL}, 'lbl-c': {'fill': PURPLE},
        'm-ab': {'o': 1, 'stroke': YELLOW}, 't-ab': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Complete (tie 5, node-ID picks B-C) and Ward (27/2 vs 16, height sqrt(27)) merge B-C
    sc.change(bi(f'Complete linkage ties at {lvl_c} (node-ID rule joins B–C) and Ward strictly prefers B–C (Δ = {dw_bc} vs {dw_ab}, height √{lvl_w}), giving {fmt_cut_cap(c2_c)}.',
                 f'全联接均为 {lvl_c}（节点编号选 B–C），Ward 选 B–C（Δ={dw_bc}<{dw_ab}，高 √{lvl_w}），两组切法得 {fmt_cut_cap(c2_c)}。'), {
        'm-ab': {'stroke': TEAL, 'o': 0.35}, 't-ab': {'fill': TEAL, 'o': 0.45}, 'r2': {'fill': WHITE},
        'm-bc': {'o': 1, 'stroke': YELLOW}, 't-bc': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1},
    })

    # Step 4: Takeaway
    sc.change(bi('Identical observations yield different hierarchies under different linkages and tie conventions; a dendrogram records algorithm decisions, not a natural genealogy.',
                 '完全相同的观测在不同联接与同分约定下会形成不同层次；树状图记录算法决策，不证明自然谱系。'), {
        'm-bc': {'stroke': RED}, 't-bc': {'fill': RED}, 'r4': {'fill': WHITE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_ward_height_scale_and_tied_cuts():
    sc = Scene(bi(f'Height cut h = {h_cut}, Ward scale & tied merges',
                  f'高度切树 h = {h_cut}、Ward 尺度与同高合并'), h=308)

    ax = Axes(sc, 'ax', x=46, y=54, w=186, h=124,
              xlim=(-0.6, 3.6), ylim=(0.0, 6.4),
              xticks=[], yticks=[0, 2, 4, 6],
              xlabel='', ylabel=bi('height h', '合并高度 h'), shown=False)
    sc.text('xl-t', 139, ax.Y(0) + 36, bi('3rd merge height', '第 3 次合并高度'), size=13, color=GREY, o=0)

    bars = [
        (bi('Sing', '单'), float(lvl_s), str(lvl_s), TEAL),
        (bi('Avg', '均'), float(lvl_a), str(lvl_a), BLUE),
        (bi('Comp', '全'), float(lvl_c), str(lvl_c), RED),
        (bi('Ward', 'Ward 法'), h_w, f'√{lvl_w}', PURPLE),
    ]
    for i, (lbl, val, txt, col) in enumerate(bars):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 16, lbl, size=13, color=GREY, o=0)
        yv = ax.Y(val)
        sc.rect(f'b-{i}', cx - 14, yv, 28, ax.Y(0) - yv,
                fill=col, fill_opacity=0.75, stroke=col, sw=1.2, rx=2, o=0)
        sc.text(f'l-{i}', cx, yv - 6, txt, size=13, color=col, weight=700, o=0)

    # Cut threshold line at h = 4
    y_cut = ax.Y(float(h_cut))
    sc.line('cut-l', ax.X(-0.5), y_cut, ax.X(3.5), y_cut, color=WHITE, sw=1.6, dash='4 3', o=0)
    sc.text('cut-t', ax.X(0.05), y_cut - 7, f'h={h_cut}', size=13, color=WHITE, weight=700, o=0)

    # Right summary card
    sc.rect('card', 240, 48, 146, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 313, 68, bi('Ward & tied cuts', 'Ward 尺度与同高切法'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 313, 94, bi(f'Ward level {lvl_w} > {h_cut}²', f'Ward 层级 {lvl_w} > {h_cut}²'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2', 313, 114, bi(f'h={h_cut}: {len(ch4_w)} groups', f'h={h_cut} 得 {len(ch4_w)} 组'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r3', 313, 144, bi(f'Tied [0, 1, 2] (h={tied_h}):', f'同高 [0,1,2] (h={tied_h})：'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 313, 164, f'k=2: {fmt_cut_card(tk2)}', size=13, color=WHITE, weight=700, o=0)
    sc.text('r5', 313, 185, f'h={tied_h}: {fmt_cut_card(th1)}', size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Compare Ward level to h²; tied heights limit cut_height',
               'Ward 存储层级应比 h²；同高时高度切法无法表达所有 k'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Compare 3rd-merge heights against h = 4
    s1 = ax.show(1)
    s1.update({'xl-t': {'o': 1}, 'cut-l': {'o': 1, 'stroke': YELLOW}, 'cut-t': {'o': 1, 'fill': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1}})
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'b-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'l-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Against threshold h = {h_cut}, single ({lvl_s}) and average ({lvl_a}) perform the 3rd merge, whereas complete ({lvl_c}) and Ward (√{lvl_w} ≈ {h_w:.2f}) stop before it.',
                 f'面对阈值 h = {h_cut}，单联接（{lvl_s}）与平均联接（{lvl_a}）会完成第 3 次合并，而全联接（{lvl_c}）与 Ward（√{lvl_w} ≈ {h_w:.2f}）在此前停止。'), s1)

    # Step 2: Ward compares stored height-squared 27 against 4^2 = 16
    sc.change(bi(f'Ward stores height-squared {lvl_w} (= 2Δ_W) and compares it with {h_cut}² = {h_cut_sq} to match units, returning {len(ch4_w)} groups {fmt_cut_cap(ch4_w)}.',
                 f'Ward 存储高度平方 {lvl_w}（即 2Δ_W），并与 {h_cut}² = {h_cut_sq} 比较以统一单位，因此 h = {h_cut} 返回 {len(ch4_w)} 组 {fmt_cut_cap(ch4_w)}。'), {
        'cut-l': {'stroke': WHITE}, 'cut-t': {'fill': WHITE},
        'b-0': {'stroke': TEAL}, 'l-0': {'fill': TEAL},
        'b-1': {'stroke': BLUE}, 'l-1': {'fill': BLUE},
        'b-2': {'stroke': RED}, 'l-2': {'fill': RED},
        'b-3': {'stroke': YELLOW}, 'l-3': {'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Tied heights on [0, 1, 2]
    sc.change(bi(f'On [0, 1, 2], single linkage has two merges at height {tied_h}: cut_k(2) stops after one {fmt_cut_cap(tk2)}, while cut_height({tied_h}) takes both {fmt_cut_cap(th1)}.',
                 f'在 [0, 1, 2] 上，单联接两次合并高度均为 {tied_h}：两组切法在第一次后停下得 {fmt_cut_cap(tk2)}，高度 {tied_h} 切法包含两次得 {fmt_cut_cap(th1)}。'), {
        'b-3': {'stroke': PURPLE}, 'l-3': {'fill': PURPLE},
        'r1': {'fill': PURPLE}, 'r2': {'fill': WHITE},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Comparing Ward’s stored level directly to h mixes squared and linear units, and when merge heights tie, no single height cut expresses every k.',
                 '直接拿 Ward 存储层级比 h 会混淆平方与线性单位；合并高度相同时，水平高度阈值也无法表达每一个指定 k。'), {
        'r3': {'fill': BLUE}, 'r4': {'fill': WHITE}, 'r5': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('linkage-merges-on-five-offsets', scene_linkage_merges_on_five_offsets),
                 ('ward-height-scale-and-tied-cuts', scene_ward_height_scale_and_tied_cuts)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
