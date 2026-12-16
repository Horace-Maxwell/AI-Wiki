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
    sc = Scene(bi('Farther points get more chance to be picked',
                  '离现有中心越远的点，被抽中的机会越大'), h=308)

    ax = Axes(sc, 'ax', x=46, y=54, w=182, h=124,
              xlim=(-0.6, 4.6), ylim=(0.0, 0.68),
              xticks=[], yticks=[0.0, 0.2, 0.4, 0.6],
              xlabel='', ylabel=bi('chance', '抽中概率'), shown=False)
    sc.text('xl-t', 137, ax.Y(0) + 36, bi('point index', '数据点编号'), size=13, color=GREY, o=0)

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
    sc.rect('card', 238, 48, 148, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 68, bi(f'Total dist² = {pot_0}', f'平方距离和 = {pot_0}'), size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 94, bi(f'near: {probs2[1]}, {probs2[2]}', f'近点: {probs2[1]}, {probs2[2]}'), size=13, color=RED, weight=700, o=0)
    sc.text('r2', 312, 118, bi(f'far: {probs2[3]}, {probs2[4]}', f'远点: {probs2[3]}, {probs2[4]}'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r3', 312, 145, bi(f'pick 4 → err {rep_good["potential"]}', f'抽中 4 → 误差 {rep_good["potential"]}'),
            size=13, color=TEAL, weight=700, o=0)
    sc.text('r4', 312, 168, bi(f'pick 1 → err {rep_bad["potential"]}', f'抽中 1 → 误差 {rep_bad["potential"]}'),
            size=13, color=RED, weight=700, o=0)
    sc.text('r5', 312, 190, bi(f'bad path: {bad_path_prob}', f'差路径概率: {bad_path_prob}'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Favors far points, yet never rules out unlucky draws',
               '倾向抽远点但非必选最远；坏起点仍有小概率发生'),
            size=13, color=YELLOW, weight=700, o=0)

    # Step 1: First center at record 0 -> zero weight at index 0, total 228
    s1 = ax.show(1)
    s1.update({'xl-t': {'o': 1}, 'card': {'o': 1}, 'ch': {'o': 1, 'fill': YELLOW},
               'b-0': {'o': 1, 'stroke': YELLOW}, 'l-0': {'o': 1, 'fill': YELLOW}})
    for i in range(5):
        s1[f'xtk-{i}'] = {'o': 1}
        s1[f'xtl-{i}'] = {'o': 1}
    sc.change(bi(f'In this made-up five-point set, choosing point 0 first gives total squared distance {pot_0} across the set, and weight 0 on point 0 itself.',
                 f'在这个五点虚构数据里，先选定 0 号点后，全集平方距离总和为 {pot_0}，而 0 号点自身权重变成 0。'), s1)

    # Step 2: Reveal all D2 probabilities
    s2 = {'ch': {'fill': GREY}, 'b-0': {'stroke': BLUE}, 'l-0': {'fill': BLUE},
          'b-1': {'o': 1, 'stroke': YELLOW}, 'b-2': {'o': 1, 'stroke': YELLOW},
          'b-3': {'o': 1, 'stroke': YELLOW}, 'l-3': {'o': 1, 'fill': YELLOW},
          'b-4': {'o': 1, 'stroke': YELLOW}, 'l-4': {'o': 1, 'fill': YELLOW},
          'r1': {'o': 1, 'fill': YELLOW}, 'r2': {'o': 1, 'fill': YELLOW}}
    sc.change(bi(f'Dividing each squared distance by {pot_0} gives the next-pick chances: the two far-right points take {probs2[3]} and {probs2[4]} of the draw.',
                 f'除以总和 {pot_0} 得到第二中心的抽样概率：右端两个远点分别占 {probs2[3]} 与 {probs2[4]} 的机会。'), s2)

    # Step 3: Compare picking record 4 (cost 8) vs record 1 (cost 184)
    sc.change(bi(f'Picking far point 4 drops error to {rep_good["potential"]}, yet a nearby point still keeps a {bad_path_prob} overall chance of leaving error at {rep_bad["potential"]}.',
                 f'抽中远处的 4 号点会把误差降到 {rep_good["potential"]}，但近邻点仍保留 {bad_path_prob} 的路径概率把误差留在 {rep_bad["potential"]}。'), {
        'b-2': {'stroke': BLUE}, 'b-3': {'stroke': TEAL}, 'l-3': {'fill': TEAL},
        'r1': {'fill': RED}, 'r2': {'fill': TEAL},
        'b-1': {'stroke': YELLOW}, 'b-4': {'stroke': YELLOW}, 'l-4': {'fill': YELLOW},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, k-means++ is weighted random sampling, not a "pick the farthest" rule—every positive-distance point stays possible.',
                 '在这个小例子里，k-means++ 是按距离平方加权抽样，并非“必选最远点”，所有未重合点都有可能中签。'), {
        'b-1': {'stroke': RED}, 'b-4': {'stroke': TEAL}, 'l-4': {'fill': TEAL},
        'r3': {'fill': TEAL}, 'r4': {'fill': RED}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


def scene_expected_law_and_zero_potential():
    sc = Scene(bi('Average starting error and early zero stop',
                  '大幅降低的平均初始误差与零误差提前停止'), h=308)

    ax = Axes(sc, 'ax', x=46, y=54, w=182, h=124,
              xlim=(-0.6, 3.6), ylim=(0.0, 88.0),
              xticks=[], yticks=[0, 20, 40, 60, 80],
              xlabel='', ylabel=bi('error Φ', '初始误差 Φ'), shown=False)
    sc.text('xl-t', 137, ax.Y(0) + 48, bi('benchmark', '对比基准'), size=13, color=GREY, o=0)

    items = [
        (bi('random', '随机抽对'), float(exp_unif), str(exp_unif), RED),
        (bi('k-means++', '加权抽样'), float(exp_d2), f'{float(exp_d2):.2f}', TEAL),
        (bi('best 2', '最佳两点'), float(best_pair), str(best_pair), BLUE),
        (bi('true min', '均值最优'), float(opt_2means), str(opt_2means), PURPLE),
    ]
    for i, (lbl, val, txt, col) in enumerate(items):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + (16 if i % 2 == 0 else 30), lbl, size=13, color=GREY, o=0)
        yv = ax.Y(val)
        sc.rect(f'b-{i}', cx - 14, yv, 28, ax.Y(0) - yv,
                fill=col, fill_opacity=0.75, stroke=col, sw=1.2, rx=2, o=0)
        sc.text(f'l-{i}', cx, yv - 6, txt, size=13, color=col, weight=700, o=0)

    # Right summary card
    sc.rect('card', 238, 48, 148, 152, fill='#172136', stroke=DIM, sw=1.3, rx=8, o=0)
    sc.text('ch', 312, 68, bi(f'{len(law["outcomes"])} paths, avg cost:', f'{len(law["outcomes"])} 条路径期望误差：'),
            size=13, color=GREY, weight=700, o=0)
    sc.text('r1', 312, 94, bi(f'≈ {float(exp_d2):.2f} (vs {exp_unif})', f'约 {float(exp_d2):.2f}（对比 {exp_unif}）'), size=13, color=TEAL, weight=700, o=0)
    sc.text('r2', 312, 117, bi(f'min {opt_2means} < pair {best_pair}', f'最优 {opt_2means} < 两点 {best_pair}'), size=13, color=PURPLE, weight=700, o=0)
    sc.text('r3', 312, 146, bi('2×(0,0) and (3,0):', '两个 (0,0) 加 (3,0)：'), size=13, color=BLUE, weight=700, o=0)
    sc.text('r4', 312, 166, bi('ask 3 → picks 2', '要 3 个 → 选 2 个即停'), size=13, color=WHITE, weight=700, o=0)
    sc.text('r5', 312, 188, bi(f'error hits {rep_dup["potential"]} early', f'误差提前归 {rep_dup["potential"]}'), size=13, color=GREY, o=0)

    # Bottom takeaway bar
    sc.rect('bar', 16, 246, 368, 38, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt', 200, 246 + 19 + 5,
            bi('Guarantees hold on average across runs, not every run',
               '理论保证针对多次抽样的平均表现，不保证单次必好'),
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
    sc.change(bi(f'Across all {len(law["outcomes"])} two-center paths on our made-up set, k-means++ averages starting error {float(exp_d2):.2f}, down from {exp_unif} for a plain random pair.',
                 f'在这个虚构集全部 {len(law["outcomes"])} 条双中心抽样路径上，k-means++ 的平均初始误差仅 {float(exp_d2):.2f}，远低于随机抽一对点的 {exp_unif}。'), s1)

    # Step 2: Best observed pair 6 vs unconstrained 2-means optimum 11/3
    sc.change(bi(f'Even the best pair of data points costs {best_pair}, whereas letting centers sit at group averages reaches {opt_2means}—the theorem’s true benchmark.',
                 f'哪怕挑出最好的两个数据点误差也是 {best_pair}，而把中心放在组均值处能降到 {opt_2means}——这才是理论比较的基准。'), {
        'b-0': {'stroke': RED}, 'l-0': {'fill': RED},
        'b-1': {'stroke': TEAL}, 'l-1': {'fill': TEAL}, 'r1': {'fill': TEAL},
        'b-2': {'o': 1, 'stroke': YELLOW}, 'l-2': {'o': 1, 'fill': YELLOW},
        'b-3': {'o': 1, 'stroke': YELLOW}, 'l-3': {'o': 1, 'fill': YELLOW},
        'r2': {'o': 1, 'fill': YELLOW},
    })

    # Step 3: Duplicate points zero-potential stop
    sc.change(bi('With two copies of the origin and one point at (3, 0), asking for 3 centers stops after 2 picks because remaining error is already zero.',
                 '面对两个原点和 (3, 0)，即使要求选 3 个中心，选完 2 个后误差就已归零，程序会提前停止。'), {
        'b-2': {'stroke': BLUE}, 'l-2': {'fill': BLUE},
        'b-3': {'stroke': PURPLE}, 'l-3': {'fill': PURPLE}, 'r2': {'fill': PURPLE},
        'r3': {'o': 1, 'fill': YELLOW}, 'r4': {'o': 1, 'fill': YELLOW}, 'r5': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small example, k-means++ lowers expected starting error before any updates run, without promising every single draw is good.',
                 '在这个小例子里，k-means++ 能在迭代开始前拉低平均初始误差，但并不保证每一次抽签都运气好。'), {
        'r3': {'fill': BLUE}, 'r4': {'fill': WHITE}, 'r5': {'fill': GREY},
        'bar': {'o': 1}, 'bt': {'o': 1},
    })

    return sc


for name, fn in [('d2-sampling-probabilities', scene_d2_sampling_probabilities),
                 ('expected-law-and-zero-potential', scene_expected_law_and_zero_potential)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
