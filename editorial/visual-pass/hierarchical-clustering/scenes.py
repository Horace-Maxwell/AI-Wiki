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


OUT = R / 'public' / 'anim' / 'hierarchical-clustering'
dims = {}


def scene_linkage_merges_on_five_offsets():
    sc = Scene(bi('How merge rules split the same 5 points',
                  '同一组五点数据，合并规则不同树也不同'), h=308)

    ax = Axes(sc, 'ax', x=20, y=54, w=208, h=124,
              xlim=(-0.6, 9.8), ylim=(0.0, 3.2),
              xticks=[0, 3, 6, 9], yticks=[],
              xlabel=bi('time offset (minutes)', '时间偏移（分钟）'), ylabel='', shown=False)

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

    # Competing third merge 1: A-B
    sc.polyline('m-ab', [(ax.X(0.5), y_g1 - 18), (ax.X(0.5), y_ab), (ax.X(4.5), y_ab), (ax.X(4.5), y_g1 - 18)],
                color=TEAL, sw=2.0, o=0)
    sc.text('t-ab', 24, y_ab - 6, bi(f'near {lvl_s}, avg {lvl_a}', f'最近 {lvl_s} / 均 {lvl_a}'),
            size=13, color=TEAL, weight=700, anchor='start', o=0)

    # Competing third merge 2: B-C
    sc.polyline('m-bc', [(ax.X(4.5), y_g1 - 18), (ax.X(4.5), y_bc), (ax.X(9), y_bc), (ax.X(9), y_g1 - 18)],
                color=RED, sw=2.0, dash='4 3', o=0)
    sc.text('t-bc', 228, y_bc - 6, bi(f'farthest {lvl_c}, Ward √{lvl_w}', f'最远 {lvl_c} / Ward √{lvl_w}'),
            size=13, color=RED, weight=700, anchor='end', o=0)

    # Five data dots
    cols = [BLUE, BLUE, TEAL, TEAL, PURPLE]
    for i, (xv, col) in enumerate(zip(x, cols)):
        sc.circle(f'pt-{i}', ax.X(xv), y_pt, r=4.4, fill=col, stroke=col, o=0)

    # Right summary card
    sc.rect('card', 236, 48, 152, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 68, bi('2-group cut (rows)', '切成 2 组（行编号）'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 95, bi('Nearest / Average:', '最近邻 / 平均距离：'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 312, 114, fmt_cut_card(c2_s), size=13, color=WHITE, weight=700, o=0)
    sc.text('r3', 312, 144, bi('Farthest / Ward:', '最远邻 / Ward 准则：'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 312, 163, fmt_cut_card(c2_c), size=13, color=WHITE, weight=700, o=0)
    sc.text('r5', 312, 188, bi(f'Same {len(x)} points', f'完全相同的 {len(x)} 个点'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Merge & tie rules build the tree—not a family tree',
               '合并准则与同分约定决定树形——树状图不是自然族谱'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: First two merges give A=(0,1), B=(4,5), C=(9)
    s1 = ax.show(1)
    for i in range(5):
        s1[f'pt-{i}'] = {'o': 1}
    s1.update({'br-a': {'o': 1, 'stroke': YELLOW}, 'lbl-a': {'o': 1, 'fill': YELLOW},
               'br-b': {'o': 1, 'stroke': YELLOW}, 'lbl-b': {'o': 1, 'fill': YELLOW},
               'lbl-c': {'o': 1, 'fill': YELLOW}, 'card': {'o': 1}, 'ch': {'o': 1}})
    sc.change(bi(f'Made-up example: on five minute-offsets, all four rules first join the two closest pairs at gap {h_init}, leaving groups A, B and C.',
                 f'虚构例子：在这五个分钟偏移上，四种规则都先在距离 {h_init} 处合并两对最近邻，剩下 A、B、C 三组。'), s1)

    # Step 2: Nearest (3 vs 4) and average (4 vs 9/2) merge A-B
    sc.change(bi(f'Nearest-pair rule scores A–B {lvl_s} (B–C {s_bc}) and average-pair scores it {lvl_a} (B–C {a_bc}), so both merge A with B first.',
                 f'最近点对规则给 A–B 评 {lvl_s}（B–C 为 {s_bc}），平均点对评 {lvl_a}（B–C 为 {a_bc}），两者都先把 A 与 B 合并。'), {
        'br-a': {'stroke': BLUE}, 'lbl-a': {'fill': BLUE},
        'br-b': {'stroke': TEAL}, 'lbl-b': {'fill': TEAL}, 'lbl-c': {'fill': PURPLE},
        'm-ab': {'o': 1, 'stroke': YELLOW}, 't-ab': {'o': 1, 'fill': YELLOW},
        'r1': {'o': 1}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Farthest (tie 5, node-ID picks B-C) and Ward (27/2 vs 16, height sqrt(27)) merge B-C
    sc.change(bi(f'Farthest-pair ties at {lvl_c} (node-order rule picks B–C) and Ward prefers smaller error jump {dw_bc} over {dw_ab} (height √{lvl_w}).',
                 f'最远点对同为 {lvl_c}（按编号规则选 B–C），Ward 因平方误差增量 {dw_bc} 小于 {dw_ab} 也合并 B–C（高度 √{lvl_w}）。'), {
        'm-ab': {'stroke': TEAL, 'o': 0.35}, 't-ab': {'fill': TEAL, 'o': 0.45}, 'r2': {'fill': WHITE},
        'm-bc': {'o': 1, 'stroke': YELLOW}, 't-bc': {'o': 1, 'fill': YELLOW},
        'r3': {'o': 1}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, the exact same points produce different trees; a merge tree records rule choices, not a natural family history.',
                 '在这个小例子里，完全相同的观测会因规则不同长出不同的树；合并树只记录算法选择，不证明自然谱系。'), {
        'm-bc': {'stroke': RED}, 't-bc': {'fill': RED}, 'r4': {'fill': WHITE},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_ward_height_scale_and_tied_cuts():
    sc = Scene(bi('Cutting a merge tree by height vs count',
                  '按高度切树与按组数切树的注意点'), h=308)

    ax = Axes(sc, 'ax', x=46, y=54, w=182, h=124,
              xlim=(-0.6, 3.6), ylim=(0.0, 6.4),
              xticks=[], yticks=[0, 2, 4, 6],
              xlabel='', ylabel=bi('merge height', '合并高度'), shown=False)
    sc.text('xl-t', 137, ax.Y(0) + 36, bi('third merge height', '第三次合并高度'), size=13, color=GREY, o=0)

    bars = [
        (bi('Near', '最近'), float(lvl_s), str(lvl_s), TEAL),
        (bi('Avg', '平均'), float(lvl_a), str(lvl_a), BLUE),
        (bi('Far', '最远'), float(lvl_c), str(lvl_c), RED),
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
    sc.text('cut-t', ax.X(0.05), y_cut - 7, bi(f'cut {h_cut}', f'阈值 {h_cut}'), size=13, color=WHITE, weight=700, o=0)

    # Right summary card
    sc.rect('card', 238, 48, 150, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 313, 68, bi('Scale & tied heights', '单位尺度与同高合并'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 313, 94, bi(f'Ward {lvl_w} > {h_cut}² ({h_cut_sq})', f'Ward 层级 {lvl_w} > {h_cut}² ({h_cut_sq})'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r2', 313, 114, bi(f'cut {h_cut} → {len(ch4_w)} groups', f'高度 {h_cut} 切出 {len(ch4_w)} 组'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r3', 313, 144, bi(f'Tied 0,1,2 (height {tied_h}):', f'等距 0,1,2（高 {tied_h}）：'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 313, 164, bi(f'2 groups: {fmt_cut_card(tk2)}', f'切 2 组：{fmt_cut_card(tk2)}'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r5', 313, 185, bi(f'height {tied_h}: {fmt_cut_card(th1)}', f'切高 {tied_h}：{fmt_cut_card(th1)}'), size=13, color=TEAL, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Square the cut for Ward; ties skip group counts',
               'Ward 层级须比高度平方；同高合并会跳过某些组数'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Compare 3rd-merge heights against cut 4
    s1 = ax.show(1)
    s1.update({'xl-t': {'o': 1}, 'cut-l': {'o': 1, 'stroke': YELLOW}, 'cut-t': {'o': 1, 'fill': YELLOW},
               'card': {'o': 1}, 'ch': {'o': 1}})
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
        s1[f'b-{i}'] = {'o': 1, 'stroke': YELLOW}
        s1[f'l-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Cutting at height {h_cut} keeps the third merge for nearest ({lvl_s}) and average ({lvl_a}), while farthest and Ward (height {h_w:.2f}) stop earlier.',
                 f'按高度 {h_cut} 切树时，最近邻（{lvl_s}）与平均（{lvl_a}）会包含第三次合并，而最远邻与 Ward（约 {h_w:.2f}）在此前停下。'), s1)

    # Step 2: Ward compares stored height-squared 27 against 4^2 = 16
    sc.change(bi(f'Our Ward record stores squared height {lvl_w}, so a height-{h_cut} cut compares {lvl_w} against {h_cut_sq} in matching squared units, keeping three groups.',
                 f'Ward 记录存的是高度平方 {lvl_w}，因此高度 {h_cut} 切树会拿 {lvl_w} 与平方阈值 {h_cut_sq} 同单位比较，保留三个组。'), {
        'cut-l': {'stroke': WHITE}, 'cut-t': {'fill': WHITE},
        'b-0': {'stroke': TEAL}, 'l-0': {'fill': TEAL},
        'b-1': {'stroke': BLUE}, 'l-1': {'fill': BLUE},
        'b-2': {'stroke': RED}, 'l-2': {'fill': RED},
        'b-3': {'stroke': YELLOW}, 'l-3': {'fill': YELLOW},
        'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Tied heights on [0, 1, 2]
    sc.change(bi(f'On points zero, one, and two, both merges tie at height {tied_h}: asking for 2 groups stops after one merge, while cut {tied_h} joins all 3.',
                 f'在零、一、二这三个等距点上，两次合并高度同为 {tied_h}：要 2 组只做一次合并，按高度 {tied_h} 切则把 3 点全合在一起。'), {
        'b-3': {'stroke': PURPLE}, 'l-3': {'fill': PURPLE},
        'r1': {'fill': PURPLE}, 'r2': {'fill': WHITE},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Comparing Ward’s squared level straight against an unsquared cut mixes units, and tied merge heights cannot express every group count.',
                 '把 Ward 的平方层级直接与未平方的高度比较会混淆单位；遇到同高合并时，单一水平切线也无法切出所有组数。'), {
        'r3': {'fill': BLUE}, 'r4': {'fill': WHITE}, 'r5': {'fill': TEAL},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('linkage-merges-on-five-offsets', scene_linkage_merges_on_five_offsets),
                 ('ward-height-scale-and-tied-cuts', scene_ward_height_scale_and_tied_cuts)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
