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
    sc = Scene(bi('LOF on (0,1,2, 20,22,24, 60), k = 2',
                  '(0,1,2, 20,22,24, 60) 在 k = 2 的 LOF'), h=308)

    ax = Axes(sc, 'ax', x=46, y=54, w=184, h=124,
              xlim=(-0.6, 6.6), ylim=(0, 12.2),
              xticks=[], yticks=[0, 4, 8, 12],
              xlabel='', ylabel=bi('LOF', 'LOF 分数'), shown=False)
    sc.text('xl-t', 138, ax.Y(0) + 36, bi('coordinate x', '坐标 x'), size=13, color=GREY, o=0)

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
    sc.text('ch', 312, 68, bi('Density vs LOF', '局部密度与 LOF'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 94, bi(f'0..2 lrd {dens[0]},{dens[1]},{dens[2]}', f'0..2 密度 {dens[0]},{dens[1]},{dens[2]}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 312, 118, f'20..24 {dens[3]},{dens[4]},{dens[5]}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 312, 140, bi(f'Both: {lofs[0]}, {lofs[1]}, {lofs[2]}', f'两组均为 {lofs[0]},{lofs[1]},{lofs[2]}'),
            size=13, color=WHITE, weight=700, o=0)
    sc.text('r4', 312, 166, bi(f'60: lrd {d_last}', f'60: 密度 {d_last}'), size=13, color=RED, weight=700, o=0)
    sc.text('r5', 312, 188, bi(f'LOF {lof_last} ({float(lof_last):.2f})', f'LOF 分数 {lof_last}'), size=13, color=RED, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('LOF compares local scale; > 1 is not a probability',
               'LOF 比较局部尺度；大于 1 也不是异常概率'),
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
    sc.change(bi(f'The tight triplet (0, 1, 2) has reachability densities ({dens[0]}, {dens[1]}, {dens[2]}) and LOF scores ({lofs[0]}, {lofs[1]}, {lofs[2]}).',
                 f'紧密三点 (0, 1, 2) 的局部可达密度为 ({dens[0]}, {dens[1]}, {dens[2]})，LOF 分数为 ({lofs[0]}, {lofs[1]}, {lofs[2]})。'), s1)

    # Step 2: Wider triplet (20, 22, 24) has half the density yet identical LOF
    s2 = {'lbl-g1': {'fill': BLUE}, 'r1': {'fill': BLUE},
          'lbl-g2': {'o': 1, 'fill': YELLOW},
          'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        s2[f'b-{i}'] = {'stroke': BLUE}
    for i in range(3, 6):
        s2[f'b-{i}'] = {'o': 1, 'stroke': YELLOW}
    sc.change(bi(f'The wider triplet (20, 22, 24) has half the density ({dens[3]}, {dens[4]}, {dens[5]}), yet identical LOF ({lofs[3]}, {lofs[4]}, {lofs[5]}) because LOF is a ratio.',
                 f'较宽三点 (20, 22, 24) 密度减半为 ({dens[3]}, {dens[4]}, {dens[5]})，但因 LOF 是比值，分数仍为 ({lofs[3]}, {lofs[4]}, {lofs[5]})。'), s2)

    # Step 3: Isolated record 60 jumps to 259/24
    s3 = {'lbl-g2': {'fill': TEAL}, 'r2': {'fill': TEAL}, 'r3': {'fill': WHITE},
          'b-6': {'o': 1, 'stroke': YELLOW}, 'lbl-60': {'o': 1, 'fill': YELLOW},
          'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW}}
    for i in range(3, 6):
        s3[f'b-{i}'] = {'stroke': TEAL}
    sc.change(bi(f'Record 60 uses neighbors {pts[nb_last[0]]} and {pts[nb_last[1]]} (mean reach {mr_last}, density {d_last}), producing LOF = {lof_last} (≈ {float(lof_last):.2f}).',
                 f'记录 60 的邻居为 {pts[nb_last[0]]} 与 {pts[nb_last[1]]}（平均可达 {mr_last}，密度 {d_last}），得到 LOF = {lof_last}（约 {float(lof_last):.2f}）。'), s3)

    # Step 4: Takeaway (highlight center bars b-1 and b-4 in this step only)
    sc.change(bi(f'Group centers {pts[1]} and {pts[4]} also score {lofs[1]} > 1, and neither {lofs[1]} nor {float(lof_last):.2f} is a probability that a record is harmful.',
                 f'组中心 {pts[1]} 与 {pts[4]} 的得分也是 {lofs[1]} > 1；{lofs[1]} 和 {float(lof_last):.2f} 都不是记录有害的概率。'), {
        'b-6': {'stroke': RED}, 'lbl-60': {'fill': RED},
        'r4': {'fill': RED}, 'r5': {'fill': RED},
        'b-1': {'stroke': YELLOW}, 'b-4': {'stroke': YELLOW},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_ties_duplicates_and_refit_shift():
    sc = Scene(bi('LOF edge cases: ties, duplicates & refit',
                  'LOF 边界情形：并列、重复点与重拟合'), h=308)

    ax = Axes(sc, 'ax', x=44, y=54, w=168, h=124,
              xlim=(-0.6, 2.6), ylim=(0, 4.4),
              xticks=[], yticks=[0, 1, 2, 3, 4],
              xlabel='', ylabel=bi('value / count', '分数 / 邻居数'), shown=False)
    sc.text('xl-t', 128, ax.Y(0) + 36, bi('edge case', '边界情形'), size=13, color=GREY, o=0)

    # Case 0: Ties on (0, 1, -1, 4), k=1 -> |N_1(0)| = 2
    cx0, cx1, cx2 = ax.X(0), ax.X(1), ax.X(2)
    labels = [bi('ties', '并列'), bi('dups', '重复'), bi('refit', '重拟合')]
    for i, (cx, lbl) in enumerate(zip((cx0, cx1, cx2), labels)):
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 16, lbl, size=13, color=GREY, o=0)

    # Bar 0: |N_1(0)| = 2
    y_t = ax.Y(len(tie_nbs))
    sc.rect('b-tie', cx0 - 14, y_t, 28, ax.Y(0) - y_t,
            fill=BLUE, fill_opacity=0.80, stroke=BLUE, sw=1.2, rx=2, o=0)
    sc.text('l-tie', cx0, y_t - 6, f'|N₁|={len(tie_nbs)}', size=13, color=BLUE, weight=700, o=0)

    # Case 1: Duplicates (0, 0, 5), k=1 -> None (marked explicitly at baseline)
    sc.text('l-dup', cx1, ax.Y(0.5), bi('None', '缺失'), size=13, color=RED, weight=700, o=0)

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
    sc.text('ch', 307, 68, bi('Exact policy results', '精确规则输出'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 307, 94, bi(f'Ties k=1: {tv0}, {tv1}', f'并列 k=1: {tv0}, {tv1}'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r2', 307, 118, bi('Dups k=1: None×3', '重复 k=1: 全缺失'), size=13, color=RED, weight=700, o=0)
    sc.text('r3', 307, 138, bi('k=2 finite (changes model)', 'k=2 有限（换模型）'), size=13, color=RED, weight=700, o=0)
    sc.text('r4', 307, 166, f'8: {ref_before} → {ref_after}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r5', 307, 188, bi('Refit ≠ frozen ref', '重拟合 ≠ 固定参照'), size=13, color=GREY, weight=700, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Declare tie, duplicate & reference-set conventions',
               '比较输出前须明确并列、重复点与参照集约定'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Ties on (0, 1, -1, 4), k=1 keep both neighbors 1 and -1
    s1 = ax.show(1)
    s1.update({'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
               'b-tie': {'o': 1, 'stroke': YELLOW}, 'l-tie': {'o': 1, 'fill': YELLOW},
               'r1': {'o': 1, 'fill': YELLOW}})
    for i in range(3):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    sc.change(bi(f'On (0, 1, −1, 4) with k = 1, record 0 ties at radius 1 and keeps both neighbors {tv0} and {tv1}, so |N₁(0)| = {len(tie_nbs)} > k.',
                 f'在 (0, 1, −1, 4)、k = 1 时，零点在半径 1 处并列，同时保留两个邻居 {tv0} 与 {tv1}，因此 |N₁(0)| = {len(tie_nbs)} > k。'), s1)

    # Step 2: Duplicates (0, 0, 5), k=1 -> None under finite-density policy
    sc.change(bi(f'On (0, 0, 5) with k = 1, zero average reach yields None for all three records (finite at k = 2, which changes the model).',
                 f'在 (0, 0, 5)、k = 1 时，零平均可达距离令三条记录全返回缺失（k = 2 虽有限，但已改变模型）。'), {
        'b-tie': {'stroke': BLUE}, 'l-tie': {'fill': BLUE}, 'r1': {'fill': BLUE},
        'l-dup': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}, 'r3': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Appending 9 shifts record 8 from 91/24 to 8/3
    sc.change(bi(f'Appending 9 to (0, 1, 2, 8) at k = 2 shifts record 8 from {ref_before} to {ref_after}: refitting changes the reference set.',
                 f'向 (0, 1, 2, 8) 加入 9 并按 k = 2 重拟合，记录 8 从 {ref_before} 变为 {ref_after}，因参照集已变化。'), {
        'l-dup': {'fill': RED}, 'r2': {'fill': RED}, 'r3': {'fill': RED},
        'b-bef': {'o': 1, 'stroke': YELLOW}, 'b-aft': {'o': 1, 'stroke': YELLOW},
        'l-bef': {'o': 1, 'fill': YELLOW}, 'l-aft': {'o': 1, 'fill': YELLOW},
        'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('Always record tie policy, duplicate handling, score sign, and whether queries are scored against a frozen reference or refit.',
                 '比较 LOF 输出前，务必写清并列处理、重复点约定、分数正负号，以及采用固定参照还是重拟合。'), {
        'b-bef': {'stroke': PURPLE}, 'b-aft': {'stroke': TEAL},
        'l-bef': {'fill': PURPLE}, 'l-aft': {'fill': TEAL},
        'r4': {'fill': TEAL}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('local-density-vs-lof-scores', scene_local_density_vs_lof_scores),
                 ('ties-duplicates-and-refit-shift', scene_ties_duplicates_and_refit_shift)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
