import json, sys
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('kmeans-initialization')
seed = ns['seed']
seeding_law = ns['seeding_law']
squared = ns['squared']

points = [(-2, 0), (-1, 1), (0, 0), (8, 0), (9, 1)]
rep_good = seed(points, 2, [F(1, 10), F(1, 2)])
rep_bad = seed(points, 2, [F(1, 10), F(0)])
probs2 = rep_good['trace'][1][0]                         # (0, 1/114, 1/57, 25/57, 61/114)
d2_0 = tuple(squared(p, points[0]) for p in points)      # (0, 2, 4, 100, 122)
d2_0_en = ', '.join(str(v) for v in d2_0)
d2_0_zh = '、'.join(str(v) for v in d2_0)
far_idx = max(range(len(d2_0)), key=lambda i: d2_0[i])
pot_0 = sum(d2_0)                                        # 228
bad_path_prob = F(1, len(points)) * probs2[1]            # 1/570

law = seeding_law(points, 2)
exp_d2 = law['expected_potential']                       # 1595888/150195
uniform_vals = [sum((min(squared(x, points[a]), squared(x, points[b])) for x in points), F())
                for a, b in combinations(range(len(points)), 2)]
exp_unif = sum(uniform_vals) / len(uniform_vals)         # 77
best_pair = min(uniform_vals)                            # 6
def _group_sse(idxs):
    m = len(idxs)
    cx = sum((F(points[i][0]) for i in idxs), F()) / m
    cy = sum((F(points[i][1]) for i in idxs), F()) / m
    return sum(((points[i][0] - cx) ** 2 + (points[i][1] - cy) ** 2 for i in idxs), F())

opt_2means = min(
    _group_sse([i for i in range(len(points)) if mask & (1 << i)]) +
    _group_sse([i for i in range(len(points)) if not (mask & (1 << i))])
    for mask in range(1, 1 << (len(points) - 1))
)                                                        # 11/3

rep_dup = seed([(0, 0), (0, 0), (3, 0)], 3, [0, 0, 0])

OUT = R / 'public' / 'anim' / 'kmeans-initialization'
dims = {}


def scene_d2_sampling_probabilities():
    sc = Scene(bi('D² probabilities after first center (−2, 0)',
                  '选定首中心 (−2, 0) 后的 D² 抽样概率'), h=308)

    ax = Axes(sc, 'ax', x=46, y=54, w=186, h=124,
              xlim=(-0.6, 4.6), ylim=(0.0, 0.68),
              xticks=[], yticks=[0.0, 0.2, 0.4, 0.6],
              xlabel='', ylabel=bi('prob', '概率'), shown=False)
    sc.text('xl-t', 139, ax.Y(0) + 36, bi('record index', '记录编号'), size=13, color=GREY, o=0)

    for i, p in enumerate(probs2):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 16, f'{i}', size=13, color=GREY, o=0)
        yp = ax.Y(float(p))
        h_bar = max(2.0, ax.Y(0) - yp) if p > 0 else 2.0
        col = RED if i == 1 else (TEAL if i >= 3 else BLUE)
        sc.rect(f'b-{i}', cx - 12, ax.Y(0) - h_bar, 24, h_bar,
                fill=col, fill_opacity=0.75, stroke=col, sw=1.2, rx=2, o=0)
        if i in (0, 3, 4):
            sc.text(f'l-{i}', cx, ax.Y(0) - h_bar - 6, str(p), size=13, color=col, weight=700, o=0)

    # Right summary card
    sc.rect('card', 240, 48, 146, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 313, 68, f'Φ₁ = {pot_0}', size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 313, 94, f'p₁={probs2[1]}, p₂={probs2[2]}', size=13, color=RED, weight=700, o=0)
    sc.text('r2', 313, 118, f'p₃={probs2[3]}, p₄={probs2[4]}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 313, 145, bi(f'u=1/2 → (0,4): Φ={rep_good["potential"]}', f'u=1/2 → (0,4): Φ={rep_good["potential"]}'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 313, 168, bi(f'u=0 → (0,1): Φ={rep_bad["potential"]}', f'u=0 → (0,1): Φ={rep_bad["potential"]}'),
            size=13, color=RED, weight=700, o=0)
    sc.text('r5', 313, 190, f'P(0,1) = {bad_path_prob}', size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('D² sampling ≠ farthest-first; poor paths stay possible',
               'D² 抽样 ≠ 确定性最远优先；差路径仍有正概率'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: First center at record 0 -> zero weight at index 0, total 228
    s1 = ax.show(1)
    s1.update({'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1, 'fill': YELLOW},
               'b-0': {'o': 1, 'stroke': YELLOW}, 'l-0': {'o': 1, 'fill': YELLOW}})
    for i in range(5):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    sc.change(bi(f'With first center at record 0 (−2, 0), squared distances are {d2_0_en} (total {pot_0}); record 0 gets weight 0 and cannot be drawn again.',
                 f'第一个中心选记录 0 (−2, 0) 后，平方距离为 {d2_0_zh}（总和 {pot_0}）；记录 0 权重为 0，不会再被抽中。'), s1)

    # Step 2: Reveal all D2 probabilities
    s2 = {'ch': {'fill': GREY}, 'b-0': {'stroke': BLUE}, 'l-0': {'fill': BLUE},
          'b-1': {'o': 1, 'stroke': YELLOW}, 'b-2': {'o': 1, 'stroke': YELLOW},
          'b-3': {'o': 1, 'stroke': YELLOW}, 'l-3': {'o': 1, 'fill': YELLOW},
          'b-4': {'o': 1, 'stroke': YELLOW}, 'l-4': {'o': 1, 'fill': YELLOW},
          'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}}
    sc.change(bi(f'Dividing by {pot_0} gives probabilities ({probs2[0]}, {probs2[1]}, {probs2[2]}, {probs2[3]}, {probs2[4]}): distant records 3 and 4 hold most of the mass.',
                 f'除以 {pot_0} 得精确概率 ({probs2[0]}, {probs2[1]}, {probs2[2]}, {probs2[3]}, {probs2[4]})：远处记录 3 与 4 占据绝大部分概率。'), s2)

    # Step 3: Compare draw u = 1/2 (record 4, cost 8) vs u = 0 (record 1, cost 184)
    sc.change(bi(f'Draw u = 1/2 picks record 4 (potential {rep_good["potential"]}); draw u = 0 skips zero-weight record 0 and picks record 1 (potential {rep_bad["potential"]}, path prob {bad_path_prob}).',
                 f'抽签 u = 1/2 选中记录 4（势能 {rep_good["potential"]}）；u = 0 跳过零权重记录 0 并选中记录 1（势能 {rep_bad["potential"]}，路径概率 {bad_path_prob}）。'), {
        'b-2': {'stroke': BLUE}, 'b-3': {'stroke': TEAL}, 'l-3': {'fill': TEAL},
        'r1': {'fill': RED}, 'r2': {'fill': TEAL},
        'b-1': {'stroke': YELLOW}, 'b-4': {'stroke': YELLOW}, 'l-4': {'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi(f'Unlike deterministic farthest-first (prob 1 on record {far_idx}), D² sampling keeps every positive-distance record possible; supplied draws are deterministic replays.',
                 f'不同于总选记录 {far_idx} 的确定性最远优先，D² 抽样保留每个正距离点的概率；给定抽签值只是确定性回放。'), {
        'b-1': {'stroke': RED}, 'b-4': {'stroke': TEAL}, 'l-4': {'fill': TEAL},
        'r3': {'fill': TEAL}, 'r4': {'fill': RED}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_expected_law_and_zero_potential():
    sc = Scene(bi('D² expected law & zero-potential stop',
                  '精确 D² 期望成本、均匀抽对与零势能提前停止'), h=308)

    ax = Axes(sc, 'ax', x=46, y=54, w=186, h=124,
              xlim=(-0.6, 3.6), ylim=(0.0, 88.0),
              xticks=[], yticks=[0, 20, 40, 60, 80],
              xlabel='', ylabel=bi('cost Φ', '势能 Φ'), shown=False)
    sc.text('xl-t', 139, ax.Y(0) + 36, bi('benchmark', '对比项'), size=13, color=GREY, o=0)

    items = [
        (bi('Unif', '均匀'), float(exp_unif), str(exp_unif), RED),
        ('D²', float(exp_d2), f'{float(exp_d2):.2f}', TEAL),
        (bi('Best pair', '最佳对'), float(best_pair), str(best_pair), BLUE),
        ('Φ₂*', float(opt_2means), str(opt_2means), PURPLE),
    ]
    for i, (lbl, val, txt, col) in enumerate(items):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 16, lbl, size=13, color=GREY, o=0)
        yv = ax.Y(val)
        sc.rect(f'b-{i}', cx - 14, yv, 28, ax.Y(0) - yv,
                fill=col, fill_opacity=0.75, stroke=col, sw=1.2, rx=2, o=0)
        sc.text(f'l-{i}', cx, yv - 6, txt, size=13, color=col, weight=700, o=0)

    # Right summary card
    sc.rect('card', 240, 48, 146, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 313, 68, bi(f'{len(law["outcomes"])} paths (mass {law["mass"]})', f'{len(law["outcomes"])} 路径（总概率 {law["mass"]}）'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 313, 94, f'{exp_d2}', size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 313, 117, bi(f'Φ₂*={opt_2means} vs pair {best_pair}', f'Φ₂*={opt_2means}，最佳对 {best_pair}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 313, 146, bi('Dup (0,0),(0,0),(3,0):', '重复点 (0,0)×2,(3,0)：'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 313, 166, f'k=3 → {rep_dup["indices"]}', size=13, color=WHITE, weight=700, o=0)
    sc.text('r5', 313, 188, f'{rep_dup["status"]} (Φ={rep_dup["potential"]})', size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('E[Φ] ≤ 8(ln k + 2)Φ* is an expectation, not per-run',
               'E[Φ] ≤ 8(ln k + 2)Φ* 是期望上界，非单次保证'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: Uniform pair 77 vs exact D2 law 1595888/150195 (~10.63)
    s1 = ax.show(1)
    s1.update({'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1},
               'b-0': {'o': 1, 'stroke': YELLOW}, 'l-0': {'o': 1, 'fill': YELLOW},
               'b-1': {'o': 1, 'stroke': YELLOW}, 'l-1': {'o': 1, 'fill': YELLOW},
               'r1': {'o': 1, 'fill': YELLOW}})
    for i in range(4):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    sc.change(bi(f'Over all {len(law["outcomes"])} ordered paths (mass {law["mass"]}), D² expected potential is {exp_d2} (≈ {float(exp_d2):.2f}), versus {exp_unif} for a uniform pair of distinct records.',
                 f'在全部 {len(law["outcomes"])} 条有序路径（总概率 {law["mass"]}）上，D² 期望势能为 {exp_d2}（约 {float(exp_d2):.2f}），均匀抽不同记录对则为 {exp_unif}。'), s1)

    # Step 2: Best observed pair 6 vs unconstrained 2-means optimum 11/3
    sc.change(bi(f'The best pair of observed records costs {best_pair}, while the unconstrained 2-means optimum is {opt_2means}: the theorem compares expectation to Φ₂*, not to {best_pair}.',
                 f'最佳观测记录对成本为 {best_pair}，而无约束双均值最优解为 {opt_2means}：定理拿期望去比 Φ₂*，而非比 {best_pair}。'), {
        'b-0': {'stroke': RED}, 'l-0': {'fill': RED},
        'b-1': {'stroke': TEAL}, 'l-1': {'fill': TEAL}, 'r1': {'fill': TEAL},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
        'b-3': {'o': 1, 'stroke': YELLOW}, 'l-3': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Duplicate points zero-potential stop
    sc.change(bi(f'On duplicates (0,0), (0,0), (3,0) with k = 3, selecting {rep_dup["indices"]} drops potential to {rep_dup["potential"]}, stopping early with status "{rep_dup["status"]}".',
                 f'在重复点 (0,0)、(0,0)、(3,0) 且 k = 3 时，选出 {rep_dup["indices"]} 后势能降为 {rep_dup["potential"]}，以 "{rep_dup["status"]}" 提前停止。'), {
        'b-2': {'stroke': BLUE}, 'l-2': {'fill': BLUE},
        'b-3': {'stroke': PURPLE}, 'l-3': {'fill': PURPLE}, 'r2': {'fill': PURPLE},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('The 8(ln k + 2) bound holds in expectation over random seeding before Lloyd steps; it does not certify any single run or replace evaluating clustering utility.',
                 '8(ln k + 2) 上界在随机初始化的期望意义上成立（早于 Lloyd 迭代），不保证单次运行最优，也不代替聚类有用性评估。'), {
        'r3': {'fill': BLUE}, 'r4': {'fill': WHITE}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('d2-sampling-probabilities', scene_d2_sampling_probabilities),
                 ('expected-law-and-zero-potential', scene_expected_law_and_zero_potential)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
