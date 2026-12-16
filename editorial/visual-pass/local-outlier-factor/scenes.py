import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('local-outlier-factor')
fit_lof = ns['fit_lof']

# Scene 1: main 7-point example
pts = (0, 1, 2, 20, 22, 24, 60)
res = fit_lof(pts, 2)
dens = res['density']
lofs = res['lof']
mr_last = res['mean_reach'][-1]
nb_last = res['neighbors'][-1]
d_last = dens[-1]
lof_last = lofs[-1]

# Scene 2: ties, duplicates, and refit shift
tie_pts = (0, 1, -1, 4)
tie_r = fit_lof(tie_pts, 1)
tie_nbs = tie_r['neighbors'][0]
tie_vals = tuple(tie_pts[j] for j in tie_nbs)
dup1 = fit_lof((0, 0, 5), 1)
dup2 = fit_lof((0, 0, 5), 2)
ref_before = fit_lof((0, 1, 2, 8), 2)['lof'][3]
ref_after = fit_lof((0, 1, 2, 8, 9), 2)['lof'][3]

OUT = R / 'public' / 'anim' / 'local-outlier-factor'
dims = {}


def scene_local_density_vs_lof_scores():
    sc = Scene(bi('Comparing spacing with nearby neighbors',
                  '和身边的邻居比疏密，而不是看绝对距离'), h=308)

    ax = Axes(sc, 'ax', x=46, y=54, w=184, h=124,
              xlim=(-0.6, 6.6), ylim=(0, 12.2),
              xticks=[], yticks=[0, 4, 8, 12],
              xlabel='', ylabel=bi('score', '离群分数'), shown=False)
    sc.text('xl-t', 138, ax.Y(0) + 36, bi('position on line', '直线上的位置'), size=13, color=GREY, o=0)

    # Reference line at LOF = 1
    sc.line('ref1', ax.X(-0.5), ax.Y(1), ax.X(6.5), ax.Y(1), color=DIM, sw=1.2, dash='4 3', o=0)

    cols = [BLUE, BLUE, BLUE, TEAL, TEAL, TEAL, RED]
    for i, (xv, lv, col) in enumerate(zip(pts, lofs, cols)):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 16, str(xv), size=13, color=GREY, o=0)
        yv = ax.Y(float(lv))
        sc.rect(f'b-{i}', cx - 9, yv, 18, ax.Y(0) - yv,
                fill=col, fill_opacity=0.80, stroke=col, sw=1.2, rx=2, o=0)

    sc.text('lbl-g1', ax.X(0) - 8, ax.Y(float(lofs[1])) - 8, f'{lofs[0]}, {lofs[1]}, {lofs[2]}',
            size=13, color=BLUE, weight=700, anchor='start', o=0)
    sc.text('lbl-g2', ax.X(5) + 4, ax.Y(float(lofs[4])) - 28, f'{lofs[3]}, {lofs[4]}, {lofs[5]}',
            size=13, color=TEAL, weight=700, anchor='end', o=0)
    sc.text('lbl-60', ax.X(6) - 8, ax.Y(float(lof_last)) - 6, f'{lof_last}',
            size=13, color=RED, weight=700, anchor='end', o=0)

    # Right summary card
    sc.rect('card', 236, 48, 152, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 68, bi('Density, then score', '密度，再看分数'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 94, bi(f'0..2: {dens[0]}, {dens[1]}, {dens[2]}', f'0..2 密: {dens[0]},{dens[1]},{dens[2]}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 312, 118, bi(f'20..24: {dens[3]}, {dens[4]}, {dens[5]}', f'20..24: {dens[3]},{dens[4]},{dens[5]}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 312, 140, bi(f'same: {lofs[0]}, {lofs[1]}, {lofs[2]}', f'分数同为 {lofs[0]},{lofs[1]},{lofs[2]}'),
            size=13, color=WHITE, weight=700, o=0)
    sc.text('r4', 312, 166, bi(f'60 density: {d_last}', f'60 密度: {d_last}'), size=13, color=RED, weight=700, o=0)
    sc.text('r5', 312, 188, bi(f'60 score: {lof_last}', f'60 分数: {lof_last}'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Compares local spacing; > 1 is not a chance',
               '比较局部疏密；大于 1 也不是有害概率'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Tight triplet (0, 1, 2)
    s1 = ax.show(1)
    s1.update({'xl-t': {'o': 1}, 'ref1': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
               'lbl-g1': {'o': 1, 'fill': YELLOW}, 'r1': {'o': 1, 'fill': YELLOW}})
    for i in range(7):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    for i in range(3):
        s1[f'b-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'In an invented seven-point line (using two neighbors), the tight triplet gets relative spacing scores {lofs[0]}, {lofs[1]}, and {lofs[2]}.',
                 f'在七个虚构点上（各看两个近邻），排得紧的前三点得到的相对疏密分数为 {lofs[0]}、{lofs[1]} 和 {lofs[2]}。'), s1)

    # Step 2: Wider triplet (20, 22, 24) has half the density yet identical LOF
    s2 = {'lbl-g1': {'fill': BLUE}, 'r1': {'fill': BLUE},
          'lbl-g2': {'o': 1, 'fill': YELLOW},
          'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s2[f'b-{i}'] = {'stroke': BLUE}
    for i in range(3, 6):
        s2[f'b-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'The middle triplet is spaced twice as wide (half the local density), yet gets the exact same ratio scores: {lofs[3]}, {lofs[4]}, {lofs[5]}.',
                 f'中间三点的间距翻了一倍（局部密度减半），但与各自邻居一比，分数仍是 {lofs[3]}、{lofs[4]}、{lofs[5]}。'), s2)

    # Step 3: Isolated record 60 jumps to 259/24
    s3 = {'lbl-g2': {'fill': TEAL}, 'r2': {'fill': TEAL}, 'r3': {'fill': WHITE},
          'b-6': {'o': 1, 'stroke': YELLOW}, 'lbl-60': {'o': 1, 'fill': YELLOW},
          'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW}}
    for i in range(3, 6):
        s3[f'b-{i}'] = {'stroke': TEAL}
    sc.change(bi(f'Far-off point 60 sits {mr_last} units on average from two much tighter neighbors, jumping its score to {lof_last} (about {float(lof_last):.2f}).',
                 f'远处的 60 离它那两个彼此紧挨的近邻平均差 {mr_last}，分数一下子跳到 {lof_last}（约 {float(lof_last):.2f}）。'), s3)

    # Step 4: Takeaway (highlight center bars b-1 and b-4 in this step)
    sc.change(bi(f'In this small example, even normal group centers score {lofs[1]} > 1: the score compares local spacing, not the chance a point is bad.',
                 f'在这个小例子里，连正常的组中心得分也是 {lofs[1]} > 1：它衡量的是相对疏密，不是异常概率。'), {
        'b-6': {'stroke': RED}, 'lbl-60': {'fill': RED},
        'r4': {'fill': RED}, 'r5': {'fill': RED},
        'b-1': {'stroke': YELLOW}, 'b-4': {'stroke': YELLOW},
        'bar': {'o': 1, 'stroke': YELLOW}, 'bt': {'o': 1, 'fill': YELLOW},
    })

    return sc


def scene_ties_duplicates_and_refit_shift():
    sc = Scene(bi('Ties, twin points, and adding new data',
                  '距离并列、重复点与加入新数据的影响'), h=308)

    ax = Axes(sc, 'ax', x=44, y=54, w=168, h=124,
              xlim=(-0.6, 2.6), ylim=(0, 4.4),
              xticks=[], yticks=[0, 1, 2, 3, 4],
              xlabel='', ylabel=bi('score or count', '分数或邻居数'), shown=False)
    sc.text('xl-t', 128, ax.Y(0) + 36, bi('three tricky cases', '三种特殊情形'), size=13, color=GREY, o=0)

    cx0, cx1, cx2 = ax.X(0), ax.X(1), ax.X(2)
    labels = [bi('ties', '并列'), bi('twins', '重复'), bi('add 9', '加点')]
    for i, (cx, lbl) in enumerate(zip((cx0, cx1, cx2), labels)):
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 16, lbl, size=13, color=GREY, o=0)

    # Bar 0: 2 neighbors kept
    y_t = ax.Y(len(tie_nbs))
    sc.rect('b-tie', cx0 - 14, y_t, 28, ax.Y(0) - y_t,
            fill=BLUE, fill_opacity=0.80, stroke=BLUE, sw=1.2, rx=2, o=0)
    sc.text('l-tie', cx0, y_t - 6, bi(f'{len(tie_nbs)} kept', f'留 {len(tie_nbs)} 个'), size=13, color=BLUE, weight=700, o=0)

    # Case 1: Duplicates (0, 0, 5), k=1 -> missing
    sc.text('l-dup', cx1, ax.Y(0.5), bi('missing', '缺失'), size=13, color=RED, weight=700, o=0)

    # Case 2: Refit record 8 before (91/24) vs after (8/3)
    yb = ax.Y(float(ref_before))
    ya = ax.Y(float(ref_after))
    sc.rect('b-bef', cx2 - 20, yb, 18, ax.Y(0) - yb,
            fill=PURPLE, fill_opacity=0.78, stroke=PURPLE, sw=1.2, rx=2, o=0)
    sc.rect('b-aft', cx2 + 2, ya, 18, ax.Y(0) - ya,
            fill=TEAL, fill_opacity=0.78, stroke=TEAL, sw=1.2, rx=2, o=0)
    sc.text('l-bef', cx2 - 11, yb - 6, f'{ref_before}', size=13, color=PURPLE, weight=700, o=0)
    sc.text('l-aft', cx2 + 4, ya - 6, f'{ref_after}', size=13, color=TEAL, weight=700, anchor='start', o=0)

    tv0, tv1 = str(tie_vals[0]).replace('-', '−'), str(tie_vals[1]).replace('-', '−')

    # Right summary card
    sc.rect('card', 220, 48, 174, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 307, 68, bi('Rule choices matter', '具体约定改变结果'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 94, bi(f'ties (k = 1): keeps {tv0}, {tv1}', f'并列 (k = 1): 保留 {tv0} 与 {tv1}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 307, 118, bi('twins (k = 1): missing', '重复 (k = 1): 分数缺失'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 307, 138, bi('k = 2 asks a new question', '改 k = 2 已换了问题'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 307, 166, bi(f'point 8: {ref_before} → {ref_after}', f'点 8: {ref_before} → {ref_after}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 307, 188, bi('new data shifts old', '重算会改变旧点分数'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('State tie, twin, and reference-set rules',
               '比较结果前，先说明并列、重复与参照集规则'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Ties on (0, 1, -1, 4), k=1 keep both neighbors 1 and -1
    s1 = ax.show(1)
    s1.update({'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
               'b-tie': {'o': 1, 'stroke': YELLOW}, 'l-tie': {'o': 1, 'fill': YELLOW},
               'r1': {'o': 1, 'fill': YELLOW}})
    for i in range(3):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    sc.change(bi(f'In an invented tie test asking for one neighbor, point 0 sits equally close to {tv0} and {tv1}, so it keeps {len(tie_nbs)} neighbors.',
                 f'在只找一个近邻的虚构并列测试里，点 0 到 {tv0} 和 {tv1} 一样近，因此同时保留 {len(tie_nbs)} 个近邻。'), s1)

    # Step 2: Duplicates (0, 0, 5), k=1 -> missing under finite-density policy
    sc.change(bi('On (0, 0, 5) with one neighbor, the twin zeros have zero gap, leaving all scores missing (using two neighbors asks a new question).',
                 '在 (0, 0, 5) 只看一个近邻时，两个重合的零点间距为零，按有限密度规则全部记为缺失（改看两近邻已换了模型）。'), {
        'b-tie': {'stroke': BLUE}, 'l-tie': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'l-dup': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Appending 9 shifts record 8 from 91/24 to 8/3
    sc.change(bi(f'Adding a new point 9 next to 8 and recalculating with two neighbors drops that point’s score from {ref_before} to {ref_after}.',
                 f'在 8 旁边新加一个 9 并按两近邻重新计算，原来那个点的分数就会从 {ref_before} 降到 {ref_after}。'), {
        'l-dup': {'fill': RED}, 'r2': {'fill': RED}, 'r3': {'fill': RED},
        'b-bef': {'o': 1, 'stroke': YELLOW}, 'b-aft': {'o': 1, 'stroke': YELLOW},
        'l-bef': {'o': 1, 'fill': YELLOW}, 'l-aft': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Before comparing scores across tools, check how they handle ties, twin points, score sign, and whether the reference set stays fixed.',
                 '比较不同工具的分数前，要先确认并列、重复点、正负号约定，以及参照数据集有没有固定住。'), {
        'b-bef': {'stroke': PURPLE}, 'b-aft': {'stroke': TEAL},
        'l-bef': {'fill': PURPLE}, 'l-aft': {'fill': TEAL},
        'r4': {'fill': TEAL}, 'r5': {'fill': GREY},
        'bar': {'o': 1, 'stroke': YELLOW}, 'bt': {'o': 1, 'fill': YELLOW},
    })

    return sc


for name, fn in [('local-density-vs-lof-scores', scene_local_density_vs_lof_scores),
                 ('ties-duplicates-and-refit-shift', scene_ties_duplicates_and_refit_shift)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
