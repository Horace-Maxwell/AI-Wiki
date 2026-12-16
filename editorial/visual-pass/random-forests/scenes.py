import json, sys
from collections import Counter
from pathlib import Path

R = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'scripts'))
from animkit import *

ns = article_ns('random-forests')
F = ns['F']
fit_forest = ns['fit_forest']
vote_matrix = ns['vote_matrix']
error = ns['error']
permutation_change = ns['permutation_change']

X = tuple((i % 2, i % 2, (7 * i) % 17) for i in range(16))
y = tuple(i % 2 for i in range(16))
test = tuple((label, label, noise) for label in (0, 1) for noise in (1, 4, 8, 12, 16))
truth = tuple(row[0] for row in test)

f3 = fit_forest(X, y, max_features=3)
f1 = fit_forest(X, y, max_features=1)

n_trees = len(f3['roots'])
pairs = len(test) * n_trees * (n_trees - 1) // 2


def stats_for(forest):
    cnt = Counter(t.feature for t in forest['roots'])
    roots = [cnt.get(j, 0) for j in range(3)]
    votes = vote_matrix(forest, test)
    dis = sum(a != b for row in votes for i, a in enumerate(row) for b in row[i + 1:])
    return {
        'roots': roots,
        'err': error(forest, test, truth),
        'dis': F(dis, pairs),
        'mdi': [float(v) for v in forest['mdi_raw']],
        'perm': permutation_change(forest, test, truth),
    }


s3 = stats_for(f3)
s1 = stats_for(f1)

OUT = R / 'public' / 'anim' / 'random-forests'
dims = {}


def scene_feature_subsampling_root_diversity():
    sc = Scene(bi('Showing one column per split varies the trees',
                  '每次只看部分特征，其他特征才有机会出场'), h=308)

    ax = Axes(sc, 'ax', x=48, y=58, w=332, h=132,
              xlim=(-0.6, 2.6), ylim=(0, 15.2),
              xticks=[], yticks=[0, 5, 10, 15],
              xlabel=bi('input column', '输入列'),
              ylabel=bi('first splits', '首层选用数'), shown=False)

    fnames = [bi('sensor 0 (twin)', '传感器 0 (同源)'),
              bi('sensor 1 (twin)', '传感器 1 (同源)'),
              bi('noise col 2', '干扰列 2')]

    for i, lbl in enumerate(fnames):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 17, lbl, size=13, color=GREY, o=0)

        v3 = s3['roots'][i]
        y3 = ax.Y(v3)
        h3 = max(2.0, ax.Y(0) - y3)
        sc.rect(f'b3-{i}', cx - 25, ax.Y(0) - h3, 22, h3,
                fill=BLUE, fill_opacity=0.75, stroke=BLUE, sw=1.2, rx=2, o=0)
        sc.text(f'l3-{i}', cx - 14, ax.Y(0) - h3 - 6, f'{v3}', size=13, color=BLUE, weight=700, o=0)

        v1 = s1['roots'][i]
        y1 = ax.Y(v1)
        h1 = max(2.0, ax.Y(0) - y1)
        sc.rect(f'b1-{i}', cx + 3, ax.Y(0) - h1, 22, h1,
                fill=TEAL, fill_opacity=0.75, stroke=TEAL, sw=1.2, rx=2, o=0)
        sc.text(f'l1-{i}', cx + 14, ax.Y(0) - h1 - 6, f'{v1}', size=13, color=TEAL, weight=700, o=0)

    sc.rect('lg1', 96, 20, 10, 10, fill=BLUE, fill_opacity=0.75, stroke=BLUE, sw=1.1, rx=2, o=0)
    sc.text('lg1t', 110, 29, bi('see all 3 cols', '看齐 3 列'), size=13, color=BLUE, anchor='start', o=0)
    sc.rect('lg2', 228, 20, 10, 10, fill=TEAL, fill_opacity=0.75, stroke=TEAL, sw=1.1, rx=2, o=0)
    sc.text('lg2t', 242, 29, bi('see 1 random col', '随机抽看 1 列'), size=13, color=TEAL, anchor='start', o=0)

    sc.rect('bar', 16, 236, 368, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 257,
            bi(f'Tree disagreement: {s3["dis"]} → {s1["dis"]}; test error stays {s1["err"]}',
               f'树间分歧：{s3["dis"]} → {s1["dis"]}；测试错误率仍为 {s1["err"]}'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 278,
            bi('More varied trees in this run, not proven more accurate',
               '在此小例子里树更多样，但并未证明准确率更高'),
            size=13, color=GREY, o=0)

    # Step 1: all 3 cols -> all 13 roots pick sensor 0
    step1 = ax.show(1)
    step1.update({'lg1': {'o': 1}, 'lg1t': {'o': 1}})
    for i in range(3):
        step1[f'xtk-{i}'] = {'o': 1}
        step1[f'xtl-{i}'] = {'o': 1}
        step1[f'b3-{i}'] = {'o': 1}
        step1[f'l3-{i}'] = {'o': 1}
    step1['b3-0'] = {'o': 1, 'stroke': YELLOW}
    step1['l3-0'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'In this constructed {n_trees}-tree run with two twin sensors and a noise column, seeing all 3 columns makes every first split pick sensor 0.',
                 f'在这个含两列相同传感器和一列干扰的 {n_trees} 棵树的构造例子里，看齐 3 列时首层全选传感器 0。'), step1)

    # Step 2: 1 random col -> spreads roots 5, 6, 2
    step2 = {'b3-0': {'stroke': BLUE}, 'l3-0': {'fill': BLUE},
             'lg2': {'o': 1}, 'lg2t': {'o': 1}}
    for i in range(3):
        step2[f'b1-{i}'] = {'o': 1, 'stroke': YELLOW}
        step2[f'l1-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Showing just 1 random column at each split spreads those first splits to {s1["roots"][0]}, {s1["roots"][1]}, and {s1["roots"][2]} across the two twin sensors and noise.',
                 f'改成每次只随机抽看 1 列后，首层分裂分散成 {s1["roots"][0]}、{s1["roots"][1]}、{s1["roots"][2]}，两列同源传感器都有机会出场。'), step2)

    # Step 3: Pair disagreement rises to 3/65 while grid error stays 0
    step3 = {'bar': {'o': 1}, 'bt1': {'o': 1, 'fill': YELLOW}}
    for i in range(3):
        step3[f'b1-{i}'] = {'stroke': TEAL}
        step3[f'l1-{i}'] = {'fill': TEAL}
    sc.change(bi(f'Across the 10 test cases, how often tree pairs disagree rises from {s3["dis"]} to {s1["dis"]}, while majority-vote error stays {s1["err"]}.',
                 f'在 10 个测试样本上，两棵树意见不同的比例从 {s3["dis"]} 升到 {s1["dis"]}，多数投票错误率仍为 {s1["err"]}。'), step3)

    # Step 4: Scope caveat
    sc.change(bi('In this small run, hiding columns makes the trees more varied, yet does not prove higher accuracy—and pair disagreement is just a count.',
                 '在这个小例子里，抽看部分列让树更多样，但并未证明准确率更高；树间分歧也只是简单计数。'), {
        'bt1': {'fill': GREY}, 'bt2': {'o': 1, 'fill': YELLOW},
    })

    return sc


def scene_mdi_vs_permutation_on_duplicates():
    sc = Scene(bi('Why two importance scores disagree on twins',
                  '面对两列相同信号，两种重要性打分为何不同'), h=308)

    ax = Axes(sc, 'ax', x=48, y=58, w=332, h=132,
              xlim=(-0.6, 2.6), ylim=(0.0, 0.72),
              xticks=[], yticks=[0.0, 0.2, 0.4, 0.6],
              xlabel=bi('input column', '输入列'),
              ylabel=bi('score', '得分'), shown=False)

    fnames = [bi('sensor 0 (twin)', '传感器 0 (同源)'),
              bi('sensor 1 (twin)', '传感器 1 (同源)'),
              bi('noise col 2', '干扰列 2')]

    for i, lbl in enumerate(fnames):
        cx = ax.X(i)
        sc.line(f'xtk-{i}', cx, ax.Y(0), cx, ax.Y(0) + 4, color=GREY, sw=1.1, o=0)
        sc.text(f'xtl-{i}', cx, ax.Y(0) + 17, lbl, size=13, color=GREY, o=0)

        vm = s1['mdi'][i]
        ym = ax.Y(vm)
        hm = max(2.0, ax.Y(0) - ym)
        sc.rect(f'bm-{i}', cx - 29, ax.Y(0) - hm, 20, hm,
                fill=BLUE, fill_opacity=0.75, stroke=BLUE, sw=1.2, rx=2, o=0)
        sc.text(f'lm-{i}', cx - 19, ax.Y(0) - hm - 6, f'{vm:.3f}', size=13, color=BLUE, weight=700, o=0)

        vp = s1['perm'][i]
        yp = ax.Y(float(vp))
        hp = max(2.0, ax.Y(0) - yp)
        sc.rect(f'bp-{i}', cx + 6, ax.Y(0) - hp, 20, hp,
                fill=RED, fill_opacity=0.75, stroke=RED, sw=1.2, rx=2, o=0)
        sc.text(f'lp-{i}', cx + 16, ax.Y(0) - hp - 6, f'{vp}', size=13, color=RED, weight=700, o=0)

    sc.rect('lg1', 84, 20, 10, 10, fill=BLUE, fill_opacity=0.75, stroke=BLUE, sw=1.1, rx=2, o=0)
    sc.text('lg1t', 98, 29, bi('split credit (1 col)', '训练分裂分 (抽1列)'), size=13, color=BLUE, anchor='start', o=0)
    sc.rect('lg2', 236, 20, 10, 10, fill=RED, fill_opacity=0.75, stroke=RED, sw=1.1, rx=2, o=0)
    sc.text('lg2t', 250, 29, bi('shuffle err jump', '打乱单列错误增幅'), size=13, color=RED, anchor='start', o=0)

    sc.rect('bar', 16, 236, 368, 52, fill='#172136', stroke=YELLOW, sw=1.3, rx=7, o=0)
    sc.text('bt1', 200, 257,
            bi(f'3-col shuffle: ({s3["perm"][0]}, {s3["perm"][1]}, {s3["perm"][2]}) vs 1-col: ({s1["perm"][0]}, {s1["perm"][1]}, {s1["perm"][2]})',
               f'看3列打乱: ({s3["perm"][0]},{s3["perm"][1]},{s3["perm"][2]}) 对 抽1列: ({s1["perm"][0]},{s1["perm"][1]},{s1["perm"][2]})'),
            size=13, color=YELLOW, weight=700, o=0)
    sc.text('bt2', 200, 278,
            bi('Shows how this fitted forest reacts, not causal weight',
               '反映这组已训好的树如何依赖输入，而非真实因果作用'),
            size=13, color=GREY, o=0)

    # Step 1: Split credit on 1-col forest credits features 0, 1, and noise 2
    step1 = ax.show(1)
    step1.update({'lg1': {'o': 1}, 'lg1t': {'o': 1}})
    for i in range(3):
        step1[f'xtk-{i}'] = {'o': 1}
        step1[f'xtl-{i}'] = {'o': 1}
        step1[f'bm-{i}'] = {'o': 1, 'stroke': YELLOW}
        step1[f'lm-{i}'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Adding up training split gains in the 1-column forest scores ({s1["mdi"][0]:.3f}, {s1["mdi"][1]:.3f}, {s1["mdi"][2]:.3f})—even the noise column gets positive credit.',
                 f'在每次抽 1 列的森林里累加训练分裂增益，得 ({s1["mdi"][0]:.3f}, {s1["mdi"][1]:.3f}, {s1["mdi"][2]:.3f})：连干扰列也分到了正分数。'), step1)

    # Step 2: Permutation error change on 1-col -> (0, 3/5, 0)
    step2 = {'lg2': {'o': 1}, 'lg2t': {'o': 1}}
    for i in range(3):
        step2[f'bm-{i}'] = {'stroke': BLUE}
        step2[f'lm-{i}'] = {'fill': BLUE}
        step2[f'bp-{i}'] = {'o': 1}
        step2[f'lp-{i}'] = {'o': 1}
    step2['bp-1'] = {'o': 1, 'stroke': YELLOW}
    step2['lp-1'] = {'o': 1, 'fill': YELLOW}
    sc.change(bi(f'Shuffling one test column at a time in this small run changes error by ({s1["perm"][0]}, {s1["perm"][1]}, {s1["perm"][2]}): scrambling noise adds zero mistakes.',
                 f'在这轮固定种子的测试中逐列打乱，错误率变化为 ({s1["perm"][0]}, {s1["perm"][1]}, {s1["perm"][2]})：打乱干扰列没有增加错误。'), step2)

    # Step 3: Compare with all-column permutation (3/5, 0, 0)
    sc.change(bi(f'Yet in the all-column forest, shuffling sensor 0 added {s3["perm"][0]} error while sensor 1 added {s3["perm"][1]}—though both columns carry identical info.',
                 f'而在看齐全部列的森林里，打乱传感器 0 错误升 {s3["perm"][0]}，传感器 1 却是 {s3["perm"][1]}，尽管两列信息一模一样。'), {
        'bp-1': {'stroke': RED}, 'lp-1': {'fill': RED},
        'bar': {'o': 1}, 'bt1': {'o': 1, 'fill': YELLOW},
    })

    # Step 4: Takeaway
    sc.change(bi('In this small run, shuffling one twin column breaks their pairing and shows only which column the fitted forest leaned on, not causation.',
                 '在这个小例子里，单打乱一列同源特征会拆散配对，测出的只是模型依赖了谁，而非因果作用。'), {
        'bt1': {'fill': GREY}, 'bt2': {'o': 1, 'fill': YELLOW},
    })

    return sc


for name, fn in [('feature-subsampling-root-diversity', scene_feature_subsampling_root_diversity),
                 ('mdi-vs-permutation-on-duplicates', scene_mdi_vs_permutation_on_duplicates)]:
    dims[name] = fn().write(OUT, name)

print(json.dumps(dims))
